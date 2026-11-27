## Phase 2: Data Engineering & Operational Definitions

### 1. Snapshot Completeness & Provenance
Raw JSON payloads are acquired via paginated calls (`limit=200`) to Nobel Prize API v2.1 (`src/acquisition.py`). Completeness is enforced programmatically by asserting `len(records) == meta.count` before saving, with UTC timestamps and counts logged in `data/raw/acquisition_metadata.json` (`1,028` laureates, `688` prizes).

### 2. Partial Date Handling (`YYYY-00-00`)
The Nobel API encodes unknown birth/death months or days as `-00` (e.g., `1945-00-00`). Standard date parsers coerce these to `NaT`, which would silently drop valid birth years and age-at-award calculations. The pipeline separates:
* `*_date_raw`: exact API string.
* `*_year`: 4-digit integer extracted via regex prior to timestamp parsing.
* `*_date`: strict `YYYY-MM-DD` timestamp (`NaT` for partial dates).

### 3. Individual vs. Organization Separation
Organizations (`orgName` present) are flagged with `laureate_type = "organization"`. Their `gender`, `is_female`, `birth_year`, `age_at_award`, and `is_migrant_laureate` fields are kept strictly `NA` so they never distort individual demographic denominators.

### 4. "Born Elsewhere, Recognised Elsewhere" (Migration Definition)
To measure geographic migration without conflating historical border shifts with physical relocation:
* **Harmonized Geography:** Comparisons use `birth_country_now` and `recognition_country_now` (modern-day borders) rather than historical country names (e.g., USSR vs. Russia, Prussia vs. Germany/Poland).
* **Recognition Country Hierarchy:**
  1. **Affiliation (`"affiliation"`):** First non-null `affiliations[].countryNow.en` (primary source for science and economics).
  2. **Residence (`"residence"`):** Fallback to `residences[].countryNow.en` when no institutional affiliation is listed (common in Literature and Peace).
  3. **Missing (`"missing"`):** Neither field is populated (`is_migrant_laureate = NA`).
* **Multi-Affiliation Transparency:** `recognition_country_count` records how many distinct modern countries appear in the laureate's award-time affiliations/residences so dual-country affiliations can be audited or sensitivity-tested.