import re
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.decomposition import NMF
from nltk.stem import SnowballStemmer
from src.theme import (
    CATEGORY_COLORS,
    NAVY_PRIMARY,
    NOBEL_GOLD,
    render_hero,
    style_plotly,
)

render_hero(
    eyebrow="Pillar 05 • Computational Text Analysis (NLP)",
    title="The Language of Achievement",
    subtitle="Extracting signature scientific concepts, historical vocabulary shifts, and latent research themes from Nobel Prize citations.",
)

df = st.session_state["filtered_df"].copy()
mot_df = df.dropna(subset=["motivation"]).copy()
mot_df = mot_df[mot_df["motivation"].astype(str).str.strip() != ""]

if len(mot_df) < 10:
    st.warning("Select a wider year or category range (at least 10 citations) for NLP analysis.")
    st.stop()

# Ensure motivation_clean exists even if loaded from an older parquet
if "motivation_clean" not in mot_df.columns:
    stop_words = set(ENGLISH_STOP_WORDS) | {
        "discovery", "discoveries", "work", "prize", "award", "contribution", "contributions", "field", "research"
    }
    stemmer = SnowballStemmer("english")
    mot_df["motivation_clean"] = mot_df["motivation"].astype(str).apply(
        lambda t: " ".join(stemmer.stem(w) for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in stop_words)
    )

mot_df = mot_df[mot_df["motivation_clean"].astype(str).str.strip() != ""].copy()

# --- Top KPI Strip ---
word_counts = mot_df["motivation"].astype(str).str.split().str.len()
vocab_vec = TfidfVectorizer(max_features=5000)
vocab_mat = vocab_vec.fit_transform(mot_df["motivation_clean"])
top_global_idx = np.asarray(vocab_mat.sum(axis=0)).ravel().argmax()
top_global_term = vocab_vec.get_feature_names_out()[top_global_idx]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Analyzed Citations", f"{len(mot_df):,}", "Official Nobel motivations")
k2.metric("Unique Root Terms", f"{len(vocab_vec.get_feature_names_out()):,}", "Post-stopword vocabulary")
k3.metric("Avg. Citation Length", f"{word_counts.mean():.1f} words", f"Max: {word_counts.max()} words")
k4.metric("Top Signature Stem", f"“{top_global_term}”", "Highest cumulative TF-IDF")

st.markdown("<br>", unsafe_allow_html=True)

# --- Section 1: Distinctive Language by Nobel Category (TF-IDF Heatmap) ---
st.subheader("1. Signature Vocabulary by Discipline (TF-IDF Heatmap)")

if mot_df["category"].nunique() >= 2:
    n_terms = st.slider("Number of Top Distinctive Terms / Bigrams", 10, 24, 16)
    cat_docs = mot_df.groupby("category", as_index=False)["motivation_clean"].apply(" ".join)

    vec = TfidfVectorizer(max_features=n_terms, ngram_range=(1, 2))
    tfidf_mat = vec.fit_transform(cat_docs["motivation_clean"])
    tfidf_df = pd.DataFrame(
        tfidf_mat.toarray(),
        index=cat_docs["category"],
        columns=vec.get_feature_names_out(),
    )

    fig_heat = px.imshow(
        tfidf_df,
        color_continuous_scale=["#F8FAFC", "#BAE6FD", "#0284C7", "#0F3D5E"],
        aspect="auto",
        title="TF-IDF Importance of Top Terms & Bigrams Across Nobel Categories",
        labels=dict(x="Root Term / Bigram", y="Nobel Category", color="TF-IDF Score"),
    )
    fig_heat.update_xaxes(tickangle=-35)
    st.plotly_chart(style_plotly(fig_heat, height=400), use_container_width=True)
else:
    st.info("Select at least two Nobel categories in the sidebar to compare cross-discipline TF-IDF heatmaps.")

st.divider()

# --- Section 2: Historical Era Vocabulary Shifts ---
st.subheader("2. How the Language of Discovery Evolved Across Eras")


def map_era(yr: int) -> str:
    if yr <= 1945:
        return "1901–1945: Classical & Atomic Foundations"
    if yr <= 1989:
        return "1946–1989: Cold War & Molecular Revolution"
    return "1990–Present: Genomics, Quantum & Global Era"


mot_df["era"] = mot_df["award_year"].apply(map_era)
era_order = [
    "1901–1945: Classical & Atomic Foundations",
    "1946–1989: Cold War & Molecular Revolution",
    "1990–Present: Genomics, Quantum & Global Era",
]
available_eras = [e for e in era_order if e in mot_df["era"].unique()]

if len(available_eras) >= 1:
    era_cols = st.columns(len(available_eras), gap="medium")
    era_docs = mot_df.groupby("era", as_index=False)["motivation_clean"].apply(" ".join)
    era_vec = TfidfVectorizer(max_features=400, ngram_range=(1, 2))
    era_mat = era_vec.fit_transform(era_docs["motivation_clean"])
    feature_names = era_vec.get_feature_names_out()

    for idx, era_name in enumerate(available_eras):
        row_idx = era_docs.index[era_docs["era"] == era_name][0]
        scores = era_mat[row_idx].toarray().ravel()
        top_idx = scores.argsort()[-8:][::-1]
        era_top = pd.DataFrame(
            {"term": feature_names[top_idx], "score": scores[top_idx]}
        ).sort_values("score", ascending=True)

        with era_cols[idx]:
            fig_e = go.Figure(
                go.Bar(
                    x=era_top["score"],
                    y=era_top["term"],
                    orientation="h",
                    marker_color=[NAVY_PRIMARY, "#0D9488", NOBEL_GOLD][idx % 3],
                    text=[f"{s:.2f}" for s in era_top["score"]],
                    textposition="outside",
                    textfont=dict(size=10, color="#0F172A"),
                )
            )
            fig_e.update_layout(
                title=dict(text=era_name.split(":")[0], font=dict(size=13, color="#0F172A")),
                xaxis=dict(visible=False, range=[0, era_top["score"].max() * 1.28]),
                yaxis=dict(tickfont=dict(size=11)),
            )
            st.plotly_chart(style_plotly(fig_e, height=320), use_container_width=True)

st.divider()

# --- Section 3: Latent Topic Modeling (NMF) & Citation Search ---
st.subheader("3. Latent Thematic Clusters & Citation Explorer")

nlp_col1, nlp_col2 = st.columns([1.15, 1.25], gap="large")

with nlp_col1:
    n_topics = min(5, max(2, mot_df["category"].nunique()))
    nmf_vec = TfidfVectorizer(max_features=1000, min_df=2)
    X_nmf = nmf_vec.fit_transform(mot_df["motivation_clean"])

    if X_nmf.shape[1] >= n_topics:
        nmf = NMF(n_components=n_topics, random_state=42, init="nndsvda")
        W = nmf.fit_transform(X_nmf)
        H = nmf.components_
        terms = nmf_vec.get_feature_names_out()

        topic_labels = []
        for t_idx, comp in enumerate(H):
            top_words = [terms[i] for i in comp.argsort()[-3:][::-1]]
            topic_labels.append(f"Topic {t_idx + 1}: {', '.join(top_words)}")

        mot_df["dominant_topic"] = [topic_labels[i] for i in W.argmax(axis=1)]
        topic_cat = (
            mot_df.groupby(["dominant_topic", "category"])
            .size()
            .reset_index(name="citations")
        )
        fig_topic = px.bar(
            topic_cat,
            x="citations",
            y="dominant_topic",
            color="category",
            orientation="h",
            color_discrete_map=CATEGORY_COLORS,
            title="Discovered NMF Topic Clusters Across Categories",
            labels={"citations": "Citations", "dominant_topic": "", "category": "Category"},
        )
        st.plotly_chart(style_plotly(fig_topic, height=390), use_container_width=True)

with nlp_col2:
    st.markdown("**Search Original Nobel Award Motivations**")
    query = st.text_input("Filter citations by keyword (e.g., quantum, peace, cell, market, novel):", value="")
    search_df = mot_df
    if query.strip():
        search_df = mot_df[mot_df["motivation"].str.contains(query.strip(), case=False, na=False)]

    st.caption(f"Showing {len(search_df):,} matching citations")
    disp_cols = [c for c in ["award_year", "known_name", "category", "motivation"] if c in search_df.columns]
    st.dataframe(
        search_df[disp_cols].sort_values("award_year", ascending=False),
        use_container_width=True,
        hide_index=True,
        height=305,
    )