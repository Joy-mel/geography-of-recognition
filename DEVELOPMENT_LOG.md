---

### 2. Update `DEVELOPMENT_LOG.md`

Append or replace your development log (`DEVELOPMENT_LOG.md`) with this chronological engineering record covering the data pipeline, design system overhaul, compatibility fixes, and production deployment preparation:

```markdown
# Development Log — The Geography of Recognition

## Phase 1: Data Acquisition & Relational Schema Design
* **API Ingestion:** Extracted complete historical records (1901–Present) from the official Nobel Prize API v2.1 (`laureates` and `prizes` endpoints).
* **Normalization:** Structured raw JSON payloads into clean, typed Parquet tables (`data/processed/laureates.parquet`, `laureate_awards.parquet`, and `affiliations.parquet`) to support fast analytical queries and sub-second dashboard caching.
* **Attribution Logic:** Standardized historical borders (e.g., USSR, Russian Empire, West/East Germany, Scotland) to modern sovereign states (`birth_country_now` and `recognition_country_now`) and derived `is_migrant_laureate` flags.

## Phase 2: Offline Enrichment Pipeline (`src/clean_and_enrich.py`)
* **Geographic Metadata:** Mapped standardized country names to ISO-3 codes and continents, resolving Natural Earth's `-99` ISO anomalies for France and Norway and adding an offline country lookup fallback to prevent network failures during builds.
* **Offline NLP Normalization:** Replaced external `nltk.download("stopwords")` and `wordnet` network calls—which caused `Errno 54: Connection reset by peer` on restricted networks—with `scikit-learn`'s built-in `ENGLISH_STOP_WORDS` and `nltk.stem.SnowballStemmer("english")`, generating deterministic `motivation_clean` tokens in `nobel_enriched.parquet`.

## Phase 3: Multi-Page Dashboard & Editorial Light Design System
* **Modular Architecture:** Implemented Streamlit `st.navigation` across `app.py` and five dedicated analytical modules inside `app_pages/` (`1_location.py` through `5_language_nlp.py`), sharing cached DataFrames and global sidebar filters via `st.session_state`.
* **Visual Pivot (Dark Mode to Editorial Light Mode):** Initial dark-mode prototypes reduced choropleth contrast for mid-sized countries. Rebuilt `.streamlit/config.toml` and `src/theme.py` around a crisp **Editorial Light** aesthetic (`#F8FAFC` canvas, `#FFFFFF` elevated cards, `#0F3D5E` navy, `#B45309` Nobel gold, and `#0D9488` teal) and converted the world map to stepped award tiers so single-laureate and mid-tier nations remain clearly legible.
* **Typography & UI Cleanup:** Removed all emojis from sidebar navigation titles, tab labels, spotlight cards, and page headers to maintain a clean editorial publication tone.

## Phase 4: Compatibility Fixes & Deployment Readiness
* **Plotly & Streamlit API Alignment:**
  * Replaced deprecated `width="stretch"` parameters with `use_container_width=True` across all `st.plotly_chart` and `st.dataframe` calls to eliminate runtime deprecation banners.
  * Resolved `TypeError: bar() got an unexpected keyword argument 'barnorm'` on Page 03 (`3_timeline.py`) by computing decadal and disciplinary collaboration percentages directly in Pandas prior to rendering `barmode="stack"` charts.
* **Repository & Cloud Configuration:**
  * Streamlined `requirements.txt` for Streamlit Community Cloud (`streamlit`, `plotly`, `pandas`, `pyarrow`, `numpy`, `scikit-learn`, `nltk`).
  * Updated `.gitignore` to exclude `venv/`, `.DS_Store`, and raw JSON dumps while tracking `.streamlit/config.toml` and `data/processed/*.parquet` for zero-config cloud deployment.