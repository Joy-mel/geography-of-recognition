import re
from pathlib import Path
import pandas as pd
import geopandas as gpd
from nltk.stem import SnowballStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

PROCESSED_DIR = Path("data/processed")

# Fallback (ISO_A3, Continent) lookup if Natural Earth download is blocked/reset
FALLBACK_GEO = {
    "United States of America": ("USA", "North America"),
    "United Kingdom": ("GBR", "Europe"),
    "Germany": ("DEU", "Europe"),
    "France": ("FRA", "Europe"),
    "Sweden": ("SWE", "Europe"),
    "Switzerland": ("CHE", "Europe"),
    "Japan": ("JPN", "Asia"),
    "Russia": ("RUS", "Europe"),
    "Poland": ("POL", "Europe"),
    "Canada": ("CAN", "North America"),
    "Netherlands": ("NLD", "Europe"),
    "Italy": ("ITA", "Europe"),
    "Denmark": ("DNK", "Europe"),
    "Austria": ("AUT", "Europe"),
    "Norway": ("NOR", "Europe"),
    "Hungary": ("HUN", "Europe"),
    "India": ("IND", "Asia"),
    "Australia": ("AUS", "Oceania"),
    "China": ("CHN", "Asia"),
    "Belgium": ("BEL", "Europe"),
    "Israel": ("ISR", "Asia"),
    "South Africa": ("ZAF", "Africa"),
    "Spain": ("ESP", "Europe"),
    "Ireland": ("IRL", "Europe"),
    "Argentina": ("ARG", "South America"),
    "Finland": ("FIN", "Europe"),
    "Czechia": ("CZE", "Europe"),
    "Ukraine": ("UKR", "Europe"),
    "Egypt": ("EGY", "Africa"),
    "New Zealand": ("NZL", "Oceania"),
    "Greece": ("GRC", "Europe"),
    "South Korea": ("KOR", "Asia"),
    "Brazil": ("BRA", "South America"),
    "Chile": ("CHL", "South America"),
    "Mexico": ("MEX", "North America"),
    "Portugal": ("PRT", "Europe"),
    "Romania": ("ROU", "Europe"),
    "Belarus": ("BLR", "Europe"),
    "Lithuania": ("LTU", "Europe"),
    "Latvia": ("LVA", "Europe"),
    "Estonia": ("EST", "Europe"),
    "Croatia": ("HRV", "Europe"),
    "Bulgaria": ("BGR", "Europe"),
    "Slovakia": ("SVK", "Europe"),
    "Turkey": ("TUR", "Asia"),
    "Iran": ("IRN", "Asia"),
    "Iraq": ("IRQ", "Asia"),
    "Lebanon": ("LBN", "Asia"),
    "Pakistan": ("PAK", "Asia"),
    "Bangladesh": ("BGD", "Asia"),
    "Vietnam": ("VNM", "Asia"),
    "Myanmar": ("MMR", "Asia"),
    "Indonesia": ("IDN", "Asia"),
    "Philippines": ("PHL", "Asia"),
    "Taiwan": ("TWN", "Asia"),
    "Algeria": ("DZA", "Africa"),
    "Morocco": ("MAR", "Africa"),
    "Tunisia": ("TUN", "Africa"),
    "Kenya": ("KEN", "Africa"),
    "Nigeria": ("NGA", "Africa"),
    "Ghana": ("GHA", "Africa"),
    "Liberia": ("LBR", "Africa"),
    "Ethiopia": ("ETH", "Africa"),
    "Democratic Republic of the Congo": ("COD", "Africa"),
    "Tanzania": ("TZA", "Africa"),
    "Zimbabwe": ("ZWE", "Africa"),
    "Colombia": ("COL", "South America"),
    "Peru": ("PER", "South America"),
    "Venezuela": ("VEN", "South America"),
    "Guatemala": ("GTM", "North America"),
    "Costa Rica": ("CRI", "North America"),
    "Saint Lucia": ("LCA", "North America"),
    "Trinidad and Tobago": ("TTO", "North America"),
    "Iceland": ("ISL", "Europe"),
    "Luxembourg": ("LUX", "Europe"),
}


def load_country_lookup() -> pd.DataFrame:
    """Load ISO-3 and continent metadata via GeoPandas, with offline fallback."""
    url = "https://naciscdn.org/naturalearth/110m/cultural/ne_110m_admin_0_countries.zip"
    try:
        world = gpd.read_file(url)[["ADMIN", "CONTINENT", "ISO_A3", "ADM0_A3"]].copy()
        world["ISO_A3"] = world["ISO_A3"].where(world["ISO_A3"] != "-99", world["ADM0_A3"])
        return world[["ADMIN", "CONTINENT", "ISO_A3"]].drop_duplicates(subset=["ADMIN"])
    except Exception as exc:
        print(f"Natural Earth download unavailable ({exc}); using built-in Geo lookup.")
        rows = [
            {"ADMIN": country, "ISO_A3": iso, "CONTINENT": cont}
            for country, (iso, cont) in FALLBACK_GEO.items()
        ]
        return pd.DataFrame(rows)


def add_geopandas_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Attach standardized country names, ISO-3 codes, and continents."""
    world = load_country_lookup()

    name_map = {
        "USA": "United States of America",
        "UK": "United Kingdom",
        "Scotland": "United Kingdom",
        "Northern Ireland": "United Kingdom",
        "Russian Empire": "Russia",
        "USSR": "Russia",
        "West Germany": "Germany",
        "East Germany": "Germany",
        "the Netherlands": "Netherlands",
        "Czech Republic": "Czechia",
    }

    df["birth_country_std"] = df["birth_country_now"].replace(name_map)
    df["rec_country_std"] = df["recognition_country_now"].replace(name_map)

    birth_lookup = world.rename(
        columns={
            "ADMIN": "birth_country_std",
            "ISO_A3": "birth_iso3",
            "CONTINENT": "birth_continent_geo",
        }
    )
    rec_lookup = world.rename(
        columns={
            "ADMIN": "rec_country_std",
            "ISO_A3": "rec_iso3",
            "CONTINENT": "rec_continent",
        }
    )

    df = df.merge(birth_lookup, on="birth_country_std", how="left")
    df = df.merge(rec_lookup, on="rec_country_std", how="left")

    if "birth_continent" in df.columns:
        df["birth_continent"] = df["birth_continent"].fillna(df["birth_continent_geo"])
        df = df.drop(columns=["birth_continent_geo"])
    else:
        df = df.rename(columns={"birth_continent_geo": "birth_continent"})

    return df


def enrich_motivations_nlp(df: pd.DataFrame) -> pd.DataFrame:
    """Tokenize, remove stopwords, and stem award motivations completely offline."""
    stop_words = set(ENGLISH_STOP_WORDS) | {
        "discovery",
        "discoveries",
        "work",
        "prize",
        "award",
        "contribution",
        "contributions",
        "field",
        "research",
    }
    stemmer = SnowballStemmer("english")

    cleaned = []
    for text in df["motivation"].fillna("").astype(str):
        words = re.findall(r"[a-z]{3,}", text.lower())
        tokens = [stemmer.stem(w) for w in words if w not in stop_words]
        cleaned.append(" ".join(tokens))

    df["motivation_clean"] = cleaned
    return df


def main() -> None:
    print("[1/3] Loading processed Parquet tables...")
    laureates = pd.read_parquet(PROCESSED_DIR / "laureates.parquet")
    awards = pd.read_parquet(PROCESSED_DIR / "laureate_awards.parquet")

    print("[2/3] Enriching geographic metadata (ISO-3 & continents)...")
    enriched = awards.merge(laureates, on="laureate_id", how="left")
    enriched = add_geopandas_metadata(enriched)

    print("[3/3] Processing NLP award motivations...")
    enriched = enrich_motivations_nlp(enriched)

    out_path = PROCESSED_DIR / "nobel_enriched.parquet"
    enriched.to_parquet(out_path, index=False)
    print(f"Done! Saved {len(enriched):,} rows -> {out_path}")


if __name__ == "__main__":
    main()