import html

import plotly.graph_objects as go
import streamlit as st

import adm_theme

# ADM UI Kit v3.1.1 "Archive". adm_theme.apply() sets the page look. This module adds the
# suite's cards, empty and error states, and the suite's Plotly title, height and margins.
_CARD_CSS = """
<style>
.adm-card {
    background-color: #FFFEFA;
    color: #13211D;
    border: 1px solid #D2CBB8;
    border-radius: 2px;
    box-shadow: 0 2px 0 #D2CBB8;
    padding: 16px;
    margin-bottom: 16px;
}
.adm-empty, .adm-error {
    background-color: #FFFEFA;
    color: #13211D;
    border: 1.5px solid #13211D;
    border-radius: 2px;
    padding: 16px;
    margin: 12px 0;
    font-weight: 600;
}
.adm-error {
    border-color: #C81E1E;
    color: #A91B1B;
}
/* Status is colour plus shape plus label: info is a blue diamond, error is a red square. */
.adm-empty::before, .adm-error::before {
    content: "";
    display: inline-block;
    width: 10px;
    height: 10px;
    margin-right: 10px;
    vertical-align: 1px;
}
.adm-empty::before {
    background-color: #1E3A8A;
    transform: rotate(45deg);
}
.adm-error::before {
    background-color: #C81E1E;
}
/* The suite puts long text in metric deltas. Let it wrap, so no figure is cut off. */
[data-testid="stMetricDelta"] [data-testid="stMarkdownContainer"], [data-testid="stMetricDelta"] p {
    white-space: normal;
    overflow: visible;
    text-overflow: clip;
}
</style>
"""


def esc(raw_text: object) -> str:
    return html.escape(str(raw_text))


def inject_card_css() -> None:
    st.html(_CARD_CSS)


def apply_kit_plotly(fig: go.Figure, title: str, height: int = 420) -> go.Figure:
    adm_theme.plotly_layout(
        fig,
        height=height,
        margin=dict(l=40, r=24, t=52, b=40),
    )
    # 15 px titles, as before: the suite has long chart titles in half-width columns.
    fig.update_layout(title=dict(text=title, x=0.01, font=dict(size=15)))
    return fig


def render_empty_state(message: str) -> None:
    st.markdown(
        f'<div class="adm-empty">EMPTY STATE: {esc(message)}</div>',
        unsafe_allow_html=True,
    )


def render_error_state(message: str) -> None:
    st.markdown(
        f'<div class="adm-error">ERROR STATE: {esc(message)}</div>',
        unsafe_allow_html=True,
    )
