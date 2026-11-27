import streamlit as st
import pandas as pd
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
    eyebrow="Pillar 01 • Spatial & Migration Analysis",
    title="The Geography of Nobel Recognition",
    subtitle="Tracing where laureates were born versus where institutions concentrated scientific and humanitarian prestige (1901–Present).",
)

df = st.session_state["filtered_df"]
ind_df = df[df["laureate_type"] == "individual"].copy()

if ind_df.empty:
    st.warning("No individual awards match your current sidebar filters.")
    st.stop()

# --- Top KPI Strip ---
valid_mig = ind_df.dropna(subset=["is_migrant_laureate"])
migrant_rate = valid_mig["is_migrant_laureate"].astype(bool).mean() * 100
unique_rec = ind_df["recognition_country_now"].nunique()
rec_counts = ind_df["recognition_country_now"].value_counts()
top_country = rec_counts.idxmax()
top_share = rec_counts.iloc[0] / rec_counts.sum() * 100
top5_share = rec_counts.head(5).sum() / rec_counts.sum() * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric("Individual Awards", f"{len(ind_df):,}", f"Across {unique_rec} host nations")
k2.metric("Top-5 Country Share", f"{top5_share:.1f}%", f"{top_country} leads at {top_share:.1f}%")
k3.metric("Migrant Laureate Rate", f"{migrant_rate:.1f}%", "Born ≠ Award-time country")
k4.metric("Cross-Border Flows", f"{int(valid_mig['is_migrant_laureate'].astype(bool).sum()):,}", "Relocated prior to award")

st.markdown("<br>", unsafe_allow_html=True)

# --- Section 1: High-Contrast Light Choropleth + Country Inspector ---
st.subheader("1. Global Footprint & Country Deep-Dive")

ctrl_col1, ctrl_col2 = st.columns([2, 1])
with ctrl_col1:
    geo_lens = st.radio(
        "Geographic Attribution Lens:",
        ["Recognition Country (Award-Time Affiliation / Residence)", "Birthplace (Modern Borders)"],
        horizontal=True,
    )
with ctrl_col2:
    animate_decades = st.toggle("Animate by Decade", value=False)

is_rec = "Recognition" in geo_lens
iso_col = "rec_iso3" if is_rec else "birth_iso3"
country_col = "recognition_country_now" if is_rec else "birth_country_now"
metric_label = "Recognised Laureates" if is_rec else "Born Laureates"

map_col, inspector_col = st.columns([1.65, 1], gap="large")

with map_col:
    if animate_decades:
        anim_df = (
            ind_df.dropna(subset=[iso_col, country_col, "award_decade"])
            .sort_values("award_decade")
            .groupby(["award_decade", iso_col, country_col], as_index=False)
            .size()
            .rename(columns={"size": "awards"})
        )
        fig_map = px.choropleth(
            anim_df,
            locations=iso_col,
            color="awards",
            hover_name=country_col,
            animation_frame="award_decade",
            color_continuous_scale=["#FEF3C7", "#F59E0B", "#EA580C", "#B91C1C"],
            range_color=[1, max(12, int(anim_df["awards"].quantile(0.95)))],
            projection="natural earth",
            labels={"awards": metric_label, "award_decade": "Decade"},
        )
    else:
        map_df = (
            ind_df.dropna(subset=[iso_col, country_col])
            .groupby([iso_col, country_col], as_index=False)
            .size()
            .rename(columns={"size": "awards"})
        )
        # Stepped editorial tiers so small and mid-sized nations stand out clearly
        tier_bins = [0, 1, 5, 20, 80, 150, 10000]
        tier_labels = ["1", "2–5", "6–20", "21–80", "81–150", "150+"]
        tier_colors = {
            "1": "#FDE68A",
            "2–5": "#FBBF24",
            "6–20": "#F59E0B",
            "21–80": "#EA580C",
            "81–150": "#DC2626",
            "150+": "#7F1D1D",
        }
        map_df["Award Tier"] = pd.cut(
            map_df["awards"], bins=tier_bins, labels=tier_labels
        ).astype(str)

        fig_map = px.choropleth(
            map_df,
            locations=iso_col,
            color="Award Tier",
            hover_name=country_col,
            hover_data={"awards": True, "Award Tier": False, iso_col: False},
            category_orders={"Award Tier": tier_labels},
            color_discrete_map=tier_colors,
            projection="natural earth",
            labels={"awards": metric_label},
        )

    fig_map.update_traces(marker_line_color="#FFFFFF", marker_line_width=0.7)
    fig_map.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=500,
        margin=dict(l=8, r=8, t=12, b=8),
        geo=dict(
            bgcolor="#F1F5F9",
            showframe=True,
            framecolor="#CBD5E1",
            showcoastlines=True,
            coastlinecolor="#94A3B8",
            showland=True,
            landcolor="#E2E8F0",
            showocean=True,
            oceancolor="#F1F5F9",
            showcountries=True,
            countrycolor="#CBD5E1",
        ),
        legend=dict(
            title=dict(text="Awards", font=dict(size=11, color="#0F172A")),
            orientation="h",
            yanchor="bottom",
            y=0.02,
            xanchor="left",
            x=0.02,
            bgcolor="rgba(255,255,255,0.92)",
            bordercolor="#CBD5E1",
            borderwidth=1,
            font=dict(size=11, color="#1E293B"),
        ),
    )
    st.plotly_chart(fig_map, use_container_width=True)

with inspector_col:
    available_countries = ind_df[country_col].value_counts().index.tolist()
    default_idx = available_countries.index("Germany") if "Germany" in available_countries else 0
    chosen_country = st.selectbox("Inspect Country Profile:", available_countries, index=default_idx)

    c_rec_df = ind_df[ind_df["recognition_country_now"] == chosen_country]
    c_born_df = ind_df[ind_df["birth_country_now"] == chosen_country]
    c_active_df = c_rec_df if is_rec else c_born_df
    net_delta = len(c_rec_df) - len(c_born_df)
    delta_str = (
        f"+{net_delta} net gain"
        if net_delta > 0
        else (f"{net_delta} net outflow" if net_delta < 0 else "Balanced (0)")
    )

    st.markdown(
        f"""
        <div class="spotlight-card">
            <div class="spotlight-title">📍 {chosen_country}</div>
            <div class="spotlight-sub">
                Recognised: <strong style="color:#B45309;">{len(c_rec_df)}</strong> &nbsp;|&nbsp;
                Born: <strong style="color:#0F172A;">{len(c_born_df)}</strong> &nbsp;|&nbsp;
                Balance: <strong style="color:{TEAL_POS if net_delta >= 0 else CORAL_NEG};">{delta_str}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not c_active_df.empty:
        # 1) Gender Split Horizontal Stacked Bar (STAT Editorial Style)
        g_series = c_active_df["is_female"].dropna().map(
            {True: "Female", False: "Male", 1: "Female", 0: "Male"}
        )
        g_counts = g_series.value_counts(normalize=True).mul(100)
        f_pct = g_counts.get("Female", 0.0)
        m_pct = g_counts.get("Male", 0.0)

        fig_g = go.Figure()
        fig_g.add_trace(
            go.Bar(
                y=["Gender"],
                x=[f_pct],
                name=f"Female ({f_pct:.1f}%)",
                orientation="h",
                marker_color="#0F3D5E",
                text=[f"Female {f_pct:.1f}%" if f_pct >= 12 else ""],
                textposition="inside",
                textfont=dict(color="#FFFFFF", size=11),
            )
        )
        fig_g.add_trace(
            go.Bar(
                y=["Gender"],
                x=[m_pct],
                name=f"Male ({m_pct:.1f}%)",
                orientation="h",
                marker_color="#14919B",
                text=[f"Male {m_pct:.1f}%"],
                textposition="inside",
                textfont=dict(color="#FFFFFF", size=11),
            )
        )
        fig_g.update_layout(
            barmode="stack",
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            height=82,
            margin=dict(l=8, r=8, t=26, b=4),
            title=dict(text="Gender Composition", font=dict(size=12, color="#475569")),
            xaxis=dict(visible=False, range=[0, 100]),
            yaxis=dict(visible=False),
            showlegend=False,
        )
        st.plotly_chart(fig_g, use_container_width=True)

        # 2) Category Breakdown Horizontal Bars
        cat_order = [
            "Physics",
            "Chemistry",
            "Physiology or Medicine",
            "Literature",
            "Peace",
            "Economic Sciences",
        ]
        cat_counts = (
            c_active_df["category"]
            .value_counts()
            .reindex(cat_order, fill_value=0)
            .sort_values(ascending=True)
        )
        fig_cat = go.Figure(
            go.Bar(
                x=cat_counts.values,
                y=cat_counts.index,
                orientation="h",
                marker_color=[CATEGORY_COLORS.get(c, NAVY_PRIMARY) for c in cat_counts.index],
                text=cat_counts.values,
                textposition="outside",
                textfont=dict(color="#0F172A", size=11),
            )
        )
        fig_cat.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            height=255,
            margin=dict(l=8, r=28, t=28, b=8),
            title=dict(text="Awards by Category", font=dict(size=12, color="#475569")),
            xaxis=dict(visible=False, range=[0, max(cat_counts.max() * 1.22, 2)]),
            yaxis=dict(tickfont=dict(size=11, color="#1E293B")),
        )
        st.plotly_chart(fig_cat, use_container_width=True)

st.divider()

# --- Section 2: Brain Drain Sankey & Net Talent Balance ---
st.subheader("2. Born Elsewhere, Recognised Elsewhere: Global Talent Flows")

col_left, col_right = st.columns([1.35, 1], gap="large")

with col_left:
    top_n_flows = st.slider("Top Cross-Border Corridors Displayed", 6, 18, 12)
    migrants_only = valid_mig[valid_mig["is_migrant_laureate"].astype(bool)]
    flows = (
        migrants_only.groupby(["birth_country_now", "recognition_country_now"])
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(top_n_flows)
    )

    if not flows.empty:
        sources = flows["birth_country_now"].unique().tolist()
        targets = [f"{c} (Host)" for c in flows["recognition_country_now"].unique().tolist()]
        labels = sources + targets
        node_colors = ["#475569"] * len(sources) + [NOBEL_GOLD] * len(targets)

        fig_sankey = go.Figure(
            data=[
                go.Sankey(
                    arrangement="snap",
                    node=dict(
                        pad=18,
                        thickness=16,
                        line=dict(color="#FFFFFF", width=0.8),
                        label=labels,
                        color=node_colors,
                    ),
                    link=dict(
                        source=[labels.index(s) for s in flows["birth_country_now"]],
                        target=[labels.index(f"{t} (Host)") for t in flows["recognition_country_now"]],
                        value=flows["count"],
                        color="rgba(180, 83, 9, 0.22)",
                    ),
                )
            ]
        )
        fig_sankey.update_layout(title="Bilateral Migration Corridors (Birthplace → Award Host)")
        st.plotly_chart(style_plotly(fig_sankey, height=450), use_container_width=True)

with col_right:
    born_c = valid_mig["birth_country_now"].value_counts()
    rec_c = valid_mig["recognition_country_now"].value_counts()
    balance = pd.DataFrame({"Born": born_c, "Recognised": rec_c}).fillna(0).astype(int)
    balance["Net"] = balance["Recognised"] - balance["Born"]

    top_imp = balance.sort_values("Net", ascending=False).head(6)
    top_exp = balance.sort_values("Net", ascending=True).head(6)
    net_df = pd.concat([top_imp, top_exp]).drop_duplicates().sort_values("Net")

    fig_net = go.Figure(
        go.Bar(
            x=net_df["Net"],
            y=net_df.index,
            orientation="h",
            marker_color=[TEAL_POS if v > 0 else CORAL_NEG for v in net_df["Net"]],
            text=[f"+{v}" if v > 0 else f"{v}" for v in net_df["Net"]],
            textposition="outside",
            textfont=dict(size=11, color="#0F172A"),
        )
    )
    fig_net.add_vline(x=0, line_width=1.2, line_color="#64748B")
    fig_net.update_layout(
        title="Net Importers vs. Net Exporters (Recognised − Born)",
        xaxis=dict(
            range=[net_df["Net"].min() * 1.24, net_df["Net"].max() * 1.2],
            title="Net Individual Awards",
        ),
    )
    st.plotly_chart(style_plotly(fig_net, height=450), use_container_width=True)

st.divider()

# --- Section 3: Continental Trajectory (Annotated) & Africa Spotlight ---
st.subheader("3. Continental Shifts & Historical Eras")

tab_cont, tab_africa, tab_decades = st.tabs(
    ["🌐 Continental Stacked Trajectory", "🌍 Africa Representation Spotlight", "📈 Top Countries Over Time"]
)

with tab_cont:
    cont_decade = (
        ind_df.dropna(subset=["rec_continent", "award_decade"])
        .groupby(["award_decade", "rec_continent"])
        .size()
        .reset_index(name="awards")
    )
    cont_palette = {
        "North America": "#1D4ED8",
        "Europe": "#0D9488",
        "Asia": "#D97706",
        "Africa": "#E11D48",
        "South America": "#7C3AED",
        "Oceania": "#64748B",
    }
    fig_cont = px.area(
        cont_decade,
        x="award_decade",
        y="awards",
        color="rec_continent",
        color_discrete_map=cont_palette,
        title="Continental Share of Nobel Recognitions Across Historical Eras",
        labels={"award_decade": "Decade", "awards": "Individual Awards", "rec_continent": "Continent"},
    )
    fig_cont.add_vrect(
        x0=1938, x1=1948, fillcolor="rgba(225, 29, 72, 0.08)", line_width=0,
        annotation_text="WWII Disruption", annotation_position="top left",
        annotation_font=dict(size=10, color="#BE123C"),
    )
    fig_cont.add_vrect(
        x0=1950, x1=1980, fillcolor="rgba(29, 78, 216, 0.06)", line_width=0,
        annotation_text="Post-War US Research Boom", annotation_position="top left",
        annotation_font=dict(size=10, color="#1D4ED8"),
    )
    st.plotly_chart(style_plotly(fig_cont, height=430), use_container_width=True)

with tab_africa:
    africa_df = ind_df[
        (ind_df["birth_continent"] == "Africa") | (ind_df["rec_continent"] == "Africa")
    ].copy()

    a1, a2 = st.columns([1.2, 1], gap="large")
    with a1:
        if not africa_df.empty:
            af_cat = (
                africa_df.groupby(["award_decade", "category"])
                .size()
                .reset_index(name="awards")
            )
            fig_af = px.bar(
                af_cat,
                x="award_decade",
                y="awards",
                color="category",
                color_discrete_map=CATEGORY_COLORS,
                title="African-Born or African-Affiliated Laureates by Decade & Category",
                labels={"award_decade": "Decade", "awards": "Laureates", "category": "Category"},
            )
            st.plotly_chart(style_plotly(fig_af, height=390), use_container_width=True)
        else:
            st.info("No African laureates in the selected year/category range.")

    with a2:
        st.markdown("**Laureates Born or Recognised in Africa**")
        cols_show = ["award_year", "known_name", "category", "birth_country_now", "recognition_country_now"]
        st.dataframe(
            africa_df[cols_show].sort_values("award_year", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=355,
        )

with tab_decades:
    top7_countries = ind_df["recognition_country_now"].value_counts().head(7).index
    dec_country = (
        ind_df[ind_df["recognition_country_now"].isin(top7_countries)]
        .groupby(["award_decade", "recognition_country_now"])
        .size()
        .reset_index(name="awards")
    )
    fig_dec = px.line(
        dec_country,
        x="award_decade",
        y="awards",
        color="recognition_country_now",
        markers=True,
        title="National Dominance Trajectory: Top 7 Host Countries by Decade",
        labels={"award_decade": "Decade", "awards": "Individual Awards", "recognition_country_now": "Country"},
    )
    fig_dec.update_traces(line=dict(width=2.6), marker=dict(size=7))
    st.plotly_chart(style_plotly(fig_dec, height=430), use_container_width=True)