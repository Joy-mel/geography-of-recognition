import streamlit as st
import plotly.graph_objects as go

NOBEL_GOLD = "#B45309"
NAVY_PRIMARY = "#0F3D5E"
TEAL_POS = "#0D9488"
CORAL_NEG = "#E11D48"

# High-contrast, publication-grade category colors for light backgrounds
CATEGORY_COLORS = {
    "Physics": "#1D4ED8",                 # Royal Blue
    "Chemistry": "#7C3AED",               # Deep Violet
    "Physiology or Medicine": "#0D9488",  # Teal
    "Literature": "#D97706",              # Warm Amber
    "Peace": "#059669",                   # Emerald
    "Economic Sciences": "#E11D48",       # Crimson Rose
}


def inject_custom_css() -> None:
    """Inject clean editorial light-mode styling for cards, headers, and metrics."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }
        /* Crisp White KPI Cards with Subtle Shadow */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #B45309;
            border-radius: 10px;
            padding: 14px 18px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetric"] label {
            color: #64748B !important;
            font-size: 0.78rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #0F172A !important;
            font-size: 1.75rem !important;
            font-weight: 700 !important;
        }
        /* Editorial Light Hero Header */
        .nobel-hero {
            background: linear-gradient(135deg, #FFFFFF 0%, #FEFCE8 100%);
            border: 1px solid #E2E8F0;
            border-left: 5px solid #B45309;
            border-radius: 10px;
            padding: 20px 26px;
            margin-bottom: 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .nobel-hero .eyebrow {
            color: #B45309;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 4px;
        }
        .nobel-hero h1 {
            color: #0F172A;
            font-size: 1.85rem;
            font-weight: 800;
            margin: 0 0 6px 0;
            letter-spacing: -0.015em;
        }
        .nobel-hero p {
            color: #475569;
            font-size: 0.95rem;
            margin: 0;
        }
        /* Country Spotlight Header Card */
        .spotlight-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #0F3D5E;
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 6px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }
        .spotlight-title {
            font-size: 1.2rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 2px;
        }
        .spotlight-sub {
            font-size: 0.85rem;
            color: #475569;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="nobel-hero">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig: go.Figure, height: int = 430) -> go.Figure:
    """Apply clean light-mode editorial styling across all charts."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, -apple-system, sans-serif", color="#1E293B", size=12),
        title=dict(font=dict(size=15, color="#0F172A")),
        height=height,
        margin=dict(l=16, r=16, t=46, b=16),
        legend=dict(
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(size=11, color="#334155"),
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#CBD5E1", font_color="#0F172A"),
    )
    fig.update_xaxes(gridcolor="#F1F5F9", zerolinecolor="#CBD5E1", linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#F1F5F9", zerolinecolor="#CBD5E1", linecolor="#CBD5E1")
    return fig