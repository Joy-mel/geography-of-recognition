# The Geography of Recognition: Nobel Prize Analytics (1901–Present)
**Live Interactive Dashboard:** https://nobel-geography-of-recognition.streamlit.app

An interactive, multi-page data journalism and analytics dashboard examining over a century of Nobel Prize recognitions (1901–Present) across spatial, demographic, longitudinal, institutional, and linguistic dimensions.

Built with **Streamlit**, **Plotly**, **Pandas**, **Scikit-Learn**, and **NLTK**, the application pairs an offline data-enrichment pipeline with a high-contrast **Editorial Light** interface designed for publication-grade visual storytelling.

---

## Analytical Pillars

The dashboard is structured around five research modules connected via global sidebar filters (Award Year Range and Nobel Category):

1. **01 — Global Distribution (`app_pages/1_location.py`)**
   * Stepped-tier global choropleth comparing **Recognition Country** (award-time affiliation/residence) against **Birthplace** (modern borders), with an optional decade-by-decade animation toggle.
   * Interactive **Country Deep-Dive Inspector** displaying net migration balance, gender composition, and disciplinary breakdown for any selected nation.
   * Bilateral **Talent Flow Sankey Diagram** and **Net Importer vs. Exporter** rankings quantifying cross-border brain drain and institutional magnetism.
   * Annotated **Continental Trajectory** (highlighting WWII disruptions and the post-war US research boom) alongside a dedicated **Africa Representation Spotlight**.

2. **02 — Gender & Representation (`app_pages/2_representation.py`)**
   * Discipline-level gender parity breakdowns (percentage share and absolute counts).
   * Longitudinal comparison of **STEM** (Physics, Chemistry, Physiology or Medicine) vs. **Humanities, Peace & Economics**, highlighting the post-2000 inflection in female recognition.
   * Top host nations for women laureates and a searchable laureate directory.

3. **03 — Evolution & Timeline (`app_pages/3_timeline.py`)**
   * Rising median age at recognition across categories and decades.
   * Structural shift from solo breakthroughs to multi-laureate collaborative prizes (2 and 3+ co-recipients).
   * Annual recognition cadence annotated with WWI and WWII award suspensions, plus a complete roster of organizational laureates.

4. **04 — Institutions (`app_pages/4_institutions.py`)**
   * Ranking of leading universities, national academies, and research institutes by award-time affiliation and discipline.
   * Hierarchical **Treemap** illustrating institutional clustering across countries, paired with an **Institution Laureate Inspector**.

5. **05 — Language of Achievement (`app_pages/5_language_nlp.py`)**
   * **TF-IDF Cross-Discipline Heatmap** surfacing signature unigrams and bigrams per Nobel category.
   * **Historical Era Vocabulary Shifts** comparing top weighted terms across three eras: *Classical & Atomic Foundations (1901–1945)*, *Cold War & Molecular Revolution (1946–1989)*, and *Genomics, Quantum & Global Era (1990–Present)*.
   * Unsupervised **Non-Negative Matrix Factorization (NMF)** topic clustering and an interactive full-text citation keyword explorer.

   ## Summary of Key Findings

* **Geographic Concentration:** The top 5 host nations capture **74.8%** of individual recognitions, led by the **United States (44.3%)**.
* **Talent Mobility:** **29.6%** (**292 laureates**) were recognised outside their modern birth country, demonstrating strong institutional brain gain toward North America and Western Europe.
* **Demographic & Team Shifts:** Median recognition age is **61 years** (spanning ages **17** to **97**), while solo awards (**57.1%** historically) have largely given way to multi-laureate collaborations in modern science.

For the full pillar-by-pillar analysis and methodology notes, see **[FINDINGS.md](FINDINGS.md)**.

---

## Project Architecture

```text
geography-of-recognition/
├── .streamlit/
│   └── config.toml                 # Editorial Light theme configuration
├── app.py                          # Multi-page entrypoint & global sidebar filters
├── app_pages/
│   ├── 1_location.py               # Pillar 01: Spatial & migration analysis
│   ├── 2_representation.py         # Pillar 02: Gender & equity analysis
│   ├── 3_timeline.py               # Pillar 03: Longitudinal age & collaboration trends
│   ├── 4_institutions.py           # Pillar 04: Institutional concentration & rosters
│   └── 5_language_nlp.py           # Pillar 05: TF-IDF & NMF citation NLP
├── data/
│   ├── raw/                        # Raw API v2.1 JSON payloads (git-ignored)
│   └── processed/
│       ├── laureates.parquet
│       ├── laureate_awards.parquet
│       ├── affiliations.parquet
│       └── nobel_enriched.parquet  # Consolidated dataset powering the dashboard
├── notebooks/                      # Exploratory data analysis & schema prototyping
├── src/
│   ├── clean_and_enrich.py         # Offline Geo-ISO3 mapping & NLTK motivation stemming
│   └── theme.py                    # Shared CSS cards, hero banners & Plotly styling
├── requirements.txt                # Production runtime dependencies
├── DEVELOPMENT_LOG.md              # Engineering milestones & architectural decisions
└── README.md

## Local Setup & Execution

git clone [https://github.com/](https://github.com/)<your-username>/geography-of-recognition.git
cd geography-of-recognition
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt


python src/clean_and_enrich.py

streamlit run app.py


