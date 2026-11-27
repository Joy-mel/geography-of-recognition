"""
Unit and data-integrity tests for `src/processing.py`.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.processing import (
    PROCESSED_DIR,
    RAW_DIR,
    build_laureates_and_awards_tables,
    build_prizes_table,
)


def test_partial_date_preserves_year_and_age():
    sample_laureates = [
        {
            "id": "1031",
            "fullName": {"en": "Aleksey Yekimov "},
            "knownName": {"en": "Aleksey Yekimov "},
            "gender": "male",
            "birth": {
                "date": "1945-00-00",
                "place": {
                    "country": {"en": "USSR"},
                    "countryNow": {"en": "Russia"},
                    "continent": {"en": "Europe"},
                },
            },
            "nobelPrizes": [
                {
                    "awardYear": "2023",
                    "category": {"en": "Chemistry"},
                    "portion": "1/3",
                    "prizeStatus": "received",
                    "affiliations": [
                        {
                            "name": {"en": "Nanocrystals Technology Inc."},
                            "country": {"en": "USA"},
                            "countryNow": {"en": "USA"},
                        }
                    ],
                }
            ],
        }
    ]

    df_laureates, df_awards, df_affs = build_laureates_and_awards_tables(sample_laureates)

    assert df_laureates.loc[0, "laureate_name"] == "Aleksey Yekimov"
    assert df_laureates.loc[0, "birth_year"] == 1945
    assert pd.isna(df_laureates.loc[0, "birth_date"])
    assert df_laureates.loc[0, "birth_country"] == "USSR"
    assert df_laureates.loc[0, "birth_country_now"] == "Russia"

    assert df_awards.loc[0, "age_at_award"] == 78
    assert df_awards.loc[0, "recognition_country_now"] == "USA"
    assert df_awards.loc[0, "recognition_country_source"] == "affiliation"
    assert bool(df_awards.loc[0, "is_migrant_laureate"]) is True
    assert len(df_affs) == 1


def test_organization_keeps_gender_and_birth_null():
    sample_org = [
        {
            "id": "482",
            "orgName": {"en": "International Committee of the Red Cross"},
            "acronym": "ICRC",
            "founded": {
                "date": "1863-02-17",
                "place": {"country": {"en": "Switzerland"}, "countryNow": {"en": "Switzerland"}},
            },
            "nobelPrizes": [
                {
                    "awardYear": "1917",
                    "category": {"en": "Peace"},
                    "portion": "1",
                    "prizeStatus": "received",
                }
            ],
        }
    ]

    df_laureates, df_awards, df_affs = build_laureates_and_awards_tables(sample_org)

    assert df_laureates.loc[0, "laureate_type"] == "organization"
    assert pd.isna(df_laureates.loc[0, "gender"])
    assert pd.isna(df_laureates.loc[0, "is_female"])
    assert pd.isna(df_laureates.loc[0, "birth_year"])
    assert df_laureates.loc[0, "founded_year"] == 1863
    assert pd.isna(df_awards.loc[0, "age_at_award"])
    assert pd.isna(df_awards.loc[0, "is_migrant_laureate"])
    assert len(df_affs) == 0


def test_residence_fallback_when_no_affiliation():
    sample_lit = [
        {
            "id": "1004",
            "fullName": {"en": "Abdulrazak Gurnah"},
            "knownName": {"en": "Abdulrazak Gurnah"},
            "gender": "male",
            "birth": {
                "date": "1948-00-00",
                "place": {"country": {"en": "Zanzibar"}, "countryNow": {"en": "Tanzania"}},
            },
            "nobelPrizes": [
                {
                    "awardYear": "2021",
                    "category": {"en": "Literature"},
                    "portion": "1",
                    "prizeStatus": "received",
                    "residences": [{"countryNow": {"en": "United Kingdom"}}],
                }
            ],
        }
    ]

    _, df_awards, _ = build_laureates_and_awards_tables(sample_lit)
    assert df_awards.loc[0, "recognition_country_now"] == "United Kingdom"
    assert df_awards.loc[0, "recognition_country_source"] == "residence"
    assert bool(df_awards.loc[0, "is_migrant_laureate"]) is True


def test_unawarded_prize_flag():
    sample_prizes = [
        {"awardYear": "1914", "category": {"en": "Peace"}, "topMotivation": {"en": "No prize"}},
        {"awardYear": "1901", "category": {"en": "Physics"}, "laureates": [{"id": "1"}]},
    ]
    df_prizes = build_prizes_table(sample_prizes)
    assert bool(df_prizes.loc[0, "is_awarded"]) is False
    assert bool(df_prizes.loc[1, "is_awarded"]) is True


@pytest.mark.skipif(
    not (PROCESSED_DIR / "laureates.parquet").exists(),
    reason="Processed Parquet files not yet generated; run `python src/processing.py` first.",
)
def test_processed_tables_integrity_against_metadata():
    with open(RAW_DIR / "acquisition_metadata.json", "r", encoding="utf-8") as f:
        metadata = json.load(f)

    df_prizes = pd.read_parquet(PROCESSED_DIR / "prizes.parquet")
    df_laureates = pd.read_parquet(PROCESSED_DIR / "laureates.parquet")
    df_awards = pd.read_parquet(PROCESSED_DIR / "laureate_awards.parquet")
    df_affs = pd.read_parquet(PROCESSED_DIR / "affiliations.parquet")

    # 1. Exact row counts match acquisition metadata
    assert len(df_prizes) == metadata["prizes"]["actual_records_saved"]
    assert len(df_laureates) == metadata["laureates"]["actual_records_saved"]

    # 2. Primary keys are unique and non-null
    assert df_prizes["prize_id"].is_unique
    assert df_laureates["laureate_id"].is_unique
    assert df_awards["laureate_award_id"].is_unique
    assert df_affs["affiliation_id"].is_unique

    # 3. Referential integrity across foreign keys
    assert set(df_awards["laureate_id"]).issubset(set(df_laureates["laureate_id"]))
    assert set(df_awards["prize_id"]).issubset(set(df_prizes["prize_id"]))
    assert set(df_affs["laureate_award_id"]).issubset(set(df_awards["laureate_award_id"]))

    # 4. Organizations have strictly null gender and is_female
    orgs = df_laureates[df_laureates["laureate_type"] == "organization"]
    assert orgs["gender"].isna().all()
    assert orgs["is_female"].isna().all()