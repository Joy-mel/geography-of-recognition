from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.theme import (
    CATEGORY_COLORS,
    NAVY_PRIMARY,
    NOBEL_GOLD,
    render_hero,
    style_plotly,
)

render_hero(
    eyebrow="Pillar 04 • Institutional Gravity",
    title="Universities, Labs & Centers of Nobel Influence",
    subtitle="Mapping the concentration of award-time institutional affiliations across universities, national academies, and research institutes.",
)

df = st.session_state["filtered_df"].copy()
ind_df = df[df["laureate_type"] == "individual"].copy()


@st.cache_data
def load_affiliations() -> pd.DataFrame:
    aff_path = Path("data/processed/affiliations.parquet")
    if aff_path.exists():
        return pd.read_parquet(aff_path)
    return pd.DataFrame()


aff_raw = load_affiliations()

# Build unified (award_year, category, laureate_id, known_name, institution, inst_country) table
if not aff_raw.empty and "laureate_id" in aff_raw.columns:
    name_col = next((c for c in ["affiliation_name", "institution_name", "name"] if c in aff_raw.columns), None)
    country_col = next((c for c in ["affiliation_country_now", "affiliation_country", "country_now", "country"] if c in aff_raw.columns), None)

    if name_col:
        aff_clean = aff_raw.rename(columns={name_col: "institution"})
        if country_col:
            aff_clean = aff_clean.rename(columns={country_col: "inst_country"})
        else:
            aff_clean["inst_country"] = "Unknown"

        join_keys = [k for k in ["laureate_id", "award_year", "category"] if k in aff_clean.columns and k in ind_df.columns]
        inst_df = ind_df.merge(
            aff_clean[join_keys + ["institution", "inst_country"]].drop_duplicates(),
            on=join_keys,
            how="inner",
        )
    else:
        inst_df = pd.DataFrame()
else:
    # Fallback if affiliation columns are already flat inside nobel_enriched.parquet
    flat_inst = next((c for c in ["affiliation_name", "institution", "affiliation"] if c in ind_df.columns), None)
    if flat_inst:
        inst_df = ind_df.rename(columns={flat_inst: "institution"}).copy()
        inst_df["inst_country"] = inst_df.get("recognition_country_now", "Unknown")
    else:
        inst_df = pd.DataFrame()

if inst_df.empty or "institution" not in inst_df.columns:
    st.info(
        "Institutional affiliation records were not found in `data/processed/affiliations.parquet` "
        "or `nobel_enriched.parquet` for the active filter."
    )
    st.stop()

inst_df = inst_df.dropna(subset=["institution"]).copy()
inst_df["institution"] = inst_df["institution"].astype(str).str.strip()
inst_df = inst_df[inst_df["institution"] != ""]
inst_df["inst_country"] = inst_df["inst_country"].fillna(inst_df.get("recognition_country_now", "Unknown"))

# --- Top KPI Strip ---
inst_counts = inst_df["institution"].value_counts()
top_inst = inst_counts.idxmax()
top_inst_n = inst_counts.iloc[0]
top10_share = inst_counts.head(10).sum() / len(inst_df) * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric("Institutional Affiliations", f"{len(inst_df):,}", "Award-time appointments")
k2.metric("Distinct Institutions", f"{inst_df['institution'].nunique():,}", f"Across {inst_df['inst_country'].nunique()} countries")
k3.metric("Top Institution", f"{top_inst_n} awards", top_inst)
k4.metric("Top-10 Concentration", f"{top10_share:.1f}%", "Share of all institutional links")

st.markdown("<br>", unsafe_allow_html=True)

# --- Section 1: Top Nobel Institutions Stacked by Category ---
st.subheader("1. Leading Nobel Institutions by Discipline")

top_n = st.slider("Number of Top Institutions Displayed", 10, 25, 15)
top_names = inst_counts.head(top_n).index.tolist()

top_inst_cat = (
    inst_df[inst_df["institution"].isin(top_names)]
    .groupby(["institution", "category"])
    .size()
    .reset_index(name="awards")
)

fig_inst = px.bar(
    top_inst_cat,
    x="awards",
    y="institution",
    color="category",
    orientation="h",
    category_orders={"institution": top_names[::-1]},
    color_discrete_map=CATEGORY_COLORS,
    title=f"Top {top_n} Institutions by Award-Time Affiliation & Category",
    labels={"awards": "Laureate Affiliations", "institution": "", "category": "Category"},
)
st.plotly_chart(style_plotly(fig_inst, height=max(440, top_n * 28)), use_container_width=True)

st.divider()

# --- Section 2: Geographic Clustering (Treemap) & Institutional Inspector ---
st.subheader("2. Institutional Clustering & Laureate Roster")

t_col1, t_col2 = st.columns([1.25, 1], gap="large")

with t_col1:
    tree_df = (
        inst_df[inst_df["institution"].isin(inst_counts.head(35).index)]
        .groupby(["inst_country", "institution"])
        .size()
        .reset_index(name="awards")
    )
    fig_tree = px.treemap(
        tree_df,
        path=[px.Constant("Global Top 35 Institutions"), "inst_country", "institution"],
        values="awards",
        color="awards",
        color_continuous_scale=["#DBEAFE", "#3B82F6", "#1E3A8A"],
        title="Concentration of Top 35 Nobel Institutions by Country",
    )
    fig_tree.update_traces(textinfo="label+value", root_color="#F8FAFC")
    st.plotly_chart(style_plotly(fig_tree, height=440), use_container_width=True)

with t_col2:
    chosen_inst = st.selectbox("Inspect Institution Laureates:", top_names, index=0)
    sub_inst = inst_df[inst_df["institution"] == chosen_inst].sort_values("award_year", ascending=False)

    st.markdown(
        f"""
        <div class="spotlight-card">
            <div class="spotlight-title">🏛️ {chosen_inst}</div>
            <div class="spotlight-sub">
                Location: <strong>{sub_inst['inst_country'].iloc[0]}</strong> &nbsp;|&nbsp;
                Recognitions: <strong style="color:#B45309;">{len(sub_inst)}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    show_cols = [c for c in ["award_year", "known_name", "category", "motivation"] if c in sub_inst.columns]
    st.dataframe(
        sub_inst[show_cols],
        use_container_width=True,
        hide_index=True,
        height=330,
    )