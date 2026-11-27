import streamlit as st
import pandas as pd
from src.theme import inject_custom_css

st.set_page_config(
    page_title="The Geography of Recognition",
    layout="wide",
)

inject_custom_css()


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_parquet("data/processed/nobel_enriched.parquet")
    if "award_decade" not in df.columns and "award_year" in df.columns:
        df["award_decade"] = (df["award_year"] // 10) * 10
    return df


df = load_data()

# --- Global Sidebar Filters ---
st.sidebar.markdown("### NOBEL ANALYTICS")
st.sidebar.caption("1901 – Present • Official API v2.1")
st.sidebar.divider()
st.sidebar.subheader("Global Filters")

min_yr, max_yr = int(df["award_year"].min()), int(df["award_year"].max())
year_range = st.sidebar.slider("Award Year Range", min_yr, max_yr, (min_yr, max_yr))

categories = sorted(df["category"].dropna().unique())
selected_cats = st.sidebar.multiselect("Nobel Categories", categories, default=categories)

filtered_df = df[
    (df["award_year"].between(year_range[0], year_range[1]))
    & (df["category"].isin(selected_cats))
].copy()

st.session_state["filtered_df"] = filtered_df
st.sidebar.markdown(
    f"<div style='padding:10px 12px;border-radius:8px;background:#F8FAFC;border:1px solid #CBD5E1;"
    f"font-size:0.85rem;color:#334155;'>Active Sample: <strong style='color:#B45309;'>"
    f"{len(filtered_df):,}</strong> recognitions</div>",
    unsafe_allow_html=True,
)

# --- Multi-Page Navigation ---
pages = [
    st.Page("app_pages/1_location.py", title="01 — Global Distribution"),
    st.Page("app_pages/2_representation.py", title="02 — Gender & Representation"),
    st.Page("app_pages/3_timeline.py", title="03 — Evolution & Timeline"),
    st.Page("app_pages/4_institutions.py", title="04 — Institutions"),
    st.Page("app_pages/5_language_nlp.py", title="05 — Language of Achievement"),
]

pg = st.navigation(pages, position="sidebar")
pg.run()