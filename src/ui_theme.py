import html
from typing import Dict
import plotly.graph_objects as go
import streamlit as st

BAUHAUS_PALETTE: Dict[str, str] = {
    "bg": "#F4F3EF",
    "surface": "#FFFFFF",
    "ink": "#111111",
    "muted": "#555555",
    "border": "#111111",
    "red": "#D92B2B",
    "blue": "#1D4ED8",
    "yellow": "#EAB308",
    "green": "#15803D",
    "grid": "#E2E0D8",
}


def esc(raw_text: object) -> str:
    return html.escape(str(raw_text))


def inject_bauhaus_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F4F3EF;
            color: #111111;
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        }
        h1, h2, h3, h4 {
            color: #111111 !important;
            font-weight: 700 !important;
            letter-spacing: -0.02em;
            text-transform: uppercase;
        }
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 2px solid #111111;
            padding: 14px 16px;
            border-radius: 0px;
            box-shadow: 4px 4px 0px #111111;
        }
        .bauhaus-card {
            background-color: #FFFFFF;
            border: 2px solid #111111;
            padding: 16px;
            margin-bottom: 16px;
            box-shadow: 4px 4px 0px #111111;
        }
        .bauhaus-empty, .bauhaus-error {
            background-color: #FFFFFF;
            border: 2px solid #D92B2B;
            padding: 16px;
            margin: 12px 0;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_bauhaus_plotly(fig: go.Figure, title: str, height: int = 420) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=title.upper(),
            font=dict(family="Helvetica Neue, Arial, sans-serif", size=15, color="#111111"),
            x=0.01,
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Helvetica Neue, Arial, sans-serif", size=12, color="#111111"),
        height=height,
        margin=dict(l=40, r=24, t=52, b=40),
        xaxis=dict(
            showgrid=True,
            gridcolor="#E2E0D8",
            linecolor="#111111",
            linewidth=2,
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E2E0D8",
            linecolor="#111111",
            linewidth=2,
        ),
        legend=dict(
            bgcolor="#F4F3EF",
            bordercolor="#111111",
            borderwidth=1,
        ),
    )
    return fig


def render_empty_state(message: str) -> None:
    st.markdown(
        f'<div class="bauhaus-empty">EMPTY STATE: {esc(message)}</div>',
        unsafe_allow_html=True,
    )


def render_error_state(message: str) -> None:
    st.markdown(
        f'<div class="bauhaus-error">ERROR STATE: {esc(message)}</div>',
        unsafe_allow_html=True,
    )
