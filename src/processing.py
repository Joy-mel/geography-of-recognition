"""
Modular transformation pipeline for raw Nobel Prize API v2.1 snapshots.

Reads raw JSON payloads from `data/raw/` and writes four normalized Parquet tables
to `data/processed/`:
    1. prizes.parquet
    2. laureates.parquet
    3. laureate_awards.parquet
    4. affiliations.parquet
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

CATEGORY_SLUGS: Dict[str, str] = {
    "Chemistry": "che",
    "Economic Sciences": "eco",
    "Literature": "lit",
    "Peace": "pea",
    "Physics": "phy",
    "Physiology or Medicine": "med",
}


def _clean_str(value: Optional[str]) -> Optional[str]:
    """Strip leading/trailing whitespace and convert empty strings to None."""
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned if cleaned else None


def _get_en(obj: Optional[Dict[str, Any]], *keys: str) -> Optional[str]:
    """Safely traverse nested dicts and return the cleaned 'en' string."""
    curr: Any = obj
    for key in keys:
        if not isinstance(curr, dict):
            return None
        curr = curr.get(key)
    if isinstance(curr, dict):
        return _clean_str(curr.get("en"))
    return _clean_str(curr)


def _make_prize_id(award_year: int, category: str) -> str:
    """Create a deterministic composite primary key for a Nobel Prize."""
    slug = CATEGORY_SLUGS.get(category, re.sub(r"[^a-z0-9]+", "_", category.lower()).strip("_"))
    return f"{award_year}_{slug}"


def _parse_date_fields(date_raw: Optional[str]) -> Tuple[Optional[str], Optional[int], pd.Timestamp]:
    """
    Parse Nobel API date strings without losing years on partial 'YYYY-00-00' dates.

    Returns:
        (date_raw_cleaned, year_int_or_None, parsed_timestamp_or_NaT)
    """
    cleaned = _clean_str(date_raw)
    if not cleaned:
        return None, None, pd.NaT

    year_match = re.match(r"^(\d{4})", cleaned)
    year = int(year_match.group(1)) if year_match else None

    if "-00" in cleaned:
        return cleaned, year, pd.NaT

    parsed = pd.to_datetime(cleaned, format="%Y-%m-%d", errors="coerce")
    return cleaned, year, parsed


def _extract_recognition_geography(
    prize_entry: Dict[str, Any],
) -> Tuple[Optional[str], str, int]:
    """
    Determine where a laureate was geographically recognised at award time.

    Priority:
        1. Institutional affiliations (`affiliations[].countryNow.en`)
        2. Residence at award (`residences[].countryNow.en`)
        3. Missing

    Returns:
        (recognition_country_now, recognition_country_source, distinct_country_count)
    """
    affiliations = prize_entry.get("affiliations") or []
    aff_countries = [
        c for c in (_get_en(a, "countryNow") for a in affiliations) if c is not None
    ]
    if aff_countries:
        distinct_count = len(set(aff_countries))
        return aff_countries[0], "affiliation", distinct_count

    residences = prize_entry.get("residences") or []
    res_countries = [
        c for c in (_get_en(r, "countryNow") for r in residences) if c is not None
    ]
    if res_countries:
        distinct_count = len(set(res_countries))
        return res_countries[0], "residence", distinct_count

    return None, "missing", 0


def build_prizes_table(prizes_raw: List[Dict[str, Any]]) -> pd.DataFrame:
    """Transform raw `/nobelPrizes` records into the normalized `prizes` table."""
    rows: List[Dict[str, Any]] = []
    for p in prizes_raw:
        award_year = int(p["awardYear"])
        category = _get_en(p, "category") or ""
        prize_id = _make_prize_id(award_year, category)
        is_awarded = bool(p.get("laureates"))
        _, _, date_awarded = _parse_date_fields(p.get("dateAwarded"))

        rows.append(
            {
                "prize_id": prize_id,
                "award_year": award_year,
                "award_decade": (award_year // 10) * 10,
                "category": category,
                "is_awarded": is_awarded,
                "date_awarded": date_awarded,
                "prize_amount": p.get("prizeAmount"),
                "prize_amount_adjusted": p.get("prizeAmountAdjusted"),
                "top_motivation": _get_en(p, "topMotivation"),
            }
        )

    df = pd.DataFrame(rows)
    df["award_year"] = df["award_year"].astype("Int64")
    df["award_decade"] = df["award_decade"].astype("Int64")
    df["is_awarded"] = df["is_awarded"].astype("boolean")
    df["prize_amount"] = pd.to_numeric(df["prize_amount"], errors="coerce").astype("Int64")
    df["prize_amount_adjusted"] = pd.to_numeric(
        df["prize_amount_adjusted"], errors="coerce"
    ).astype("Int64")
    return df


def build_laureates_and_awards_tables(
    laureates_raw: List[Dict[str, Any]],
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Transform raw `/laureates` records into three normalized tables:
        - `laureates`
        - `laureate_awards`
        - `affiliations`
    """
    laureate_rows: List[Dict[str, Any]] = []
    award_rows: List[Dict[str, Any]] = []
    affiliation_rows: List[Dict[str, Any]] = []

    for rec in laureates_raw:
        laureate_id = _clean_str(rec.get("id"))
        is_org = "orgName" in rec
        laureate_type = "organization" if is_org else "individual"

        if is_org:
            laureate_name = _get_en(rec, "orgName")
            known_name = _clean_str(rec.get("acronym")) or laureate_name
            gender = None
            is_female = pd.NA

            birth_date_raw, birth_year, birth_date = None, None, pd.NaT
            birth_city = birth_country = birth_country_now = birth_continent = None
            death_date_raw, death_year, death_date = None, None, pd.NaT
            death_city = death_country = death_country_now = None

            founded = rec.get("founded") or {}
            _, founded_year, _ = _parse_date_fields(founded.get("date"))
            founded_place = founded.get("place") or {}
            founded_country = _get_en(founded_place, "country") or _get_en(rec, "foundedCountry")
            founded_country_now = _get_en(founded_place, "countryNow") or _get_en(
                rec, "foundedCountryNow"
            )
        else:
            laureate_name = _get_en(rec, "fullName") or _get_en(rec, "knownName")
            known_name = _get_en(rec, "knownName") or laureate_name
            gender = _clean_str(rec.get("gender"))
            is_female = (gender == "female") if gender is not None else pd.NA

            birth = rec.get("birth") or {}
            birth_date_raw, birth_year, birth_date = _parse_date_fields(birth.get("date"))
            birth_place = birth.get("place") or {}
            birth_city = _get_en(birth_place, "city")
            birth_country = _get_en(birth_place, "country")
            birth_country_now = _get_en(birth_place, "countryNow")
            birth_continent = _get_en(birth_place, "continent")

            death = rec.get("death") or {}
            death_date_raw, death_year, death_date = _parse_date_fields(death.get("date"))
            death_place = death.get("place") or {}
            death_city = _get_en(death_place, "city")
            death_country = _get_en(death_place, "country")
            death_country_now = _get_en(death_place, "countryNow")

            founded_year = None
            founded_country = None
            founded_country_now = None

        laureate_rows.append(
            {
                "laureate_id": laureate_id,
                "laureate_type": laureate_type,
                "laureate_name": laureate_name,
                "known_name": known_name,
                "gender": gender,
                "is_female": is_female,
                "birth_date_raw": birth_date_raw,
                "birth_year": birth_year,
                "birth_date": birth_date,
                "birth_city": birth_city,
                "birth_country": birth_country,
                "birth_country_now": birth_country_now,
                "birth_continent": birth_continent,
                "death_date_raw": death_date_raw,
                "death_year": death_year,
                "death_date": death_date,
                "death_city": death_city,
                "death_country": death_country,
                "death_country_now": death_country_now,
                "founded_year": founded_year,
                "founded_country": founded_country,
                "founded_country_now": founded_country_now,
            }
        )

        for prize_entry in rec.get("nobelPrizes") or []:
            award_year = int(prize_entry["awardYear"])
            category = _get_en(prize_entry, "category") or ""
            prize_id = _make_prize_id(award_year, category)
            laureate_award_id = f"{laureate_id}_{prize_id}"

            age_at_award = (
                (award_year - birth_year)
                if (not is_org and birth_year is not None)
                else None
            )

            rec_country_now, rec_source, rec_country_count = _extract_recognition_geography(
                prize_entry
            )

            if not is_org and birth_country_now is not None and rec_country_now is not None:
                is_migrant_laureate: Any = birth_country_now != rec_country_now
            else:
                is_migrant_laureate = pd.NA

            award_rows.append(
                {
                    "laureate_award_id": laureate_award_id,
                    "laureate_id": laureate_id,
                    "prize_id": prize_id,
                    "award_year": award_year,
                    "award_decade": (award_year // 10) * 10,
                    "category": category,
                    "portion": _clean_str(prize_entry.get("portion")),
                    "prize_status": _clean_str(prize_entry.get("prizeStatus")),
                    "motivation": _get_en(prize_entry, "motivation"),
                    "age_at_award": age_at_award,
                    "recognition_country_now": rec_country_now,
                    "recognition_country_source": rec_source,
                    "recognition_country_count": rec_country_count,
                    "is_migrant_laureate": is_migrant_laureate,
                }
            )

            for idx, aff in enumerate(prize_entry.get("affiliations") or [], start=1):
                affiliation_rows.append(
                    {
                        "affiliation_id": f"{laureate_award_id}_{idx}",
                        "laureate_award_id": laureate_award_id,
                        "laureate_id": laureate_id,
                        "prize_id": prize_id,
                        "institution_name": _get_en(aff, "name"),
                        "institution_city": _get_en(aff, "city"),
                        "institution_country": _get_en(aff, "country"),
                        "institution_country_now": _get_en(aff, "countryNow"),
                        "institution_continent": _get_en(aff, "continent"),
                    }
                )

    df_laureates = pd.DataFrame(laureate_rows)
    df_laureates["is_female"] = df_laureates["is_female"].astype("boolean")
    df_laureates["birth_year"] = df_laureates["birth_year"].astype("Int64")
    df_laureates["death_year"] = df_laureates["death_year"].astype("Int64")
    df_laureates["founded_year"] = df_laureates["founded_year"].astype("Int64")

    df_awards = pd.DataFrame(award_rows)
    df_awards["award_year"] = df_awards["award_year"].astype("Int64")
    df_awards["award_decade"] = df_awards["award_decade"].astype("Int64")
    df_awards["age_at_award"] = df_awards["age_at_award"].astype("Int64")
    df_awards["recognition_country_count"] = df_awards["recognition_country_count"].astype("Int64")
    df_awards["is_migrant_laureate"] = df_awards["is_migrant_laureate"].astype("boolean")

    df_affiliations = pd.DataFrame(affiliation_rows)

    return df_laureates, df_awards, df_affiliations


def run_processing_pipeline(
    raw_dir: Path = RAW_DIR,
    processed_dir: Path = PROCESSED_DIR,
) -> Dict[str, pd.DataFrame]:
    """Load raw JSON snapshots, transform into 4 normalized tables, and save as Parquet."""
    processed_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Loading raw snapshots from %s", raw_dir)
    with open(raw_dir / "prizes_raw.json", "r", encoding="utf-8") as f:
        prizes_payload = json.load(f)
    with open(raw_dir / "laureates_raw.json", "r", encoding="utf-8") as f:
        laureates_payload = json.load(f)

    df_prizes = build_prizes_table(prizes_payload["nobelPrizes"])
    df_laureates, df_awards, df_affiliations = build_laureates_and_awards_tables(
        laureates_payload["laureates"]
    )

    tables = {
        "prizes": df_prizes,
        "laureates": df_laureates,
        "laureate_awards": df_awards,
        "affiliations": df_affiliations,
    }

    for name, df in tables.items():
        out_path = processed_dir / f"{name}.parquet"
        df.to_parquet(out_path, index=False)
        logger.info("Saved %s (%d rows, %d cols) -> %s", name, len(df), len(df.columns), out_path)

    return tables


if __name__ == "__main__":
    run_processing_pipeline()