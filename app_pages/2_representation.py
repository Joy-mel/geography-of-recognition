import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.theme import (
    CATEGORY_COLORS,
    NAVY_PRIMARY,
    NOBEL_GOLD,
    TEAL_POS,
    render_hero,
    style_plotly,
)

render_hero(
    eyebrow="Pillar 02 • Equity & Inclusion Analysis",
    title="Gender & Representation Across Disciplines",
    subtitle="Examining the historical gender gap in Nobel recognition, discipline-level disparities, and the post-2000 inflection point.",
)

df = st.session_state["filtered_df"]
ind_df = df[df["laureate_type"] == "individual"].copy()

if ind_df.empty:
    st.warning("No individual awards match your current sidebar filters.")
    st.stop()

# Standardize boolean female indicator
if "is_female" in ind_df.columns:
    ind_df["gender_label"] = ind_df["is_female"].map(
        {True: "Female", False: "Male", 1: "Female", 0: "Male"}
    )
elif "gender" in ind_df.columns:
    ind_df["gender_label"] = ind_df["gender"].str.capitalize()
else:
    st.error("Gender column not found in dataset.")
    st.stop()

valid_g = ind_df.dropna(subset=["gender_label"]).copy()
women_df = valid_g[valid_g["gender_label"] == "Female"]
overall_f_pct = (len(women_df) / len(valid_g) * 100) if len(valid_g) else 0.0

post_2000 = valid_g[valid_g["award_year"] >= 2000]
post_2000_pct = (
    (post_2000["gender_label"] == "Female").mean() * 100 if not post_2000.empty else 0.0
)

stem_cats = {"Physics", "Chemistry", "Physiology or Medicine"}
stem_df = valid_g[valid_g["category"].isin(stem_cats)]
stem_f_pct = (stem_df["gender_label"] == "Female").mean() * 100 if not stem_df.empty else 0.0

# --- Top KPI Strip ---
k1, k2, k3, k4 = st.columns(4)
k1.metric("Women Laureate Awards", f"{len(women_df):,}", f"Out of {len(valid_g):,} individual awards")
k2.metric("Overall Female Share", f"{overall_f_pct:.1f}%", "Historical baseline")
k3.metric("Post-2000 Female Share", f"{post_2000_pct:.1f}%", "Modern era acceleration")
k4.metric("STEM Female Share", f"{stem_f_pct:.1f}%", "Physics, Chemistry & Medicine")

st.markdown("<br>", unsafe_allow_html=True)

# --- Section 1: Category Parity Breakdown ---
st.subheader("1. Gender Split Across Nobel Categories")

col1, col2 = st.columns([1.25, 1], gap="large")

with col1:
    cat_cross = (
        pd.crosstab(valid_g["category"], valid_g["gender_label"], normalize="index")
        .mul(100)
        .reindex(columns=["Female", "Male"], fill_value=0.0)
        .sort_values("Female", ascending=True)
    )

    fig_pct = go.Figure()
    fig_pct.add_trace(
        go.Bar(
            y=cat_cross.index,
            x=cat_cross["Female"],
            name="Female (%)",
            orientation="h",
            marker_color=NOBEL_GOLD,
            text=[f"{v:.1f}%" for v in cat_cross["Female"]],
            textposition="outside",
            textfont=dict(color="#0F172A", size=11, weight="bold"),
        )
    )
    fig_pct.add_trace(
        go.Bar(
            y=cat_cross.index,
            x=cat_cross["Male"],
            name="Male (%)",
            orientation="h",
            marker_color="#CBD5E1",
        )
    )
    fig_pct.update_layout(
        barmode="stack",
        title="Female Share (%) by Discipline",
        xaxis=dict(range=[0, 108], title="Share of Individual Awards (%)"),
        yaxis=dict(title=""),
    )
    st.plotly_chart(style_plotly(fig_pct, height=400), use_container_width=True)

with col2:
    women_by_cat = (
        women_df["category"]
        .value_counts()
        .reindex(cat_cross.index, fill_value=0)
    )
    fig_cnt = go.Figure(
        go.Bar(
            x=women_by_cat.values,
            y=women_by_cat.index,
            orientation="h",
            marker_color=[CATEGORY_COLORS.get(c, NAVY_PRIMARY) for c in women_by_cat.index],
            text=women_by_cat.values,
            textposition="outside",
            textfont=dict(color="#0F172A", size=11),
        )
    )
    fig_cnt.update_layout(
        title="Total Awards Conferred to Women",
        xaxis=dict(range=[0, max(women_by_cat.max() * 1.25, 5)], title="Number of Awards"),
        yaxis=dict(title=""),
    )
    st.plotly_chart(style_plotly(fig_cnt, height=400), use_container_width=True)

st.divider()

# --- Section 2: Decadal Trajectory (STEM vs Non-STEM) ---
st.subheader("2. Historical Trajectory: STEM vs. Humanities & Peace")

valid_g["domain_group"] = valid_g["category"].apply(
    lambda c: "STEM (Physics, Chemistry, Medicine)" if c in stem_cats else "Peace, Literature & Economics"
)

dec_trend = (
    valid_g.dropna(subset=["award_decade"])
    .groupby(["award_decade", "domain_group"])
    .apply(lambda g: (g["gender_label"] == "Female").mean() * 100)
    .reset_index(name="female_pct")
)

fig_line = px.line(
    dec_trend,
    x="award_decade",
    y="female_pct",
    color="domain_group",
    markers=True,
    color_discrete_map={
        "STEM (Physics, Chemistry, Medicine)": NAVY_PRIMARY,
        "Peace, Literature & Economics": NOBEL_GOLD,
    },
    title="Female Share of Nobel Awards by Decade (%)",
    labels={"award_decade": "Decade", "female_pct": "Female Share (%)", "domain_group": "Domain"},
)
fig_line.update_traces(line=dict(width=3), marker=dict(size=8))
fig_line.add_vrect(
    x0=1998, x1=2026, fillcolor="rgba(180, 83, 9, 0.07)", line_width=0,
    annotation_text="Post-2000 Inflection", annotation_position="top left",
    annotation_font=dict(size=11, color="#B45309"),
)
st.plotly_chart(style_plotly(fig_line, height=410), use_container_width=True)

st.divider()

# --- Section 3: Top Host Countries for Women & Laureate Directory ---
st.subheader("3. Geographic Distribution & Directory of Women Laureates")

g_col1, g_col2 = st.columns([1, 1.45], gap="large")

with g_col1:
    top_w_countries = (
        women_df["recognition_country_now"]
        .dropna()
        .value_counts()
        .head(10)
        .sort_values(ascending=True)
    )
    fig_wc = go.Figure(
        go.Bar(
            x=top_w_countries.values,
            y=top_w_countries.index,
            orientation="h",
            marker_color=TEAL_POS,
            text=top_w_countries.values,
            textposition="outside",
            textfont=dict(color="#0F172A", size=11),
        )
    )
    fig_wc.update_layout(
        title="Top 10 Recognition Countries for Women",
        xaxis=dict(range=[0, max(top_w_countries.max() * 1.25, 5)], title="Awards"),
        yaxis=dict(title=""),
    )
    st.plotly_chart(style_plotly(fig_wc, height=400), use_container_width=True)

with g_col2:
    st.markdown("**Complete Directory of Women Laureates (Active Filter)**")
    display_cols = [
        c for c in ["award_year", "known_name", "category", "recognition_country_now", "motivation"]
        if c in women_df.columns
    ]
    st.dataframe(
        women_df[display_cols].sort_values("award_year", ascending=False),
        use_container_width=True,
        hide_index=True,
        height=365,
    )