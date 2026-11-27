# PROJECT CONTEXT
## The Geography of Recognition

### 1. Project Overview

The Geography of Recognition is a research-driven data science project exploring how global recognition of human achievement through the Nobel Prize has evolved across geography, gender, disciplines and institutions since 1901.

The project aims to investigate historical patterns, identify disparities in representation, explore geographical shifts and communicate findings through interactive data visualisations.

The final deliverables will include:

- A reproducible data acquisition and processing pipeline.
- A comprehensive exploratory data analysis.
- Statistical and geographical analysis.
- Text analysis of Nobel Prize motivations.
- An interactive dashboard.
- A documented GitHub repository.

### 2. Central Research Question

How has global recognition of human achievement through the Nobel Prize evolved across geography, gender, disciplines and institutions since 1901?

### 3. Project Objectives

1. Investigate the geographical distribution of Nobel laureates over time.
2. Examine gender representation across Nobel categories and historical periods.
3. Analyse changes in the distribution of Nobel Prizes across disciplines.
4. Explore the institutional affiliations of Nobel laureates.
5. Investigate themes and language in Nobel Prize award motivations.
6. Communicate findings through interactive visualisations.

### 4. Research Dimensions

The project is organised around five dimensions:

- Geography and global representation.
- Gender and representation.
- Evolution of Nobel-recognised achievements.
- Institutional influence and affiliations.
- Language and themes in Nobel Prize motivations.

Refer to RESEARCH_QUESTIONS.md for the detailed research questions.

### 5. Data Sources

Primary source:
Official Nobel Prize API.

Documentation:
https://www.nobelprize.org/about/developer-zone-2/

Potential supplementary sources:

- Wikidata: supplementary biographical and geographical information.
- Natural Earth: geographical boundaries for mapping.
- World Bank: supplementary historical country indicators, if justified.

The official Nobel Prize records will remain the primary source of truth.

### 6. Technology Stack

Programming:
- Python

Data acquisition and processing:
- Requests
- pandas
- NumPy

Statistical analysis:
- SciPy

Geographical analysis:
- GeoPandas

Visualisation:
- Plotly
- Matplotlib

Application:
- Streamlit

Development:
- Jupyter Notebook
- VS Code
- Git
- GitHub

Testing:
- pytest

Additional libraries must be introduced only when justified.

### 7. Methodological Principles

- Distinguish Nobel Prizes, individual laureates and laureate-award records.
- Account for shared awards.
- Separate individuals from organisations.
- Preserve original historical country information.
- Document missing values.
- Avoid unsupported assumptions.
- Use clearly defined denominators for statistical comparisons.
- Preserve raw source data.
- Ensure the analysis is reproducible.
- Distinguish correlation and descriptive patterns from causation.

### 8. Proposed Project Architecture

The project will follow a modular structure:

- Data acquisition.
- Raw data storage.
- Data cleaning and transformation.
- Processed analytical datasets.
- Exploratory data analysis.
- Statistical and geographical analysis.
- Text analysis.
- Interactive dashboard.
- Testing and documentation.

### 9. Development Workflow

The project will be developed incrementally:

Phase 1: Research and data acquisition.

Phase 2: Data engineering and cleaning.

Phase 3: Exploratory data analysis.

Phase 4: Advanced statistical, geographical and text analysis.

Phase 5: Interactive dashboard development.

Phase 6: Testing, documentation and deployment.

### 10. Current Project Status

Current phase: Phase 1 — Research and Data Acquisition.

Completed:
- Project concept established.
- Central research question defined.
- Five research dimensions identified.
- Primary data source identified.
- Initial technology stack proposed.
- Documentation structure established.

Pending:
- Inspect official API documentation.
- Identify relevant endpoints and response structures.
- Establish data acquisition strategy.
- Document API limitations.
- Design the initial data schema.

### 11. AI Collaboration Guidelines

Gemini is the primary implementation assistant.

Claude is the secondary coding assistant and independent reviewer.

ChatGPT supports research planning, methodological decisions, technical explanations and critical project reviews.

All AI assistants must:

- Read the project documentation before implementing changes.
- Respect the established architecture.
- Avoid unnecessary rewrites.
- Explain important technical decisions.
- Avoid introducing unsupported assumptions.
- Document significant changes.
- Run relevant tests before declaring work complete.

The GitHub repository is the source of truth for project progress and implementation decisions.