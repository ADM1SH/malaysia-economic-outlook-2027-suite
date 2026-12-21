"""ADM UI Kit v3.1.1 "Archive" helpers for Streamlit apps.

Colours and fonts are in .streamlit/config.toml (light only). This module adds the Archive details
that the config cannot set: the drafting grid, the paper grain, plates behind text on the grid, the double rule under headings, mono labels, framed
metrics and charts, and 44 px buttons. It also gives the kit colours for charts. Streamlit only, no
extra packages.

Use:
    import adm_theme
    adm_theme.apply()                    # once, after st.set_page_config()
    adm_theme.plotly_layout(fig)         # kit fonts, grid and colours on a Plotly figure
    adm_theme.C["chart"][0]              # chart-1 ... chart-5, then C["red"], C["ink"], ...

Panels: a container with a key that starts with "adm_" is a surface panel.
    st.container(border=True, key="adm_main")      # the main card, with crosshair ticks (one per view)
    st.container(border=True, key="adm_cite_1")    # a citation; bold text in it is a mono navy label
"""
import streamlit as st

C = {
    "paper": "#F4F1E8", "surface": "#FFFEFA", "raised": "#E8E3D5", "ink": "#13211D",
    "graphite": "#4A5551", "line": "#D2CBB8", "blue": "#1E3A8A", "red": "#C81E1E",
    "red_text": "#A91B1B", "yellow": "#D99A1E", "yellow_text": "#7F5700", "green": "#1B5E40",
    # Charts use chart-1 to chart-5 in this order. A sixth series folds into Other.
    "chart": ["#2D5BC4", "#B07D00", "#7A52B8", "#D7261E", "#00897B"],
}

_CSS = """
<style>
.stApp {
  --adm-grain: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n' x='0' y='0' width='100%25' height='100%25' color-interpolation-filters='sRGB'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' seed='7' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0.29 0 0 0 0 0.333 0 0 0 0 0.318 5 0 0 0 -2'/%3E%3C/filter%3E%3Crect width='240' height='240' filter='url(%23n)' opacity='0.025'/%3E%3C/svg%3E");
  background-color: #F4F1E8;
  background-image:
    var(--adm-grain),
    linear-gradient(rgba(210, 203, 184, .55) 1px, transparent 1px),
    linear-gradient(90deg, rgba(210, 203, 184, .55) 1px, transparent 1px);
  background-size: 240px 240px, 24px 24px, 24px 24px;
}
.stApp h1 { letter-spacing: -0.01em; }
.stApp h2, .stApp h3 { padding-bottom: 6px; border-bottom: 4px double #13211D; margin-bottom: 12px; }
/* Streamlit fades quotes to 60 percent. Keep them solid graphite for AA contrast. */
.stApp blockquote { opacity: 1; color: #4A5551; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *,
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
  font-family: "IBM Plex Mono", ui-monospace, monospace; text-transform: uppercase;
  letter-spacing: 0.06em; color: #1E3A8A; opacity: 1;
}
/* Charts and images get their width from their container. Put the frame on the container,
   so the chart fits inside the frame and is not cut at the right edge. */
[data-testid="stMetric"],
[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]),
[data-testid="stElementContainer"]:has([data-testid="stVegaLiteChart"]),
[data-testid="stElementContainer"]:has([data-testid="stArrowVegaLiteChart"]),
[data-testid="stElementContainer"]:has([data-testid="stImage"]) {
  background: #FFFEFA; border: 1px solid #D2CBB8; border-radius: 2px;
  box-shadow: 0 2px 0 #D2CBB8; padding: 12px;
}
/* Kit label size on metric labels. Long labels and values wrap and do not get cut. */
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { font-size: 12px; }
[data-testid="stMetricValue"] { font-size: 2rem; line-height: 1.2; }
[data-testid="stMetricLabel"] [data-testid="stMarkdownContainer"], [data-testid="stMetricLabel"] p,
[data-testid="stMetricValue"] [data-testid="stMarkdownContainer"], [data-testid="stMetricValue"] p {
  white-space: normal; overflow: visible; text-overflow: clip;
}
/* A metric alone in a column fills the column height, so a row of metric cards has one height. */
[data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:only-child > [data-testid="stMetric"]) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:only-child > [data-testid="stMetric"] {
  height: 100%;
}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:only-child:has(> [data-testid="stMetric"]) {
  flex: 1 1 auto;
}
/* Plates: text that sits straight on the page clears the grid lines behind it. Text in a panel does not need one. */
[data-testid="stMainBlockContainer"] :is([data-testid="stHeading"], [data-testid="stMarkdown"], [data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"]) {
  background: var(--adm-grain) 0 0 / 240px 240px #F4F1E8;
}
[data-testid="stMainBlockContainer"] :is([class*="st-key-adm_"], [data-testid="stExpander"], [data-testid="stAlertContainer"], [data-testid="stMetric"], [data-testid="stChatMessage"], button)
  :is([data-testid="stHeading"], [data-testid="stMarkdown"], [data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"]) {
  background: none;
}
/* Panels: a container with an "adm_" key is a solid surface panel, so text does not sit on the grid. */
[class*="st-key-adm_"] {
  background: #FFFEFA; border: 1px solid #D2CBB8; border-radius: 2px;
  box-shadow: 0 2px 0 #D2CBB8; padding: 16px;
}
[class*="st-key-adm_cite"] strong {
  font-family: "IBM Plex Mono", ui-monospace, monospace; font-size: 12px; font-weight: 500;
  text-transform: uppercase; letter-spacing: 0.06em; color: #1E3A8A;
}
[class*="st-key-adm_cite"] blockquote { border-left: 0; margin: 8px 0 0; padding: 0; }
/* Expanders are solid surface panels too. */
[data-testid="stExpander"] details { background: #FFFEFA; }
/* Crosshair ticks on the main card only. */
.st-key-adm_main { position: relative; overflow: visible; }
.st-key-adm_main::before, .st-key-adm_main::after {
  content: ""; position: absolute; width: 10px; height: 10px;
  border: 1.5px solid #1E3A8A; pointer-events: none;
}
.st-key-adm_main::before { left: -6px; top: -6px; border-right: 0; border-bottom: 0; }
.st-key-adm_main::after { right: -6px; bottom: -6px; border-left: 0; border-top: 0; }
/* Alerts are solid, so the grid does not show through. Info and success use surface. */
[data-testid="stAlertContainer"] { border: 1px solid #D2CBB8; border-radius: 2px; }
[data-testid="stAlertContainer"]:has(> [data-testid="stAlertContentInfo"]),
[data-testid="stAlertContainer"]:has(> [data-testid="stAlertContentSuccess"]) {
  background-color: #FFFEFA;
}
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button { min-height: 44px; }
.stButton > button:active, .stDownloadButton > button:active, .stFormSubmitButton > button:active {
  transform: translateY(1px); box-shadow: inset 0 2px 0 rgba(19, 33, 29, .18);
}
@media (prefers-reduced-motion: reduce) {
  .stButton > button:active, .stDownloadButton > button:active { transform: none; }
}
</style>
"""


def apply():
    """Add the Archive details. Call once per run, after st.set_page_config()."""
    st.html(_CSS)


def plotly_layout(fig, **extra):
    """Kit fonts, gridlines and chart colours on a Plotly figure. The background is surface, the
    same as the chart panel. (A transparent background makes Plotly draw white mode bar icons and
    white Sankey links.) Returns the figure."""
    fig.update_layout(
        font=dict(family="IBM Plex Sans, sans-serif", color=C["ink"]),
        title_font=dict(family="Jost, sans-serif", size=18, color=C["ink"]),
        colorway=C["chart"],
        paper_bgcolor=C["surface"],
        plot_bgcolor=C["surface"],
        legend=dict(font=dict(color=C["ink"])),
        **extra,
    )
    fig.update_xaxes(gridcolor=C["line"], linecolor=C["line"], zerolinecolor=C["line"],
                     tickfont=dict(color=C["graphite"]), title_font=dict(color=C["graphite"]))
    fig.update_yaxes(gridcolor=C["line"], linecolor=C["line"], zerolinecolor=C["line"],
                     tickfont=dict(color=C["graphite"]), title_font=dict(color=C["graphite"]))
    return fig
