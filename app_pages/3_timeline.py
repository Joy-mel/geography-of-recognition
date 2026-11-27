import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from src.theme import (
    CATEGORY_COLORS,
    NAVY_PRIMARY,
    NOBEL_GOLD,
    TEAL_POS,
    CORAL_NEG,
    render_hero,
    style_plotly,
)

render_hero(
    eyebrow="Pillar 03 • Longitudinal Dynamics",
    title="Evolution of Achievement & Recognition",
    subtitle="How laureate age at award, collaborative prize-sharing, and wartime interruptions have reshaped Nobel recognition since 1901.",
)

df = st.session_state["filtered_df"].copy()

if df.empty:
    st.warning("No awards match your current sidebar filters.")
    st.stop()

ind_df = df[df["laureate_type"] == "individual"].copy()
org_df = df[df["laureate_type"] == "organization"].copy()

# Safely derive age_at_award if not already present
if "age_at_award" not in ind_df.columns:
    if "birth_year" in ind_df.columns:
        ind_df["age_at_award"] = ind_df["award_year"] - pd.to_numeric(ind_df["birth_year"], errors="coerce")
    elif "birth_date" in ind_df.columns:
        birth_yr = pd.to_datetime(ind_df["birth_date"], errors="coerce").dt.year
        ind_df["age_at_award"] = ind_df["award_year"] - birth_yr

age_df = ind_df.dropna(subset=["age_at_award"]).copy()
age_df = age_df[(age_df["age_at_award"] >= 15) & (age_df["age_at_award"] <= 105)]

# Derive prize sharing (number of laureates sharing a category-year prize)
share_counts = (
    df.groupby(["award_year", "category"])
    .size()
    .reset_index(name="laureates_in_prize")
)
share_counts["share_type"] = share_counts["laureates_in_prize"].map(
    lambda n: "Solo (1 Laureate)" if n == 1 else ("Shared by 2" if n == 2 else "Shared by 3+")
)
solo_rate = (share_counts["laureates_in_prize"] == 1).mean() * 100 if not share_counts.empty else 0.0

# --- Top KPI Strip ---
k1, k2, k3, k4 = st.columns(4)
if not age_df.empty:
    median_age = age_df["age_at_award"].median()
    youngest = age_df.loc[age_df["age_at_award"].idxmin()]
    oldest = age_df.loc[age_df["age_at_award"].idxmax()]
    k1.metric("Median Age at Award", f"{median_age:.0f} yrs", f"Mean: {age_df['age_at_award'].mean():.1f} yrs")
    k2.metric("Youngest Laureate", f"{int(youngest['age_at_award'])} yrs", f"{youngest['known_name']} ({int(youngest['award_year'])})")
    k3.metric("Oldest Laureate", f"{int(oldest['age_at_award'])} yrs", f"{oldest['known_name']} ({int(oldest['award_year'])})")
else:
    k1.metric("Median Age at Award", "N/A")
    k2.metric("Youngest Laureate", "N/A")
    k3.metric("Oldest Laureate", "N/A")
k4.metric("Solo Prize Rate", f"{solo_rate:.1f}%", f"{len(org_df)} organizational awards")

st.markdown("<br>", unsafe_allow_html=True)

# --- Section 1: Age at Recognition Over Time & By Category ---
st.subheader("1. The Rising Age of Recognition")

if not age_df.empty:
    age_col1, age_col2 = st.columns([1.35, 1], gap="large")

    with age_col1:
        dec_age = (
            age_df.groupby(["award_decade", "category"], as_index=False)["age_at_award"]
            .median()
        )
        fig_age_trend = px.line(
            dec_age,
            x="award_decade",
            y="age_at_award",
            color="category",
            markers=True,
            color_discrete_map=CATEGORY_COLORS,
            title="Median Laureate Age by Decade & Category",
            labels={"award_decade": "Decade", "age_at_award": "Median Age (Years)", "category": "Category"},
        )
        fig_age_trend.update_traces(line=dict(width=2.4), marker=dict(size=6))
        st.plotly_chart(style_plotly(fig_age_trend, height=420), use_container_width=True)

    with age_col2:
        fig_box = px.box(
            age_df,
            x="age_at_award",
            y="category",
            color="category",
            color_discrete_map=CATEGORY_COLORS,
            title="Age Distribution by Category",
            labels={"age_at_award": "Age at Award (Years)", "category": ""},
        )
        fig_box.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_box, height=420), use_container_width=True)

st.divider()

# --- Section 2: From Solo Breakthroughs to Multi-Laureate Teams ---
st.subheader("2. From Solo Breakthroughs to Multi-Laureate Teams")

share_col1, share_col2 = st.columns([1.35, 1], gap="large")

with share_col1:
    share_counts["award_decade"] = (share_counts["award_year"] // 10) * 10
    dec_share = (
        share_counts.groupby(["award_decade", "share_type"])
        .size()
        .reset_index(name="prizes")
    )
    dec_share["pct"] = (
        dec_share["prizes"] / dec_share.groupby("award_decade")["prizes"].transform("sum") * 100
    )
    fig_share = px.bar(
        dec_share,
        x="award_decade",
        y="pct",
        color="share_type",
        barmode="stack",
        color_discrete_map={
            "Solo (1 Laureate)": NAVY_PRIMARY,
            "Shared by 2": TEAL_POS,
            "Shared by 3+": NOBEL_GOLD,
        },
        title="Share of Solo vs. Multi-Laureate Prizes by Decade (%)",
        labels={"award_decade": "Decade", "pct": "Share of Prizes (%)", "share_type": "Prize Structure"},
    )
    fig_share.update_yaxes(range=[0, 100])
    st.plotly_chart(style_plotly(fig_share, height=410), use_container_width=True)

with share_col2:
    cat_share = (
        share_counts.groupby(["category", "share_type"])
        .size()
        .reset_index(name="prizes")
    )
    cat_share["pct"] = (
        cat_share["prizes"] / cat_share.groupby("category")["prizes"].transform("sum") * 100
    )
    fig_cat_share = px.bar(
        cat_share,
        y="category",
        x="pct",
        color="share_type",
        orientation="h",
        barmode="stack",
        color_discrete_map={
            "Solo (1 Laureate)": NAVY_PRIMARY,
            "Shared by 2": TEAL_POS,
            "Shared by 3+": NOBEL_GOLD,
        },
        title="Collaboration Rate by Discipline (%)",
        labels={"pct": "Share of Prizes (%)", "category": "", "share_type": "Prize Structure"},
    )
    fig_cat_share.update_xaxes(range=[0, 100])
    st.plotly_chart(style_plotly(fig_cat_share, height=410), use_container_width=True)