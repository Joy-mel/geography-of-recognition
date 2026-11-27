# DATA DICTIONARY
## The Geography of Recognition

### 1. Overview

This document defines the variables expected to be used in the Nobel Prize analysis.

The dictionary will be updated as the official API is inspected and the actual dataset is constructed.

Variable names used internally may differ from the original API field names.

### 2. Prize-Level Variables

| Variable | Description | Expected Type |
|---|---|---|
| prize_id | Unique identifier for a Nobel Prize record | String |
| award_year | Year the prize was awarded | Integer |
| category | Nobel Prize category | String |
| prize_motivation | Overall motivation associated with the prize, where available | String |
| prize_share | Share of the prize awarded to each recipient, where applicable | String |

### 3. Laureate-Level Variables

| Variable | Description | Expected Type |
|---|---|---|
| laureate_id | Unique identifier for an individual or organisational laureate | String |
| laureate_name | Full name of the laureate or organisation | String |
| gender | Gender classification supplied by the source, where available | String |
| birth_date | Date of birth | Date |
| birth_year | Extracted year of birth | Integer |
| birth_city | City of birth | String |
| birth_country | Country of birth as originally recorded | String |
| death_date | Date of death, where available | Date |
| death_city | City of death, where available | String |
| death_country | Country of death, where available | String |
| laureate_type | Individual or organisation | String |

### 4. Laureate-Award Variables

| Variable | Description | Expected Type |
|---|---|---|
| laureate_award_id | Internal identifier for a laureate-award relationship | String |
| laureate_id | Identifier connecting the record to a laureate | String |
| prize_id | Identifier connecting the record to a prize | String |
| award_year | Year of the associated award | Integer |
| category | Category of the associated award | String |
| motivation | Individual award motivation, where available | String |
| prize_share | Recipient's share of the award | String |

### 5. Institutional Affiliation Variables

| Variable | Description | Expected Type |
|---|---|---|
| affiliation_id | Internal identifier for an affiliation record | String |
| laureate_id | Associated laureate | String |
| prize_id | Associated prize | String |
| institution_name | Name of the affiliated institution | String |
| institution_city | City of the institution | String |
| institution_country | Country of the institution | String |
| affiliation_type | Classification of affiliation, if available or derived | String |

### 6. Derived Analytical Variables

These variables will be calculated during data processing rather than assumed to exist in the original API.

| Variable | Description | Calculation |
|---|---|---|
| age_at_award | Laureate's age when receiving the award | Award date minus birth date |
| birth_continent | Continent associated with birthplace | Geographic mapping |
| affiliation_continent | Continent associated with institutional affiliation | Geographic mapping |
| birth_modern_country | Modern geographical equivalent of historical birthplace, where reliably mapped | Historical country mapping |
| award_decade | Decade in which the prize was awarded | Derived from award year |
| is_female | Indicator used for a clearly defined female-representation calculation | Derived from source classification |

### 7. Data Quality Considerations

The dataset may contain:

- Missing birth and death information.
- Missing institutional affiliations.
- Historical country names.
- Multiple institutional affiliations.
- Multiple awards associated with one laureate.
- Shared prizes.
- Organisational laureates.
- Variations in country and institution naming conventions.

Missing values must not automatically be replaced with guessed information.

### 8. Data Dictionary Maintenance

For each new variable introduced, document:

1. Variable name.
2. Original source field.
3. Definition.
4. Data type.
5. Whether it is original or derived.
6. Transformation applied.
7. Missing-value handling.
8. Research questions it supports.

The final dictionary must reflect the actual processed dataset, not merely the initial expectations.