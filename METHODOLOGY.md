# METHODOLOGY
## The Geography of Recognition

### 1. Research Approach

This project will adopt a quantitative, exploratory and descriptive research approach.

It will use historical Nobel Prize data to investigate patterns in geographical representation, gender, award categories, institutional affiliations and award motivations.

The project will combine exploratory data analysis, descriptive statistics, geographical analysis and text analysis.

The objective is to identify and communicate patterns in Nobel Prize recognition rather than establish causal relationships.

### 2. Data Acquisition

The primary dataset will be obtained from the official Nobel Prize API.

Documentation:
https://www.nobelprize.org/about/developer-zone-2/

The acquisition process will involve:

1. Inspecting the API documentation.
2. Identifying relevant endpoints.
3. Retrieving prize and laureate records.
4. Inspecting the response structure.
5. Saving original responses in raw data storage.
6. Recording the retrieval date and source information.

Supplementary sources may be used to enrich geographical and historical information.

All supplementary information must retain its source and provenance.

### 3. Data Cleaning and Preparation

The data preparation process will include:

#### Missing values
- Identify missing values across relevant fields.
- Measure the extent of missingness.
- Investigate whether missingness affects particular categories or periods.
- Avoid unsupported imputation.

#### Duplicate records
- Identify duplicate prize and laureate records.
- Distinguish legitimate repeated awards from accidental duplicates.
- Validate unique identifiers and relationships.

#### Country standardisation
- Preserve original country names.
- Create separate standardised geographical fields where needed.
- Document historical country mappings.
- Avoid silently assigning historical territories to modern countries.

#### Data types
- Convert dates into appropriate date formats.
- Ensure year variables are numeric.
- Standardise categorical variables.
- Preserve original textual information.

#### Data modelling
- Separate prize records from laureate records.
- Create a relationship between prizes and laureates.
- Preserve shared award information.
- Separate individuals from organisations.

### 4. Exploratory Data Analysis

EDA will be conducted to understand the structure, quality and distribution of the data.

The analysis will include:

#### Univariate analysis
- Frequency of Nobel Prizes by category.
- Frequency of laureates by gender.
- Distribution of award years.
- Distribution of laureate ages.

#### Bivariate analysis
- Gender by Nobel category.
- Birth country by award category.
- Award year by gender.
- Institutional affiliation by category.

#### Multivariate analysis
- Geographical representation across categories and decades.
- Gender representation across categories and historical periods.
- Institutional representation across countries and decades.

Visualisations will be selected based on their ability to answer specific research questions.

### 5. Statistical Analysis

The project will use:

- Descriptive statistics.
- Frequency distributions.
- Percentages and proportions.
- Mean, median and standard deviation.
- Time-series comparisons.
- Cross-tabulations.

Where appropriate, inferential statistical techniques may be introduced.

Any statistical test must have a clearly stated hypothesis, appropriate assumptions and an explanation of its limitations.

### 6. Geographical Analysis

Geographical analysis will investigate the distribution of Nobel laureates by birthplace and institutional affiliation.

The process will include:

1. Standardising geographical identifiers.
2. Mapping country information to geographic boundaries.
3. Aggregating laureate counts.
4. Comparing geographical distributions.
5. Examining changes over historical periods.

Birthplace and institutional affiliation will be treated as separate geographical dimensions.

Institutional affiliation will not automatically be interpreted as the location where an award-winning discovery occurred.

### 7. Text Analysis

Nobel Prize award motivations will be analysed using natural language processing techniques.

Potential procedures include:

- Text cleaning.
- Tokenisation.
- Stop-word removal.
- Word-frequency analysis.
- N-gram analysis.
- TF-IDF.
- Topic modelling as an optional extension.

Text analysis will investigate recurring language patterns across categories and historical periods.

The limitations of short award motivation statements will be acknowledged.

### 8. Data Visualisation

Interactive visualisations will be developed using Plotly.

Potential visualisation types include:

- Choropleth maps.
- Line charts.
- Bar charts.
- Stacked charts.
- Distribution plots.
- Heatmaps.
- Network graphs.
- Text-frequency visualisations.

Each visualisation must answer a research question or provide meaningful analytical context.

### 9. Dashboard Development

Streamlit will be used to develop the interactive application.

Proposed sections:

1. Global recognition.
2. Historical evolution.
3. Gender and representation.
4. Institutional influence.
5. Language and themes.

The application will include relevant filters, explanatory annotations, data-source information and methodology notes.

### 10. Validation and Testing

The project will use several validation approaches:

- Verify record counts against the source API.
- Validate unique identifiers.
- Check relationships between prizes and laureates.
- Compare aggregate results against independently calculated values.
- Test derived variables.
- Validate geographical mappings.
- Test dashboard filters and calculations.
- Document known discrepancies.

### 11. Ethical and Interpretive Considerations

The project will recognise that Nobel Prize records represent institutional recognition and not a complete measure of global human achievement.

The analysis will avoid:

- Equating prize counts with national scientific ability.
- Treating institutional affiliation as proof of where discoveries occurred.
- Making unsupported causal claims.
- Ignoring historical geopolitical changes.
- Treating missing information as evidence of absence.
- Overgeneralising from descriptive statistics.

Gender classifications will be reported according to available source information and their limitations.

### 12. Reproducibility

All analytical procedures should be reproducible.

The project will maintain:

- Documented data sources.
- Raw source records.
- Cleaning scripts.
- Analytical notebooks.
- Documented transformations.
- Version-controlled code.
- Requirements and dependency information.
- Testing procedures.

The date of data collection and the version of the source API will be documented.

### 13. Research Limitations

Potential limitations include:

- Incomplete historical records.
- Missing birthplace information.
- Inconsistent institutional affiliations.
- Changes in national borders.
- Differences in the availability of biographical information.
- Limitations in award motivation statements.
- Nobel Prize selection and recognition biases.

These limitations will be considered when interpreting the findings.

The methodology will be updated as the project develops and actual data limitations become clearer.