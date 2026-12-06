"""Restrained forest-green, sage, and warm-white design system for JalDrishti."""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "forest": "#245B45",
    "forest_dark": "#194231",
    "sage": "#DDEBE1",
    "sage_soft": "#EEF4EF",
    "warm_bg": "#F7F8F5",
    "card_white": "#FFFFFF",
    "border": "#E3E7DF",
    "text_primary": "#1E2D26",
    "text_secondary": "#5E6B64",
    "text_muted": "#738078",
    "amber": "#B78335",
    "amber_bg": "#FBF5EA",
    "amber_border": "#E8D3AD",
    "red": "#B9534B",
    "red_bg": "#FDF3F2",
    "red_border": "#E9BDB9",
    "slate": "#93A098",
    "slate_bg": "#F0F2EE",
    "map_tier3": "#C8D3CB",
    "cgwb_blue": "#2D5A7B",
    "cgwb_bg": "#EFF5F9",
    "gsda_teal": "#245B45",
    "gsda_bg": "#EEF4EF",
}

TIER_STYLES = {
    "Tier 1": {
        "label": "High need",
        "short": "High need",
        "color": PALETTE["red"],
        "bg": PALETTE["red_bg"],
        "border": PALETTE["red_border"],
    },
    "Tier 2": {
        "label": "Medium need",
        "short": "Medium need",
        "color": PALETTE["amber"],
        "bg": PALETTE["amber_bg"],
        "border": PALETTE["amber_border"],
    },
    "Tier 3": {
        "label": "Lower need",
        "short": "Lower need",
        "color": PALETTE["map_tier3"],
        "bg": PALETTE["slate_bg"],
        "border": "#D5DDD7",
    },
}

CONFIDENCE_STYLES = {
    "High": {
        "label": "Strong data",
        "color": PALETTE["forest"],
        "bg": PALETTE["sage_soft"],
        "border": "#B8D5C2",
    },
    "Medium": {
        "label": "Moderate data",
        "color": PALETTE["amber"],
        "bg": PALETTE["amber_bg"],
        "border": PALETTE["amber_border"],
    },
    "Low": {
        "label": "Limited data",
        "color": PALETTE["text_secondary"],
        "bg": PALETTE["slate_bg"],
        "border": "#D5DDD7",
    },
}


def inject_design_system() -> None:
    """Inject clean, consistent layout rules and restrained typography."""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp {{
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: {PALETTE["text_primary"]};
    background-color: {PALETTE["warm_bg"]} !important;
}}

.block-container,
[data-testid="stMainBlockContainer"] {{
    padding-top: 1.05rem !important;
    padding-left: 1.75rem !important;
    padding-right: 1.75rem !important;
    padding-bottom: 1.5rem !important;
    max-width: 1240px !important;
    margin-left: auto !important;
    margin-right: auto !important;
}}

[data-testid="stHeader"] {{
    background: transparent !important;
}}

section[data-testid="stSidebar"] {{
    background: {PALETTE["card_white"]} !important;
    border-right: 1px solid {PALETTE["border"]} !important;
}}

@media (min-width: 992px) {{
    section[data-testid="stSidebar"] {{
        min-width: 224px !important;
        max-width: 228px !important;
        width: 226px !important;
    }}
}}

section[data-testid="stSidebar"] > div:first-child {{
    padding: 1.4rem 0.95rem 1.25rem 0.95rem;
}}

/* Uniform single-line navigation buttons */
section[data-testid="stSidebar"] .stButton > button {{
    justify-content: flex-start !important;
    text-align: left !important;
    border-radius: 7px !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    padding: 0.45rem 0.8rem !important;
    min-height: 38px !important;
    white-space: nowrap !important;
}}

.stButton > button {{
    border-radius: 7px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    min-height: 36px !important;
}}

.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {{
    background: {PALETTE["forest"]} !important;
    border: 1px solid {PALETTE["forest_dark"]} !important;
    color: #FFFFFF !important;
}}

.stButton > button[kind="primary"] p {{
    color: #FFFFFF !important;
    font-weight: 600 !important;
}}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"] {{
    background: {PALETTE["card_white"]} !important;
    border: 1px solid {PALETTE["border"]} !important;
    color: {PALETTE["text_primary"]} !important;
}}

.stButton > button[kind="secondary"]:hover {{
    background: {PALETTE["sage_soft"]} !important;
    border-color: {PALETTE["forest"]} !important;
}}

/* Header typography */
.jd-top-eyebrow {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 0.45rem;
}}

.jd-scope-pill {{
    background: {PALETTE["sage"]};
    color: {PALETTE["forest_dark"]};
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    white-space: nowrap;
}}

.jd-page-title {{
    font-size: 24px;
    font-weight: 700;
    color: {PALETTE["text_primary"]};
    letter-spacing: -0.02em;
    line-height: 1.22;
    margin: 0 0 4px 0;
}}

.jd-page-sub {{
    font-size: 13.5px;
    color: {PALETTE["text_secondary"]};
    line-height: 1.45;
    margin: 0 0 0.85rem 0;
    max-width: 780px;
}}

.jd-section-title,
.jd-sec-head {{
    font-size: 15.5px;
    font-weight: 700;
    color: {PALETTE["text_primary"]};
    border-bottom: 1px solid {PALETTE["border"]};
    padding-bottom: 5px;
    margin: 1.05rem 0 0.55rem 0;
}}

/* Equal-height KPI cards for genuinely related metrics */
.jd-kpi-card {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-top: 3px solid {PALETTE["forest"]};
    border-radius: 6px;
    padding: 0.6rem 0.85rem;
    height: 86px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-sizing: border-box;
    cursor: default;
}}

.jd-kpi-num {{
    font-size: 23px;
    font-weight: 700;
    line-height: 1.05;
    font-variant-numeric: tabular-nums;
}}

.jd-kpi-label {{
    font-size: 12px;
    font-weight: 600;
    color: {PALETTE["text_primary"]};
    line-height: 1.25;
}}

.jd-selected-pill {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 36px;
    border-radius: 7px;
    background: {PALETTE["sage_soft"]};
    border: 1px solid #C5DACB;
    color: {PALETTE["forest"]};
    font-size: 12px;
    font-weight: 600;
}}

/* Minimal callout & surfaces */
.jd-selected-box {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-radius: 8px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.5rem;
}}

.jd-gap-notice {{
    background: {PALETTE["amber_bg"]};
    border: 1px solid {PALETTE["amber_border"]};
    border-left: 3px solid {PALETTE["amber"]};
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    margin: 0.65rem 0 0.8rem 0;
    font-size: 12.5px;
    line-height: 1.4;
    color: {PALETTE["text_primary"]};
}}

.jd-badge {{
    display: inline-flex;
    align-items: center;
    padding: 2px 8px;
    border-radius: 5px;
    font-size: 11px;
    font-weight: 600;
    border: 1px solid;
    white-space: nowrap;
}}

.jd-legend-inline {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 18px;
    padding-top: 8px;
    font-size: 12px;
    color: {PALETTE["text_secondary"]};
}}

.jd-legend-item {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
}}

.jd-swatch {{
    width: 11px;
    height: 11px;
    border-radius: 3px;
    display: inline-block;
    border: 1px solid rgba(30, 45, 38, 0.16);
}}

.jd-list-row {{
    padding: 5px 0;
    border-bottom: 1px solid #EAECE7;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.jd-disclaimer-bar {{
    margin-top: 0.85rem;
    padding: 0.6rem 0.95rem;
    background: {PALETTE["slate_bg"]};
    border-radius: 7px;
    font-size: 12px;
    color: {PALETTE["text_secondary"]};
}}

.jd-footer {{
    margin-top: 1.05rem;
    padding-top: 0.65rem;
    border-top: 1px solid {PALETTE["border"]};
    font-size: 12px;
    color: {PALETTE["text_muted"]};
}}

/* Secondary page helpers preserved for Watersheds, Groundwater, Conservation, Methodology */
.jd-card {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-radius: 8px;
    padding: 1rem 1.05rem;
}}
.jd-profile-block {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-radius: 8px;
    padding: 0.9rem 1rem;
    margin-bottom: 0.75rem;
}}
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {PALETTE["card_white"]} !important;
    border: 1px solid {PALETTE["border"]} !important;
    border-radius: 8px !important;
}}
.jd-block-kicker {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: {PALETTE["text_muted"]};
    margin-bottom: 6px;
}}
.jd-agency-card {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-top: 3px solid;
    border-radius: 8px;
    padding: 0.9rem 1rem;
    height: 100%;
    font-size: 12.5px;
    line-height: 1.45;
}}
.jd-kv-row {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    padding: 6px 0;
    border-bottom: 1px solid #F0F2EE;
    font-size: 12px;
    line-height: 1.35;
}}
.jd-kv-row:last-child {{ border-bottom: none; }}
.jd-kv-label {{ color: {PALETTE["text_secondary"]}; flex: 0 0 auto; max-width: 46%; }}
.jd-kv-val {{ font-weight: 600; color: {PALETTE["text_primary"]}; text-align: right; flex: 1 1 auto; min-width: 0; overflow-wrap: break-word; }}
.jd-callout {{
    border-radius: 8px;
    border: 1px solid;
    border-left: 3px solid;
    padding: 0.75rem 0.95rem;
    font-size: 12.5px;
    line-height: 1.45;
    margin: 0.6rem 0;
}}
.jd-callout-title {{ font-weight: 700; margin-bottom: 2px; font-size: 12.5px; }}
.jd-legend-bar {{
    background: {PALETTE["card_white"]};
    border: 1px solid {PALETTE["border"]};
    border-radius: 8px;
    padding: 0.55rem 0.85rem;
    margin-top: 0.5rem;
    font-size: 12px;
}}
.jd-legend-items {{ display: flex; flex-wrap: wrap; gap: 6px 14px; margin-top: 4px; }}
.jd-section-sub,
.jd-sec-sub {{
    font-size: 12.5px;
    color: {PALETTE["text_secondary"]};
    line-height: 1.45;
    margin: -0.15rem 0 0.65rem 0;
}}

@media (max-width: 900px) {{
    .block-container {{
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
    .jd-page-title {{
        font-size: 23px;
    }}
    .jd-kpi-card {{
        height: auto;
        min-height: 92px;
    }}
}}
</style>
""",
        unsafe_allow_html=True,
    )


def style_plotly(fig, title: str = "", height: int = 300):
    """Apply restrained Plotly layout matching the warm forest theme."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=PALETTE["card_white"],
        plot_bgcolor=PALETTE["card_white"],
        font=dict(
            family='"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
            size=12,
            color=PALETTE["text_primary"],
        ),
        title=dict(
            text=title,
            font=dict(size=13.5, color=PALETTE["text_primary"], weight="bold"),
            x=0.0,
            xanchor="left",
        )
        if title
        else None,
        margin=dict(l=12, r=16, t=42 if title else 16, b=20),
        height=height,
        legend=dict(
            font=dict(color=PALETTE["text_secondary"], size=11),
            orientation="h",
            yanchor="bottom",
            y=-0.26,
            xanchor="center",
            x=0.5,
        ),
        xaxis=dict(color=PALETTE["text_secondary"], showgrid=True, gridcolor="#EFF2EC", zeroline=False),
        yaxis=dict(color=PALETTE["text_secondary"], showgrid=True, gridcolor="#EFF2EC", zeroline=False),
    )
    return fig
