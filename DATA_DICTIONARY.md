## Processed Analytical Tables (`data/processed/`)

Generated deterministically from `data/raw/` via `src/processing.py`. Snapshot verified against Nobel Prize API v2.1 (`2026-11-27T08:36:46Z`).

### 1. `prizes.parquet` (688 rows, 9 columns)
One row per Nobel Prize year and category (including unawarded war/intermission years).

| Column | Type | Key / Nullability | Description |
| :--- | :--- | :--- | :--- |
| `prize_id` | `string` | **PK**, non-null | Composite key: `{award_year}_{category_slug}` (e.g., `1901_phy`). |
| `award_year` | `Int64` | non-null | Year the prize was designated. |
| `award_decade` | `Int64` | non-null | Floor decade (e.g., `1900`, `1910`). |
| `category` | `string` | non-null | Prize category (`Chemistry`, `Economic Sciences`, `Literature`, `Peace`, `Physics`, `Physiology or Medicine`). |
| `is_awarded` | `boolean` | non-null | `True` if at least one laureate was awarded; `False` for unawarded years. |
| `date_awarded` | `datetime64` | nullable | Exact announcement date (`NaT` if missing or partial). |
| `prize_amount` | `Int64` | nullable | Nominal prize amount in SEK at award time. |
| `prize_amount_adjusted` | `Int64` | nullable | Inflation-adjusted prize amount in SEK. |
| `top_motivation` | `string` | nullable | Shared prize-level motivation (if present). |

---

### 2. `laureates.parquet` (1,028 rows, 22 columns)
One row per unique laureate (individual or organization).

| Column | Type | Key / Nullability | Description |
| :--- | :--- | :--- | :--- |
| `laureate_id` | `string` | **PK**, non-null | Official Nobel API laureate ID. |
| `laureate_type` | `string` | non-null | `"individual"` or `"organization"`. |
| `laureate_name` | `string` | non-null | Full English name (`fullName.en` or `orgName.en`), whitespace-stripped. |
| `known_name` | `string` | non-null | Common name (`knownName.en`) or organization acronym. |
| `gender` | `string` | nullable | `"male"` or `"female"` for individuals; strictly `NA` for organizations. |
| `is_female` | `boolean` | nullable | `True`/`False` for individuals; strictly `NA` for organizations. |
| `birth_date_raw` | `string` | nullable | Raw API birth date string (preserves partial `YYYY-00-00` values). |
| `birth_year` | `Int64` | nullable | Extracted 4-digit birth year (preserved even when month/day are `00`). |
| `birth_date` | `datetime64` | nullable | Parsed exact birth date (`NaT` for partial dates or organizations). |
| `birth_city` | `string` | nullable | Historical birth city (`birth.place.city.en`). |
| `birth_country` | `string` | nullable | Historical birth country at time of birth. |
| `birth_country_now` | `string` | nullable | Modern-day country corresponding to birthplace. |
| `birth_continent` | `string` | nullable | Continent of birthplace. |
| `death_date_raw` | `string` | nullable | Raw API death date string. |
| `death_year` | `Int64` | nullable | Extracted 4-digit death year. |
| `death_date` | `datetime64` | nullable | Parsed exact death date (`NaT` if living, partial, or organization). |
| `death_city` | `string` | nullable | City of death. |
| `death_country` | `string` | nullable | Historical country of death. |
| `death_country_now` | `string` | nullable | Modern-day country of death. |
| `founded_year` | `Int64` | nullable | Founding year for organizations (`NA` for individuals). |
| `founded_country` | `string` | nullable | Historical founding country for organizations. |
| `founded_country_now` | `string` | nullable | Modern-day founding country for organizations. |

---

### 3. `laureate_awards.parquet` (1,036 rows, 14 columns)
Bridge table: one row per laureate-prize recognition (handles multi-prize laureates such as Marie Curie, John Bardeen, Linus Pauling, Frederick Sanger, Karl Barry Sharpless, ICRC, and UNHCR).

| Column | Type | Key / Nullability | Description |
| :--- | :--- | :--- | :--- |
| `laureate_award_id` | `string` | **PK**, non-null | Composite key: `{laureate_id}_{prize_id}`. |
| `laureate_id` | `string` | **FK**, non-null | References `laureates.laureate_id`. |
| `prize_id` | `string` | **FK**, non-null | References `prizes.prize_id`. |
| `award_year` | `Int64` | non-null | Year of the award. |
| `award_decade` | `Int64` | non-null | Floor decade of the award. |
| `category` | `string` | non-null | Prize category. |
| `portion` | `string` | nullable | Share of the prize (`"1"`, `"1/2"`, `"1/3"`, `"1/4"`). |
| `prize_status` | `string` | nullable | Award status (e.g., `"received"`, `"declined"`). |
| `motivation` | `string` | nullable | Laureate-specific prize motivation. |
| `age_at_award` | `Int64` | nullable | `award_year - birth_year` for individuals (`NA` for organizations or missing birth years). |
| `recognition_country_now` | `string` | nullable | Primary modern country where the laureate was recognised at award time. |
| `recognition_country_source` | `string` | non-null | Provenance of `recognition_country_now`: `"affiliation"`, `"residence"`, or `"missing"`. |
| `recognition_country_count` | `Int64` | non-null | Count of distinct modern countries listed in the chosen source (`0` if missing). |
| `is_migrant_laureate` | `boolean` | nullable | `True` if `birth_country_now != recognition_country_now` for individuals with both values present; `NA` otherwise. |

---

### 4. `affiliations.parquet` (856 rows, 9 columns)
One row per institutional affiliation associated with a laureate-award recognition.

| Column | Type | Key / Nullability | Description |
| :--- | :--- | :--- | :--- |
| `affiliation_id` | `string` | **PK**, non-null | Composite key: `{laureate_award_id}_{index}`. |
| `laureate_award_id` | `string` | **FK**, non-null | References `laureate_awards.laureate_award_id`. |
| `laureate_id` | `string` | **FK**, non-null | References `laureates.laureate_id`. |
| `prize_id` | `string` | **FK**, non-null | References `prizes.prize_id`. |
| `institution_name` | `string` | nullable | Affiliated institution name (`name.en`). |
| `institution_city` | `string` | nullable | City of the affiliated institution. |
| `institution_country` | `string` | nullable | Historical country of the institution. |
| `institution_country_now` | `string` | nullable | Modern-day country of the institution. |
| `institution_continent` | `string` | nullable | Continent of the institution. |