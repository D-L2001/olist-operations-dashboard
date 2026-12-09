# ============================================================
# OLIST OPERATIONS DASHBOARD
# Team 2 - Pandas Pioneers
#
# UI redesigned from the Stitch mock-up
# (Indigo / Emerald design system, Space Grotesk + Instrument Sans).
# All data logic, the statistical test and the Groq AI helpers
# are unchanged - only the presentation layer was rebuilt.
# ============================================================

import base64
import html
import json
import random
import time
import unicodedata
import urllib.request
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats


# ============================================================
# 1. PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Olist Operations Dashboard",
    page_icon="📦",
    layout="wide",
)


# ============================================================
# 2. DESIGN TOKENS (taken from the Stitch tailwind config)
# ============================================================

C = {
    "primary": "#1F108E",
    "primary_container": "#3730A3",
    "primary95": "#F2EFFF",
    "green": "#00A572",
    "green_dark": "#006C49",
    "green_container": "#6CF8BB",
    "orange": "#D87747",
    "orange_container": "#FFDBCC",
    "red": "#BA1A1A",
    "red_container": "#FFDAD6",
    "ink": "#191C1F",
    "muted": "#464553",
    "outline": "#C8C4D5",
    "grid": "#E1E2E6",
    "surface": "#F8F9FD",
    "surface_low": "#F2F3F7",
}

FONT_HEAD = "Space Grotesk, sans-serif"
FONT_BODY = "Instrument Sans, sans-serif"
FONT_MONO = "Space Mono, monospace"

DELAY_COLORS = {
    "On time": C["green"],
    "1-7 days late": C["orange"],
    "8-30 days late": C["red"],
    "30+ days late": "#7A1450",
}

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
ROBOT_PATH = ASSETS_DIR / "robot.png"


# ============================================================
# 3. CUSTOM UI / CSS
# ============================================================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=block');

    /* ---------- BASE ---------- */

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #F8F9FD !important;
        font-family: 'Instrument Sans', sans-serif;
        color: #191C1F;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1440px !important;
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }

    footer { visibility: hidden; }

    .ms {
        font-family: 'Material Symbols Outlined';
        font-weight: normal;
        font-style: normal;
        font-size: 20px;
        line-height: 1;
        display: inline-block;
        width: 1em;
        height: 1em;
        overflow: hidden;
        white-space: nowrap;
        direction: ltr;
        vertical-align: middle;
        font-feature-settings: 'liga';
    }
    .ms.fill { font-variation-settings: 'FILL' 1; }

    .stApp h1, .stApp h2, .stApp h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #191C1F !important;
        -webkit-text-fill-color: #191C1F !important;
        letter-spacing: -0.2px;
    }


    /* ---------- SIDEBAR ---------- */

    [data-testid="stSidebar"] {
        background: #F2F3F7 !important;
        border-right: 1px solid rgba(200, 196, 213, 0.6) !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem !important;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #464553 !important;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 1.1rem;
    }
    .brand-mark {
        width: 40px; height: 40px;
        border-radius: 12px;
        background: #1F108E;
        color: #fff;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 1px 3px rgba(31, 16, 142, 0.25);
    }
    .brand-name {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600; font-size: 18px; line-height: 1.15;
        color: #191C1F;
    }
    .brand-sub { font-size: 11px; color: #464553; }

    .side-label {
        font-size: 12px; font-weight: 600;
        color: #464553;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        margin: 0.6rem 0 0.35rem 0.3rem;
    }

    /* radio -> pill navigation with icons */
    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 6px;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 0.62rem 0.9rem !important;
        border-radius: 12px !important;
        transition: background-color .12s ease-out;
        width: 100%;
        align-items: center;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
    [data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child {
        display: none !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #EDEEF2 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label p {
        font-weight: 600 !important;
        font-size: 14px !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #1F108E !important;
        box-shadow: 0 1px 3px rgba(31, 16, 142, 0.3);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
        color: #FFFFFF !important;
    }

    /* robot card in sidebar */
    .robot-card {
        background: #F2EFFF;
        border: 1px solid rgba(31, 16, 142, 0.25);
        border-radius: 16px;
        padding: 12px;
        display: flex; align-items: center; gap: 10px;
        margin: 0.9rem 0 0.4rem 0;
    }
    .robot-card img {
        width: 48px; height: 48px;
        border-radius: 12px;
        object-fit: cover;
        border: 1px solid rgba(31, 16, 142, 0.2);
    }
    .robot-card .t {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600; font-size: 16px; color: #1F108E; line-height: 1.2;
    }
    .robot-card .s { font-size: 12px; color: #464553; }
    .online-dot {
        display: inline-block; width: 8px; height: 8px; border-radius: 50%;
        background: #00A572; margin-right: 5px;
    }

    /* sidebar filter inputs */
    [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #C8C4D5 !important;
        border-radius: 12px !important;
    }
    [data-testid="stSidebar"] [data-testid="stDateInput"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        background-color: #FFFFFF !important;
        color: #191C1F !important;
    }
    [data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #F2EFFF !important;
        color: #1F108E !important;
        border-radius: 8px !important;
    }


    /* ---------- HERO BANNER ---------- */

    .hero {
        background: linear-gradient(115deg, #3730A3 0%, #1F108E 100%);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 1.1rem;
        display: flex; flex-wrap: wrap;
        align-items: center; justify-content: space-between; gap: 16px;
        box-shadow: 0 8px 22px rgba(31, 16, 142, 0.18);
        position: relative; overflow: hidden;
    }
    .hero::after {
        content: '';
        position: absolute; right: -60px; top: -80px;
        width: 260px; height: 260px; border-radius: 50%;
        background: radial-gradient(circle, rgba(0,165,114,0.35) 0%, rgba(0,165,114,0) 70%);
        pointer-events: none;
    }
    .hero-left { position: relative; z-index: 1; max-width: 760px; }
    .hero-pill {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(255, 255, 255, 0.15);
        color: #FFFFFF;
        font-size: 11px; font-weight: 600;
        padding: 4px 12px; border-radius: 999px;
        margin-bottom: 10px;
    }
    .hero-pill .dot {
        width: 8px; height: 8px; border-radius: 50%; background: #00A572;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        color: #FFFFFF;
        font-size: 2.2rem; font-weight: 700; line-height: 1.15;
        letter-spacing: -0.5px;
        margin-bottom: 6px;
    }
    .hero-sub { color: rgba(255,255,255,0.9); font-size: 15px; line-height: 1.5; }
    .hero-right {
        position: relative; z-index: 1;
        display: flex; align-items: center; gap: 12px;
    }
    .hero-badge {
        font-family: 'Space Mono', monospace;
        font-size: 13px;
        padding: 8px 14px;
        border-radius: 12px;
        background: #006C49; color: #FFFFFF;
        white-space: nowrap;
    }
    .hero-badge.neutral { background: rgba(255,255,255,0.15); }
    .hero-badge.warn { background: #D87747; }
    .hero-avatar {
        width: 84px; height: 84px; border-radius: 16px; object-fit: cover;
        border: 2px solid rgba(255,255,255,0.35);
        background: #fff;
    }


    /* ---------- KPI CARDS ---------- */

    .kpi-grid {
        display: grid; gap: 16px;
        margin-bottom: 1.2rem;
    }
    .kpi-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .kpi-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    @media (max-width: 1200px) { .kpi-grid.cols-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 760px)  { .kpi-grid.cols-4, .kpi-grid.cols-3 { grid-template-columns: 1fr; } }

    .kpi {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
        display: flex; flex-direction: column; justify-content: space-between;
        gap: 14px; min-height: 142px;
    }
    .kpi-top { display: flex; align-items: center; justify-content: space-between; }
    .kpi-label { font-size: 12px; font-weight: 500; color: #464553; letter-spacing: .2px; }
    .kpi-icon {
        width: 36px; height: 36px; border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
    }
    .tone-primary { background: #F2EFFF; color: #1F108E; }
    .tone-good    { background: #6CF8BB; color: #002114; }
    .tone-warn    { background: #FFDBCC; color: #351000; }
    .tone-bad     { background: #FFDAD6; color: #410002; }

    .kpi-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 28px; font-weight: 700; line-height: 1.15;
        color: #191C1F; white-space: nowrap;
        font-variant-numeric: tabular-nums;
    }
    .kpi-value.primary { color: #1F108E; }
    .kpi-value.bad { color: #BA1A1A; }
    .kpi-value.good { color: #006C49; }

    .chip {
        display: inline-block; margin-top: 8px;
        font-size: 11px; font-weight: 500;
        padding: 3px 10px; border-radius: 999px;
        white-space: nowrap;
        font-variant-numeric: tabular-nums;
    }
    .chip-good    { background: #6CF8BB; color: #002114; }
    .chip-bad     { background: #FFDAD6; color: #410002; }
    .chip-primary { background: #F2EFFF; color: #1F108E; }
    .chip-neutral { background: transparent; color: #464553; padding-left: 0; font-family: 'Space Mono', monospace; font-size: 12px; }


    /* ---------- INSIGHT STRIP ---------- */

    .insight-grid {
        display: grid; gap: 16px;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        margin-bottom: 1.2rem;
    }
    @media (max-width: 900px) { .insight-grid { grid-template-columns: 1fr; } }
    .insight {
        border-radius: 16px; padding: 16px 18px;
        display: flex; gap: 14px; align-items: flex-start;
        border: 1px solid transparent;
    }
    .insight.bad     { background: rgba(255, 218, 214, 0.55); border-color: rgba(186, 26, 26, 0.18); }
    .insight.primary { background: #F2EFFF; border-color: rgba(31, 16, 142, 0.18); }
    .insight.warn    { background: rgba(255, 219, 204, 0.6); border-color: rgba(216, 119, 71, 0.3); }
    .insight .ic { flex-shrink: 0; margin-top: 2px; }
    .insight.bad .ic { color: #BA1A1A; }
    .insight.primary .ic { color: #1F108E; }
    .insight.warn .ic { color: #511C00; }
    .insight .k { font-size: 12px; font-weight: 600; color: #464553; text-transform: uppercase; letter-spacing: .4px; }
    .insight .v { font-family: 'Space Grotesk', sans-serif; font-size: 20px; font-weight: 700; color: #191C1F; margin: 2px 0; }
    .insight .n { font-size: 13px; color: #464553; line-height: 1.4; }


    /* ---------- CHART CARDS ---------- */

    [data-testid="stPlotlyChart"] {
        overflow: hidden !important;
        margin-bottom: 1rem;
        background-color: #FFFFFF !important;
        border: 1px solid rgba(200, 196, 213, 0.6) !important;
        border-radius: 16px !important;
        padding: 14px 16px !important;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
    }

    .empty-card {
        background: #FFFFFF;
        border: 1px dashed #C8C4D5;
        border-radius: 16px;
        padding: 56px 20px;
        text-align: center; color: #464553; font-size: 14px;
        min-height: 200px;
    }


    /* ---------- GENERIC CARD / SECTION ---------- */

    .card {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 22px 24px;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
        margin-bottom: 1rem;
    }
    .card h2 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 18px; font-weight: 600; color: #191C1F; margin: 0 0 2px 0;
    }
    .card .sub { font-size: 12px; color: #464553; margin-bottom: 12px; }
    .card ul { margin: 6px 0 0 0; padding-left: 20px; color: #464553; font-size: 14px; line-height: 1.7; }

    .section-head { margin: 1.4rem 0 0.5rem 0; }
    .section-head .t {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 20px; font-weight: 600; color: #191C1F;
        display: flex; align-items: center; gap: 8px;
    }
    .section-head .t .ms { color: #1F108E; }
    .section-head .s { font-size: 13px; color: #464553; }

    /* tables */
    .tbl-wrap { overflow-x: auto; }
    table.tbl { width: 100%; border-collapse: collapse; text-align: left; }
    table.tbl th {
        font-size: 12px; font-weight: 500; color: #464553;
        padding: 10px 14px 10px 0; border-bottom: 1px solid rgba(200, 196, 213, 0.7);
    }
    table.tbl td {
        font-size: 14px; color: #191C1F;
        padding: 12px 14px 12px 0; border-bottom: 1px solid rgba(200, 196, 213, 0.35);
    }
    table.tbl tr:last-child td { border-bottom: none; }
    table.tbl .r { text-align: right; }
    table.tbl .mono { font-family: 'Space Mono', monospace; font-size: 13px; font-variant-numeric: tabular-nums; }
    table.tbl .muted { color: #464553; }
    table.tbl .accent { color: #1F108E; }
    table.tbl .good { color: #006C49; }
    table.tbl .bad { color: #BA1A1A; }

    .code-chip {
        font-family: 'Space Mono', monospace; font-size: 13px; color: #1F108E;
        background: #F2EFFF; padding: 1px 6px; border-radius: 6px;
    }

    /* callouts */
    .callout {
        display: flex; gap: 12px; align-items: flex-start;
        border-radius: 16px; padding: 14px 16px;
        margin-bottom: 12px; font-size: 14px; color: #191C1F; line-height: 1.5;
    }
    .callout.success { background: rgba(108, 248, 187, 0.45); border: 1px solid rgba(0, 108, 73, 0.3); }
    .callout.warn    { background: rgba(255, 219, 204, 0.5);  border: 1px solid rgba(216, 119, 71, 0.3); }
    .callout.info    { background: #F2EFFF; border: 1px solid rgba(31, 16, 142, 0.2); }
    .callout.success .ms { color: #006C49; }
    .callout.warn .ms { color: #511C00; }
    .callout.info .ms { color: #1F108E; }


    /* ---------- BUTTONS ---------- */

    .stButton, .stDownloadButton { width: 100%; }

    .stButton button,
    .stDownloadButton button {
        background-color: #1F108E !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        min-height: 44px;
        width: 100%;
        transition: background-color .12s ease-out;
    }
    .stButton button p,
    .stDownloadButton button p { color: #FFFFFF !important; }

    .stButton button:hover,
    .stDownloadButton button:hover {
        background-color: #3730A3 !important;
        color: #FFFFFF !important;
    }

    /* outlined sidebar action (chat with robot) */
    [data-testid="stSidebar"] .stButton button {
        background-color: #FFFFFF !important;
        border: 1px solid rgba(31, 16, 142, 0.3) !important;
    }
    [data-testid="stSidebar"] .stButton button p { color: #1F108E !important; }
    [data-testid="stSidebar"] .stButton button:hover { background-color: #F2EFFF !important; }

    /* suggestion chips on the chat page */
    .element-container:has(.chips-marker) + div button,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button {
        background-color: #FFFFFF !important;
        border: 1px solid #C8C4D5 !important;
        border-radius: 999px !important;
        min-height: 38px;
    }
    .element-container:has(.chips-marker) + div button p,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button p {
        color: #1F108E !important; font-size: 13px !important;
    }
    .element-container:has(.chips-marker) + div button:hover,
    [data-testid="stElementContainer"]:has(.chips-marker) + div button:hover {
        background-color: #F2EFFF !important;
    }


    /* ---------- MISC WIDGETS ---------- */

    [data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(200, 196, 213, 0.6);
    }

    [data-testid="stChatMessage"] {
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px;
        padding: 14px 16px;
    }

    [data-testid="stChatInput"] { border-radius: 14px; }

    div[data-testid="stSlider"] [role="slider"] { background-color: #1F108E !important; }

    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <style>

    /* chart cards sit flush with their takeaway line */
    [data-testid="stPlotlyChart"] { margin-bottom: 0 !important; }

    .takeaway {
        display: flex; gap: 10px; align-items: flex-start;
        background: #F2EFFF;
        border: 1px solid rgba(31, 16, 142, 0.15);
        border-radius: 12px;
        padding: 10px 14px;
        margin: 0.35rem 0 1.1rem 0;
        font-size: 13.5px; line-height: 1.5; color: #191C1F;
    }
    .takeaway .ms { color: #1F108E; font-size: 18px; margin-top: 1px; flex-shrink: 0; }
    .takeaway b { color: #1F108E; }

    button[data-baseweb="tab"] {
        font-weight: 600 !important; font-size: 14px !important;
        padding: 10px 16px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] { color: #1F108E !important; }
    [data-baseweb="tab-highlight"] { background-color: #1F108E !important; height: 3px !important; }

    .rec {
        display: flex; gap: 16px; align-items: flex-start;
        background: #FFFFFF;
        border: 1px solid rgba(200, 196, 213, 0.6);
        border-radius: 16px; padding: 22px 24px; margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(25, 28, 31, 0.06);
    }
    .rec-n {
        width: 40px; height: 40px; border-radius: 12px; flex-shrink: 0;
        background: #1F108E; color: #FFFFFF;
        display: flex; align-items: center; justify-content: center;
        font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 18px;
    }
    .rec-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 18px; font-weight: 600; color: #191C1F; margin-bottom: 6px;
    }
    .rec-body p { font-size: 14px; line-height: 1.6; color: #464553; margin: 0; }
    .rec-stats { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
    .rec-stat { background: #F2EFFF; border-radius: 12px; padding: 10px 14px; }
    .rec-stat b {
        display: block; font-family: 'Space Grotesk', sans-serif;
        font-size: 19px; color: #1F108E;
    }
    .rec-stat span { font-size: 12px; color: #464553; }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 4. UI HELPERS
# ============================================================

def render(markup, target=None):
    """Send an HTML snippet to Streamlit.

    Lines are flattened first, because Streamlit's markdown parser
    treats indented lines and blank lines inside HTML as code blocks.
    """

    flat = " ".join(
        line.strip()
        for line in markup.strip().splitlines()
        if line.strip()
    )

    (target or st).markdown(
        flat,
        unsafe_allow_html=True,
    )


@st.cache_data
def robot_b64():
    """Robot avatar from app/assets/robot.png (empty string if missing)."""

    if ROBOT_PATH.exists():
        return base64.b64encode(ROBOT_PATH.read_bytes()).decode()

    return ""


def hero(pill, title, sub, badge=None, badge_tone="", show_robot=False, dot=True, icon=None):

    pill_icon = (
        f'<span class="ms" style="font-size:14px">{icon}</span>'
        if icon
        else ('<span class="dot"></span>' if dot else "")
    )

    badge_html = (
        f'<span class="hero-badge {badge_tone}">{html.escape(badge)}</span>'
        if badge
        else ""
    )

    robot = robot_b64()

    robot_html = (
        f'<img class="hero-avatar" alt="Olist AI robot" '
        f'src="data:image/png;base64,{robot}">'
        if show_robot and robot
        else ""
    )

    right = (
        f'<div class="hero-right">{badge_html}{robot_html}</div>'
        if (badge_html or robot_html)
        else ""
    )

    render(
        f"""
        <div class="hero">
            <div class="hero-left">
                <div class="hero-pill">{pill_icon}{html.escape(pill)}</div>
                <div class="hero-title">{html.escape(title)}</div>
                <div class="hero-sub">{html.escape(sub)}</div>
            </div>
            {right}
        </div>
        """
    )


def kpi_card(label, value, icon, tone="primary", chip=None, chip_tone="neutral", value_tone=""):

    chip_html = (
        f'<span class="chip chip-{chip_tone}">{html.escape(chip)}</span>'
        if chip
        else ""
    )

    return (
        '<div class="kpi">'
        '<div class="kpi-top">'
        f'<span class="kpi-label">{html.escape(label)}</span>'
        f'<div class="kpi-icon tone-{tone}"><span class="ms">{icon}</span></div>'
        "</div>"
        "<div>"
        f'<div class="kpi-value {value_tone}">{html.escape(str(value))}</div>'
        f"{chip_html}"
        "</div>"
        "</div>"
    )


def kpi_grid(cards, cols=4):

    render(
        f'<div class="kpi-grid cols-{cols}">{"".join(cards)}</div>'
    )


def insight_grid(items):
    """items: list of (tone, icon, kicker, value, note)."""

    cards = "".join(
        f'<div class="insight {tone}">'
        f'<span class="ms ic">{icon}</span>'
        "<div>"
        f'<div class="k">{html.escape(kicker)}</div>'
        f'<div class="v">{html.escape(value)}</div>'
        f'<div class="n">{html.escape(note)}</div>'
        "</div></div>"
        for tone, icon, kicker, value, note in items
    )

    render(f'<div class="insight-grid">{cards}</div>')


def callout(kind, icon, text):

    render(
        f'<div class="callout {kind}">'
        f'<span class="ms fill">{icon}</span>'
        f"<div>{text}</div></div>"
    )


def section_head(icon, title, sub=None):

    sub_html = f'<div class="s">{html.escape(sub)}</div>' if sub else ""

    render(
        '<div class="section-head">'
        f'<div class="t"><span class="ms fill">{icon}</span>{html.escape(title)}</div>'
        f"{sub_html}</div>"
    )


def html_table(headers, rows, aligns=None, classes=None):
    """Small styled table.

    headers : list of column titles
    rows    : list of lists (cell text, already plain text)
    aligns  : list of "l"/"r" per column
    classes : list of CSS classes per column (e.g. "mono muted")
    """

    aligns = aligns or ["l"] * len(headers)
    classes = classes or [""] * len(headers)

    head = "".join(
        f'<th class="{"r" if a == "r" else ""}">{html.escape(h)}</th>'
        for h, a in zip(headers, aligns)
    )

    body = ""

    for row in rows:

        cells = ""

        for value, a, cls in zip(row, aligns, classes):

            # a cell can be ("text", "extra-class") to override its tone
            if isinstance(value, tuple):
                value, extra = value
            else:
                extra = ""

            css = " ".join(
                part
                for part in [("r" if a == "r" else ""), cls, extra]
                if part
            )

            cells += f'<td class="{css}">{html.escape(str(value))}</td>'

        body += f"<tr>{cells}</tr>"

    return (
        '<div class="tbl-wrap"><table class="tbl">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody>"
        "</table></div>"
    )


def card_html(title, sub, inner):

    sub_html = f'<div class="sub">{html.escape(sub)}</div>' if sub else ""

    render(
        f'<div class="card"><h2>{html.escape(title)}</h2>{sub_html}{inner}</div>'
    )


def empty_note(text="Not enough data for this chart with the current filters."):

    render(f'<div class="empty-card">{html.escape(text)}</div>')


# ---------- Plotly helpers ----------

def style_fig(fig, title, sub=None, height=380, legend=False):

    title_html = f"<b>{title}</b>"

    if sub:
        title_html += (
            f"<br><span style='font-size:12px;color:{C['muted']};"
            f"font-weight:400'>{sub}</span>"
        )

    fig.update_layout(
        title=dict(
            text=title_html,
            x=0.02,
            xanchor="left",
            y=0.96,
            yanchor="top",
            font=dict(family=FONT_HEAD, size=18, color=C["ink"]),
        ),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family=FONT_BODY, color=C["muted"], size=12),
        margin=dict(l=36, r=36, t=88 if sub else 66, b=58),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title=None,
        ),
        hoverlabel=dict(font_family=FONT_BODY),
    )

    fig.update_xaxes(
        automargin=True,
        title_standoff=12,
        showgrid=False,
        zeroline=False,
        linecolor=C["outline"],
        tickfont=dict(family=FONT_MONO, size=11),
        title_font=dict(size=11),
    )

    fig.update_yaxes(
        automargin=True,
        gridcolor=C["grid"],
        zeroline=False,
        tickfont=dict(family=FONT_MONO, size=11),
        title_font=dict(size=11),
    )

    return fig


def show_chart(fig):
    """One place to render charts (change here if Streamlit renames the width option)."""

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={"displayModeBar": False},
    )


def show_table(df, **kwargs):

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        **kwargs,
    )


def compact_number(value):

    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"

    if value >= 1_000:
        return f"{value / 1_000:.0f}K"

    return f"{value:,.0f}"


def takeaway(text):
    """One-sentence takeaway under a chart (skipped when there is no text)."""

    if not text:
        return

    render(
        '<div class="takeaway"><span class="ms fill">lightbulb</span>'
        f"<div><b>Takeaway:</b> {html.escape(text)}</div></div>"
    )


def compare_bar(labels, values, colors, title, sub, fmt, y_range=None,
                height=360, x_title=None, y_title=None):
    """Two-bar comparison (seller vs platform, on-time vs late)."""

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker_color=colors,
            text=[format(v, fmt) if pd.notna(v) else "N/A" for v in values],
            textposition="outside",
            textfont=dict(family=FONT_MONO, size=13, color=C["ink"]),
            width=0.38,
            hovertemplate="%{x}: %{y:.2f}<extra></extra>",
        )
    )

    style_fig(fig, title, sub, height=height)

    if x_title:
        fig.update_xaxes(title_text=x_title)

    if y_title:
        fig.update_yaxes(title_text=y_title)

    if y_range:
        fig.update_yaxes(range=y_range)

    return fig


# ============================================================
# 5. DATA PATH
# Repo structure:
#
# root/
# ├── app/
# │   └── app.py
# └── data/
#     └── app_data.csv.gz
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# 6. LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    csv_file = DATA_DIR / "app_data.csv"
    gz_file = DATA_DIR / "app_data.csv.gz"

    if gz_file.exists():
        df = pd.read_csv(gz_file)

    elif csv_file.exists():
        df = pd.read_csv(csv_file)

    else:
        st.error(
            "Data file not found. "
            "Please put app_data.csv or app_data.csv.gz "
            "inside the data folder."
        )
        st.stop()

    required_columns = [
        "order_id",
        "order_purchase_timestamp",
        "customer_state",
        "category",
        "seller_id",
        "price",
        "is_late",
        "days_late",
        "review_score",
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        st.error(
            "Missing columns: "
            + ", ".join(missing)
        )

        st.write(
            "Columns found:",
            list(df.columns)
        )

        st.stop()

    # Dates
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce",
    )

    # Numeric columns
    for column in [
        "price",
        "days_late",
        "review_score",
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Boolean column
    if df["is_late"].dtype == "object":

        df["is_late"] = (
            df["is_late"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(
                {
                    "true": True,
                    "false": False,
                    "1": True,
                    "0": False,
                }
            )
        )

    df["is_late"] = (
        df["is_late"]
        .fillna(False)
        .astype(bool)
    )

    df["category"] = (
        df["category"]
        .fillna("unknown")
        .astype(str)
    )

    # Month
    df["month"] = (
        df["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return df


# ============================================================
# 7. COLLAPSE ITEM ROWS TO ONE ROW PER ORDER
# ============================================================

def make_order_table(items):

    if items.empty:
        return pd.DataFrame()

    return (
        items
        .groupby(
            "order_id",
            as_index=False,
        )
        .agg(
            order_purchase_timestamp=(
                "order_purchase_timestamp",
                "first",
            ),
            month=(
                "month",
                "first",
            ),
            customer_state=(
                "customer_state",
                "first",
            ),
            is_late=(
                "is_late",
                "first",
            ),
            days_late=(
                "days_late",
                "first",
            ),
            review_score=(
                "review_score",
                "first",
            ),
            revenue=(
                "price",
                "sum",
            ),
        )
    )


# ============================================================
# 7B. DELAY BAND
# ============================================================

def delay_band(days_late):

    if pd.isna(days_late):
        return "Unknown"

    if days_late <= 0:
        return "On time"

    elif days_late <= 7:
        return "1-7 days late"

    elif days_late <= 30:
        return "8-30 days late"

    else:
        return "30+ days late"


DELAY_ORDER = [
    "On time",
    "1-7 days late",
    "8-30 days late",
    "30+ days late",
]


# ============================================================
# 8. AI (GROQ)
# One helper sends a prompt to Groq. The key lives in Streamlit Secrets.
# ============================================================

def ask_ai(prompt):

    try:
        api_key = st.secrets["GROQ_API_KEY"]

    except Exception:
        return (
            "AI is not configured yet. "
            "Please add GROQ_API_KEY in Streamlit Secrets."
        )

    try:
        from openai import OpenAI

    except ImportError:
        return (
            "The openai package is not installed. "
            "Add openai to requirements.txt."
        )

    model_name = st.secrets.get(
        "GROQ_MODEL",
        "openai/gpt-oss-120b",
    )

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )

    for attempt in range(2):

        try:

            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

            text = response.choices[0].message.content

            if text:
                return text

            return (
                "The AI returned an empty answer. "
                "Please try again."
            )

        except Exception as e:

            error_text = str(e)

            if (
                "429" in error_text
                or "rate" in error_text.lower()
            ):
                return (
                    "The AI usage limit was reached. "
                    "Please wait a minute and try again."
                )

            is_temporary = (
                "503" in error_text
                or "overloaded" in error_text.lower()
            )

            if is_temporary and attempt == 0:
                time.sleep(2 + random.uniform(0.2, 0.8))
                continue

            return (
                "The AI is not available right now.\n\n"
                f"Technical detail: {error_text[:200]}"
            )


def ai_summary(facts):

    prompt = f"""
You are a business analyst supporting the COO of Olist,
a Brazilian e-commerce marketplace.

Use ONLY the figures below.
Do not invent any values.

Write exactly four concise bullet points in simple English:

1. Main finding
2. Main operational risk
3. Recommended action
4. Interpretation caution

Important:
Late delivery is associated with lower reviews,
but this does not prove causation.

CURRENT DASHBOARD DATA

{facts}
"""

    return ask_ai(prompt)


# ============================================================
# 8A. LOAD MAIN DATA
# ============================================================

DATA = load_data()
ALL_ORDERS = make_order_table(DATA)


# ============================================================
# 8B. ASK THE DATA (AI CHAT)
# The AI never sees raw orders. It reads small summary tables
# built from the data and must answer only from them.
# ============================================================

@st.cache_data
def chat_facts():

    data = load_data()
    orders = make_order_table(data)

    orders["delay_group"] = orders["days_late"].apply(delay_band)
    orders["ym"] = orders["month"].dt.strftime("%Y-%m")

    def rate_table(df, by):

        table = df.groupby(by).agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            late_rate_pct=("is_late", "mean"),
            avg_review=("review_score", "mean"),
            revenue_brl=("revenue", "sum"),
        )

        table["late_rate_pct"] = (
            table["late_rate_pct"] * 100
        ).round(1)

        return table.round(2)

    by_state = rate_table(
        orders,
        "customer_state",
    ).sort_values(
        "late_rate_pct",
        ascending=False,
    )

    by_month = rate_table(
        orders[orders["month"] >= pd.Timestamp("2017-01-01")],
        "ym",
    )

    by_delay = (
        orders
        .groupby("delay_group")
        .agg(
            reviewed_orders=("review_score", "count"),
            avg_review=("review_score", "mean"),
        )
        .round(2)
        .reindex(DELAY_ORDER)
    )

    order_category = (
        data
        .groupby(["order_id", "category"], as_index=False)
        .agg(
            price=("price", "sum"),
            is_late=("is_late", "first"),
            review_score=("review_score", "first"),
        )
    )

    by_category = order_category.groupby("category").agg(
        orders=("order_id", "count"),
        revenue_brl=("price", "sum"),
        late_rate_pct=("is_late", "mean"),
        avg_review=("review_score", "mean"),
    )

    by_category["late_rate_pct"] = (
        by_category["late_rate_pct"] * 100
    ).round(1)

    by_category = (
        by_category[by_category["orders"] >= 100]
        .sort_values("revenue_brl", ascending=False)
        .round(2)
    )

    seller_orders = (
        data
        .groupby(["seller_id", "order_id"], as_index=False)
        .agg(is_late=("is_late", "first"))
    )

    by_seller = seller_orders.groupby("seller_id").agg(
        orders=("order_id", "count"),
        late_rate_pct=("is_late", "mean"),
    )

    by_seller = by_seller[by_seller["orders"] >= 30]

    by_seller["late_rate_pct"] = (
        by_seller["late_rate_pct"] * 100
    ).round(1)

    worst_sellers = (
        by_seller
        .sort_values("late_rate_pct", ascending=False)
        .head(15)
    )

    worst_sellers.index = [
        seller_id[:6]
        for seller_id in worst_sellers.index
    ]

    worst_sellers.index.name = "seller_id_start"

    return (
        f"OVERALL: {len(orders):,} delivered orders, "
        f"{int(orders['is_late'].sum()):,} late "
        f"({orders['is_late'].mean() * 100:.2f}%), "
        f"revenue {data['price'].sum():,.0f} BRL (item prices only), "
        f"average review {orders['review_score'].mean():.2f}.\n\n"
        "BY CUSTOMER STATE:\n"
        + by_state.to_csv()
        + "\nBY PURCHASE MONTH (from Jan 2017):\n"
        + by_month.to_csv()
        + "\nREVIEW BY DELAY GROUP (orders with a review):\n"
        + by_delay.to_csv()
        + "\nCATEGORIES WITH AT LEAST 100 ORDERS:\n"
        + by_category.to_csv()
        + f"\nSELLERS: {len(by_seller)} sellers have 30+ orders. "
        "The 15 highest late rates (first 6 characters of the seller ID):\n"
        + worst_sellers.to_csv()
    )


def chat_page():

    hero(
        "AI assistant",
        "Ask the data",
        "An AI assistant answers from summary tables built from our "
        "Olist data. Check important numbers against the dashboard.",
        badge="Groq · summary tables only",
        badge_tone="neutral",
        show_robot=True,
    )

    if "chat" not in st.session_state:
        st.session_state.chat = []

    suggestions = [
        "Which state has the highest late rate?",
        "How do late deliveries affect review scores?",
        "Which categories earn the most revenue?",
    ]

    render('<div class="chips-marker"></div>')

    chip_columns = st.columns(len(suggestions), gap="small")

    picked = None

    for column, text in zip(chip_columns, suggestions):

        if column.button(text, key=f"chip_{text}"):
            picked = text

    robot_avatar = (
        str(ROBOT_PATH)
        if ROBOT_PATH.exists()
        else "🤖"
    )

    for message in st.session_state.chat:

        avatar = robot_avatar if message["role"] == "assistant" else None

        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["text"])

    question = st.chat_input(
        "Ask about Olist deliveries, e.g. "
        "Which state has the highest late rate?"
    ) or picked

    if question:

        st.session_state.chat.append(
            {"role": "user", "text": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        history = "\n".join(
            f"{m['role']}: {m['text']}"
            for m in st.session_state.chat[-7:-1]
        )

        prompt = (
            "You are a data assistant for the COO of Olist, "
            "a Brazilian online marketplace. "
            "Answer ONLY from the data tables below. "
            "Use only numbers that appear in the tables. "
            "If the answer is not in the tables, say you cannot "
            "answer it from this data. "
            "Say late deliveries are 'associated with' lower reviews, "
            "never that they 'cause' them. "
            "Money is in BRL. Keep the answer under 120 words.\n\n"
            "DATA TABLES\n"
            + chat_facts()
            + "\nCONVERSATION SO FAR\n"
            + history
            + "\n\nQUESTION: "
            + question
        )

        with st.chat_message("assistant", avatar=robot_avatar):

            with st.spinner("Thinking..."):
                answer = ask_ai(prompt)

            st.markdown(answer)

        st.session_state.chat.append(
            {"role": "assistant", "text": answer}
        )

    if st.session_state.chat and st.button("Clear chat"):

        st.session_state.chat = []
        st.rerun()


# ============================================================
# 8C. NOTEBOOK ANALYTICS (Q1-Q5) AND BRAZIL MAP HELPERS
# ============================================================

PEAK_MONTHS = ["2017-11", "2017-12", "2018-02", "2018-03"]


def month_label(value):

    return pd.Timestamp(value).strftime("%b %Y")


def heatmap_tables(orders):
    """Late rate and order count by state and month (10 biggest states)."""

    hm = orders[
        orders["order_purchase_timestamp"] >= pd.Timestamp("2017-01-01")
    ].copy()

    if hm.empty:
        return None, None

    hm["ym"] = (
        hm["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    hm["late"] = hm["is_late"].astype(int)

    biggest = hm["customer_state"].value_counts().head(10).index

    subset = hm[hm["customer_state"].isin(biggest)]

    rate = subset.pivot_table(
        index="customer_state",
        columns="ym",
        values="late",
        aggfunc="mean",
    )

    count = subset.pivot_table(
        index="customer_state",
        columns="ym",
        values="late",
        aggfunc="count",
    )

    return rate, count


def worst_heat_cell(rate, count, min_orders=30):
    """Highest late-rate cell that has at least min_orders orders."""

    long_rate = rate.reset_index().melt(
        id_vars="customer_state",
        var_name="month",
        value_name="rate",
    )

    long_count = count.reset_index().melt(
        id_vars="customer_state",
        var_name="month",
        value_name="n",
    )

    cells = long_rate.merge(
        long_count,
        on=["customer_state", "month"],
    ).dropna(subset=["rate"])

    cells = cells[cells["n"] >= min_orders]

    if cells.empty:
        return None

    return cells.sort_values("rate", ascending=False).iloc[0]


def seller_table(seller_orders):
    """One row per seller: orders, late orders, late rate."""

    return (
        seller_orders
        .groupby("seller_id")
        .agg(
            orders=("order_id", "nunique"),
            late_orders=("is_late", "sum"),
            late_rate=("is_late", "mean"),
        )
    )


def worst_seller_stats(sellers, min_orders=30):
    """Q5: worst 10% of sellers and how much of the lateness they cause."""

    active = (
        sellers[sellers["orders"] >= min_orders]
        .sort_values("late_rate", ascending=False)
    )

    if active.empty:
        return None

    n_worst = max(1, round(len(active) * 0.10))

    worst = active.head(n_worst)

    total_late = sellers["late_orders"].sum()

    small = active[active["orders"] < 100]["late_rate"]
    large = active[active["orders"] >= 100]["late_rate"]

    return {
        "active": active,
        "active_n": len(active),
        "n_worst": n_worst,
        "worst_orders": worst["orders"].sum(),
        "worst_late_orders": worst["late_orders"].sum(),
        "worst_late_rate": worst["late_orders"].sum() / worst["orders"].sum(),
        "total_late": total_late,
        "share_of_late": worst["late_orders"].sum() / total_late,
        "small_rate": small.mean() if len(small) else float("nan"),
        "large_rate": large.mean() if len(large) else float("nan"),
        "small_n": len(small),
        "median_orders": active["orders"].median(),
    }


def recommendation_numbers(orders, seller_orders):
    """Impact estimates for the three recommendations (notebook section 11)."""

    avg_late = orders["is_late"].mean()

    total_late = int(orders["is_late"].sum())

    late = orders[orders["is_late"]]

    avg_rev_late = late["revenue"].sum() / len(late)

    reviewed = orders.dropna(subset=["review_score"])

    star = (
        (reviewed["review_score"] == 1)
        .groupby(reviewed["is_late"])
        .mean()
    )

    star_late = float(star.get(True, 0))
    star_ontime = float(star.get(False, 0))
    star_gap = star_late - star_ontime

    # --- 1. states -------------------------------------------------
    states = (
        orders
        .groupby("customer_state")
        .agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
        )
    )

    states["late_rate"] = states["late_orders"] / states["orders"]
    states["excess_late"] = states["late_orders"] - states["orders"] * avg_late

    top5 = states.sort_values("excess_late", ascending=False).head(5)

    top_state = top5.index[0]

    rec1 = {
        "top_state": top_state,
        "top5": list(top5.index),
        "state_fewer": float(top5.iloc[0]["excess_late"]),
        "state_rate": float(states.loc[top_state, "late_rate"]),
        "top5_fewer": float(top5["excess_late"].sum()),
    }

    # --- 2. sellers ------------------------------------------------
    sstats = worst_seller_stats(seller_table(seller_orders), 30)

    sellers_fewer = (
        sstats["worst_late_orders"] - sstats["worst_orders"] * avg_late
    )

    rec2 = {
        "n_worst": sstats["n_worst"],
        "worst_late_rate": sstats["worst_late_rate"],
        "fewer": float(sellers_fewer),
    }

    # --- 3. peak months -------------------------------------------
    hm = orders[
        orders["order_purchase_timestamp"] >= pd.Timestamp("2017-01-01")
    ].copy()

    hm["ym"] = hm["order_purchase_timestamp"].dt.strftime("%Y-%m")
    hm["late"] = hm["is_late"].astype(int)

    peak = hm[hm["ym"].isin(PEAK_MONTHS)]
    rest = hm[~hm["ym"].isin(PEAK_MONTHS)]

    peak_fewer = peak["late"].sum() - len(peak) * rest["late"].mean()

    rec3 = {
        "peak_orders": len(peak),
        "peak_share_orders": len(peak) / len(orders),
        "peak_late_rate": float(peak["late"].mean()),
        "rest_late_rate": float(rest["late"].mean()),
        "peak_share_late": float(peak["late"].sum() / total_late),
        "fewer": float(peak_fewer),
    }

    return {
        "avg_late": avg_late,
        "total_late": total_late,
        "avg_rev_late": avg_rev_late,
        "late_revenue": float(late["revenue"].sum()),
        "late_revenue_share": float(late["revenue"].sum() / orders["revenue"].sum()),
        "star_late": star_late,
        "star_ontime": star_ontime,
        "star_gap": star_gap,
        "rec1": rec1,
        "rec2": rec2,
        "rec3": rec3,
    }


def star_share_fig(late_scores, ontime_scores, height=420):
    """Share of each star rating for late vs on-time orders."""

    stars = [1, 2, 3, 4, 5]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=stars,
            y=[(ontime_scores == s).mean() * 100 for s in stars],
            name="On time",
            marker_color=C["green"],
            hovertemplate="%{x} stars: %{y:.1f}%<extra>On time</extra>",
        )
    )

    fig.add_trace(
        go.Bar(
            x=stars,
            y=[(late_scores == s).mean() * 100 for s in stars],
            name="Late",
            marker_color=C["red"],
            hovertemplate="%{x} stars: %{y:.1f}%<extra>Late</extra>",
        )
    )

    style_fig(
        fig,
        "Review scores: late vs on time",
        "Q3 · Share of reviewed orders (%)",
        height=height,
        legend=True,
    )

    fig.update_layout(barmode="group")

    fig.update_xaxes(
        tickvals=stars,
        ticktext=["1 ★", "2 ★", "3 ★", "4 ★", "5 ★"],
        title_text="Review score (stars)",
    )

    fig.update_yaxes(ticksuffix="%", title_text="Share of orders (%)")

    return fig


# ---------- Brazil map ----------

UF_NAMES = {
    "acre": "AC", "alagoas": "AL", "amapa": "AP", "amazonas": "AM",
    "bahia": "BA", "ceara": "CE", "distrito federal": "DF",
    "espirito santo": "ES", "goias": "GO", "maranhao": "MA",
    "mato grosso": "MT", "mato grosso do sul": "MS",
    "minas gerais": "MG", "para": "PA", "paraiba": "PB", "parana": "PR",
    "pernambuco": "PE", "piaui": "PI", "rio de janeiro": "RJ",
    "rio grande do norte": "RN", "rio grande do sul": "RS",
    "rondonia": "RO", "roraima": "RR", "santa catarina": "SC",
    "sao paulo": "SP", "sergipe": "SE", "tocantins": "TO",
}

UF_SET = set(UF_NAMES.values())

IBGE_CODES = {
    11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO",
    21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE", 27: "AL",
    28: "SE", 29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP",
    41: "PR", 42: "SC", 43: "RS", 50: "MS", 51: "MT", 52: "GO", 53: "DF",
}

STATE_CENTROIDS = {
    "AC": (-9.0, -70.8), "AL": (-9.6, -36.8), "AP": (1.4, -51.8),
    "AM": (-3.4, -65.0), "BA": (-12.5, -41.7), "CE": (-5.2, -39.3),
    "DF": (-15.8, -47.8), "ES": (-19.6, -40.6), "GO": (-15.9, -49.8),
    "MA": (-5.0, -45.3), "MT": (-12.9, -55.9), "MS": (-20.5, -54.6),
    "MG": (-18.5, -44.5), "PA": (-3.9, -52.5), "PB": (-7.1, -36.7),
    "PR": (-24.6, -51.5), "PE": (-8.4, -37.9), "PI": (-7.7, -42.7),
    "RJ": (-22.2, -42.7), "RN": (-5.8, -36.5), "RS": (-29.7, -53.3),
    "RO": (-10.9, -62.8), "RR": (2.1, -61.4), "SC": (-27.2, -50.5),
    "SP": (-22.2, -48.8), "SE": (-10.6, -37.4), "TO": (-10.2, -48.3),
}

# Tried in order. Or put your own file at app/assets/brazil_states.geojson
GEOJSON_URLS = [
    "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson",
    "https://raw.githubusercontent.com/giuliano-macedo/geodata-br-states/main/geojson/br_states.json",
    "https://raw.githubusercontent.com/luizpedone/municipal-brazilian-geodata/master/data/Brasil.json",
]


def _normalise(text):

    return (
        unicodedata.normalize("NFKD", str(text))
        .encode("ascii", "ignore")
        .decode()
        .lower()
        .strip()
    )


def _tag_states(geo):
    """Find which property holds the state and copy it to properties._uf."""

    features = geo.get("features") or []

    if not features:
        return None

    keys = set()

    for feature in features:
        keys |= set((feature.get("properties") or {}).keys())

    for key in sorted(keys):

        found = []

        for feature in features:

            value = (feature.get("properties") or {}).get(key)

            uf = None

            if isinstance(value, str):

                if len(value) == 2 and value.upper() in UF_SET:
                    uf = value.upper()
                else:
                    uf = UF_NAMES.get(_normalise(value))

            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                uf = IBGE_CODES.get(int(value))

            found.append(uf)

        if len({uf for uf in found if uf}) >= 20:

            for feature, uf in zip(features, found):
                feature.setdefault("properties", {})["_uf"] = uf

            return geo

    return None


@st.cache_data(show_spinner=False, ttl=86400)
def load_brazil_geo():
    """Brazil state borders (local file first, then the web). None if unavailable."""

    local_file = ASSETS_DIR / "brazil_states.geojson"

    if local_file.exists():

        try:
            geo = _tag_states(json.loads(local_file.read_text(encoding="utf-8")))

            if geo:
                return geo

        except Exception:
            pass

    for url in GEOJSON_URLS:

        try:

            with urllib.request.urlopen(url, timeout=8) as response:
                geo = _tag_states(json.load(response))

            if geo:
                return geo

        except Exception:
            continue

    return None


def brazil_map(df, value_col, label, scale, title, sub, height=520):
    """State map. Real borders if the GeoJSON loads, bubble map otherwise."""

    geo = load_brazil_geo()

    hover = {
        "orders": ":,",
        "late_orders": ":,",
        "late_rate": ":.1f",
        "avg_review": ":.2f",
    }

    hover = {key: fmt for key, fmt in hover.items() if key in df.columns}

    if geo is not None:

        fig = px.choropleth(
            df,
            geojson=geo,
            locations="customer_state",
            featureidkey="properties._uf",
            color=value_col,
            color_continuous_scale=scale,
            hover_name="customer_state",
            hover_data=hover,
            labels={value_col: label},
        )

        fig.update_geos(
            visible=False,
            projection_type="mercator",
            lonaxis_range=[-74, -33],
            lataxis_range=[-34, 6],
            bgcolor="#FFFFFF",
        )

    else:

        points = df.copy()

        points["lat"] = points["customer_state"].map(
            lambda s: STATE_CENTROIDS.get(s, (None, None))[0]
        )

        points["lon"] = points["customer_state"].map(
            lambda s: STATE_CENTROIDS.get(s, (None, None))[1]
        )

        points = points.dropna(subset=["lat", "lon"])

        fig = px.scatter_geo(
            points,
            lat="lat",
            lon="lon",
            size="orders",
            size_max=36,
            color=value_col,
            color_continuous_scale=scale,
            hover_name="customer_state",
            hover_data=hover,
            labels={value_col: label},
        )

        fig.update_geos(
            scope="south america",
            lonaxis_range=[-75, -32],
            lataxis_range=[-35, 6],
            showcountries=True,
            countrycolor=C["outline"],
            showland=True,
            landcolor=C["surface_low"],
            bgcolor="#FFFFFF",
        )

    style_fig(fig, title, sub, height=height)

    fig.update_layout(
        coloraxis_colorbar=dict(
            title=dict(text=label, side="right"),
            thickness=14,
            len=0.75,
        ),
        margin=dict(l=10, r=30, t=88, b=10),
    )

    return fig


@st.cache_data
def get_seller_orders():
    """One row per seller / order (cached, the groupby is heavy)."""

    return (
        load_data()
        .groupby(
            ["seller_id", "order_id"],
            as_index=False,
        )
        .agg(
            is_late=("is_late", "first"),
            review_score=("review_score", "first"),
            revenue=("price", "sum"),
            days_late=("days_late", "first"),
            purchase_date=("order_purchase_timestamp", "first"),
        )
    )


def seller_lookup_tab(seller_orders, seller_counts, hero_slot):
    """Single seller vs the platform average."""

    control_left, control_right = st.columns([5, 7], gap="large")

    with control_left:

        min_orders = st.slider(
            "Hide small sellers (minimum orders)",
            min_value=1,
            max_value=100,
            value=30,
            key="lookup_min_orders",
            help=(
                "Only filters the seller list below. Sellers with very few "
                "orders have unreliable late rates, so you can hide them."
            ),
        )

    eligible_sellers = (
        seller_counts[seller_counts >= min_orders]
        .index
        .tolist()
    )

    if not eligible_sellers:

        st.warning("No seller meets this minimum order threshold.")
        return

    with control_right:

        selected_seller = st.selectbox(
            "Select seller",
            eligible_sellers,
            format_func=lambda seller_id: (
                f"{seller_id[:10]}... "
                f"({seller_counts[seller_id]:,} orders)"
            ),
        )

    with hero_slot.container():

        hero(
            "Seller performance",
            "Seller Lookup",
            "Compare one seller's delivery and review performance "
            "with the overall platform.",
            badge=f"Seller ID: {selected_seller[:8]}",
            badge_tone="neutral",
            icon="storefront",
            dot=False,
        )

    seller = seller_orders[seller_orders["seller_id"] == selected_seller]

    seller_total = len(seller)

    seller_revenue = seller["revenue"].sum()

    seller_late_rate = seller["is_late"].mean() * 100

    seller_review = seller["review_score"].mean()

    platform_late_rate = ALL_ORDERS["is_late"].mean() * 100

    platform_review = ALL_ORDERS["review_score"].mean()

    late_delta = seller_late_rate - platform_late_rate

    late_better = late_delta <= 0

    if pd.notna(seller_review):

        review_delta = seller_review - platform_review

        review_chip = f"{review_delta:+.2f} vs platform"

        review_tone = "good" if review_delta >= 0 else "bad"

    else:

        review_chip = None
        review_tone = "neutral"

    kpi_grid(
        [
            kpi_card(
                "Orders",
                f"{seller_total:,}",
                "shopping_bag",
                chip=f"{seller_total / len(ALL_ORDERS) * 100:.2f}% of platform orders",
                chip_tone="primary",
            ),
            kpi_card(
                "Revenue",
                f"{seller_revenue:,.0f} BRL",
                "payments",
                chip=f"{seller_revenue / seller_total:,.1f} BRL / order",
            ),
            kpi_card(
                "Late rate",
                f"{seller_late_rate:.1f}%",
                "local_shipping",
                tone="good" if late_better else "bad",
                chip=f"{late_delta:+.1f} pts vs platform",
                chip_tone="good" if late_better else "bad",
            ),
            kpi_card(
                "Avg review",
                f"{seller_review:.2f}" if pd.notna(seller_review) else "N/A",
                "star",
                tone="warn",
                chip=review_chip,
                chip_tone=review_tone,
            ),
        ]
    )

    left, right = st.columns(2, gap="medium")

    with left:

        fig_late = compare_bar(
            ["Seller", "Platform"],
            [seller_late_rate, platform_late_rate],
            [C["green"] if late_better else C["orange"], C["primary"]],
            "Late rate comparison",
            "Seller vs platform average (%)",
            ".1f",
            height=400,
            x_title="Group",
            y_title="Late rate (%)",
        )

        fig_late.update_traces(
            texttemplate="%{y:.1f}%",
            hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
        )

        fig_late.update_yaxes(
            rangemode="tozero",
            range=[0, max(seller_late_rate, platform_late_rate) * 1.25 + 1],
        )

        show_chart(fig_late)

        takeaway(
            f"This seller is late on {seller_late_rate:.1f}% of orders, "
            f"{abs(late_delta):.1f} points "
            f"{'below' if late_better else 'above'} the platform "
            f"average of {platform_late_rate:.1f}%."
        )

    with right:

        seller_better_review = (
            pd.notna(seller_review) and seller_review >= platform_review
        )

        fig_seller_review = compare_bar(
            ["Seller", "Platform"],
            [seller_review, platform_review],
            [
                C["green"] if seller_better_review else C["orange"],
                C["primary"],
            ],
            "Review score comparison",
            "Average customer rating (1-5 stars)",
            ".2f",
            y_range=[0, 5.4],
            height=400,
            x_title="Group",
            y_title="Average review (1-5)",
        )

        show_chart(fig_seller_review)

        if pd.notna(seller_review):

            takeaway(
                f"Customers rate this seller {seller_review:.2f} stars on "
                f"average against {platform_review:.2f} for the platform."
            )

    late_seller_orders = (
        seller[seller["is_late"]]
        .sort_values("days_late", ascending=False)
    )

    section_head(
        "schedule",
        "Late orders for this seller",
        "Sorted by longest delivery delay",
    )

    if late_seller_orders.empty:

        callout(
            "success",
            "check_circle",
            "This seller has no late orders.",
        )

    else:

        show_table(
            late_seller_orders[
                [
                    "order_id",
                    "purchase_date",
                    "days_late",
                    "review_score",
                    "revenue",
                ]
            ],
            column_config={
                "order_id": st.column_config.TextColumn("Order ID"),
                "purchase_date": st.column_config.DatetimeColumn(
                    "Purchase date",
                    format="YYYY-MM-DD HH:mm",
                ),
                "days_late": st.column_config.NumberColumn(
                    "Days late",
                    format="%.1f",
                ),
                "review_score": st.column_config.NumberColumn(
                    "Review",
                    format="%.0f",
                ),
                "revenue": st.column_config.NumberColumn(
                    "Revenue (BRL)",
                    format="%.2f",
                ),
            },
        )


def worst_sellers_tab(seller_orders):
    """Q5: which sellers are late most often?"""

    sellers = seller_table(seller_orders)

    platform_rate = ALL_ORDERS["is_late"].mean() * 100

    # Q5 is defined as "at least 30 orders" in the brief and the notebook
    min_orders = 30

    result = worst_seller_stats(sellers, min_orders)

    if result is None:

        st.warning("No seller meets this minimum order threshold.")
        return

    kpi_grid(
        [
            kpi_card(
                "Sellers analysed",
                f"{result['active_n']:,}",
                "groups",
                chip=f"median {result['median_orders']:.0f} orders each",
                chip_tone="primary",
            ),
            kpi_card(
                "Worst 10% late rate",
                f"{result['worst_late_rate'] * 100:.1f}%",
                "warning",
                tone="bad",
                chip=f"{result['n_worst']} sellers · platform {platform_rate:.1f}%",
                chip_tone="bad",
                value_tone="bad",
            ),
            kpi_card(
                "Share of all late orders",
                f"{result['share_of_late'] * 100:.1f}%",
                "pie_chart",
                tone="warn",
                chip=(
                    f"{int(result['worst_late_orders']):,} of "
                    f"{int(result['total_late']):,}"
                ),
            ),
            kpi_card(
                "Small vs large sellers",
                (
                    f"{result['small_rate'] * 100:.1f}% / "
                    f"{result['large_rate'] * 100:.1f}%"
                    if pd.notna(result["large_rate"])
                    and pd.notna(result["small_rate"])
                    else "N/A"
                ),
                "balance",
                chip="avg late rate: under 100 / 100+ orders",
            ),
        ]
    )

    active = result["active"]

    top10 = active.head(10).reset_index()

    top10["seller"] = top10["seller_id"].str[:6]

    left, right = st.columns(2, gap="medium")

    with left:

        fig_top = go.Figure(
            go.Bar(
                x=top10["seller"],
                y=top10["late_rate"] * 100,
                marker_color=C["red"],
                text=[f"{v * 100:.0f}%" for v in top10["late_rate"]],
                textposition="outside",
                textfont=dict(family=FONT_MONO, size=12, color=C["ink"]),
                customdata=top10[["orders", "late_orders"]],
                hovertemplate=(
                    "Seller %{x}<br>%{y:.1f}% late"
                    "<br>%{customdata[0]} orders, "
                    "%{customdata[1]} late<extra></extra>"
                ),
            )
        )

        fig_top.add_hline(
            y=platform_rate,
            line_dash="dash",
            line_color=C["muted"],
            annotation_text=f"Platform average ({platform_rate:.1f}%)",
            annotation_position="top right",
            annotation_font=dict(size=11, family=FONT_MONO, color=C["muted"]),
        )

        style_fig(
            fig_top,
            "10 sellers with the highest late rate",
            f"Q5 · Sellers with at least {min_orders} orders",
            height=440,
        )

        fig_top.update_xaxes(title_text="Seller (first 6 characters of ID)")

        fig_top.update_yaxes(
            title_text="Late rate (%)",
            ticksuffix="%",
            range=[0, top10["late_rate"].max() * 100 * 1.2],
        )

        show_chart(fig_top)

        takeaway(
            f"The worst sellers are late in "
            f"{top10['late_rate'].min() * 100:.0f}% to "
            f"{top10['late_rate'].max() * 100:.0f}% of orders, about "
            f"{top10['late_rate'].mean() * 100 / platform_rate:.1f} times "
            f"the platform average of {platform_rate:.1f}%."
        )

    with right:

        scatter_df = active.reset_index()

        fig_scatter = go.Figure(
            go.Scatter(
                x=scatter_df["orders"],
                y=scatter_df["late_rate"] * 100,
                mode="markers",
                marker=dict(color=C["primary"], size=7, opacity=0.65),
                customdata=scatter_df[["seller_id", "late_orders"]],
                hovertemplate=(
                    "Seller %{customdata[0]}<br>%{x} orders<br>"
                    "%{y:.1f}% late (%{customdata[1]} late)<extra></extra>"
                ),
            )
        )

        fig_scatter.add_hline(
            y=platform_rate,
            line_dash="dash",
            line_color=C["muted"],
            annotation_text=f"Platform average ({platform_rate:.1f}%)",
            annotation_position="top right",
            annotation_font=dict(size=11, family=FONT_MONO, color=C["muted"]),
        )

        style_fig(
            fig_scatter,
            "Seller size vs late rate",
            f"Q5 · Each dot is a seller with {min_orders}+ orders",
            height=440,
        )

        fig_scatter.update_xaxes(title_text="Number of orders")

        fig_scatter.update_yaxes(
            title_text="Late rate (%)",
            ticksuffix="%",
            rangemode="tozero",
        )

        show_chart(fig_scatter)

        if pd.notna(result["small_rate"]) and pd.notna(result["large_rate"]):

            takeaway(
                f"{result['small_n']} of {result['active_n']} sellers have "
                f"under 100 orders. Small and large sellers have almost the "
                f"same average late rate ({result['small_rate'] * 100:.1f}% "
                f"against {result['large_rate'] * 100:.1f}%), so size does "
                f"not explain lateness."
            )

    takeaway(
        f"Q5 answer: the worst 10% of sellers ({result['n_worst']} sellers) "
        f"are late {result['worst_late_rate'] * 100:.1f}% of the time and "
        f"cause {result['share_of_late'] * 100:.1f}% of all late orders. "
        f"Lateness is spread widely across sellers."
    )


# ============================================================
# 9. SIDEBAR NAVIGATION
# ============================================================

PAGES = [
    "Dashboard",
    "Statistical Test",
    "Seller Lookup",
    "Recommendations",
    "Data Cleaning",
    "Ask the data",
]

PAGE_ICONS = {
    "Dashboard": "📊",
    "Statistical Test": "🧪",
    "Seller Lookup": "🏪",
    "Recommendations": "💡",
    "Data Cleaning": "🧹",
    "Ask the data": "🤖",
}

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


def open_chat_page():
    st.session_state.page = "Ask the data"


render(
    """
    <div class="brand">
        <div class="brand-mark"><span class="ms fill" style="font-size:22px">inventory_2</span></div>
        <div>
            <div class="brand-name">Olist Operations</div>
            <div class="brand-sub">Brazil E-Commerce</div>
        </div>
    </div>
    <div class="side-label">Workspace</div>
    """,
    target=st.sidebar,
)

page = st.sidebar.radio(
    "Page",
    PAGES,
    key="page",
    label_visibility="collapsed",
    format_func=lambda name: f"{PAGE_ICONS[name]}  {name}",
)

_robot = robot_b64()

_robot_img = (
    f'<img src="data:image/png;base64,{_robot}" alt="Olist AI robot">'
    if _robot
    else '<span style="font-size:34px">🤖</span>'
)

render(
    f"""
    <div class="robot-card">
        {_robot_img}
        <div>
            <div class="t">Ask the data</div>
            <div class="s"><span class="online-dot"></span>AI Robot Assistant</div>
        </div>
    </div>
    """,
    target=st.sidebar,
)

st.sidebar.button(
    "Chat with Data Robot",
    on_click=open_chat_page,
)


# ============================================================
# 10. DASHBOARD
# ============================================================

if page == "Dashboard":

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    hero(
        "Olist Operations Analytics",
        "Olist Operations Dashboard",
        "Late Deliveries, Low Stars · Delivery performance, "
        "revenue and customer experience",
        show_robot=True,
    )

    # --------------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------------

    render(
        '<div class="side-label" style="margin-top:1.2rem">Filters</div>',
        target=st.sidebar,
    )

    min_date = (
        DATA["order_purchase_timestamp"]
        .min()
        .date()
    )

    max_date = (
        DATA["order_purchase_timestamp"]
        .max()
        .date()
    )

    selected_dates = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    state_options = sorted(
        DATA["customer_state"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_states = st.sidebar.multiselect(
        "State",
        state_options,
        placeholder="All states",
    )

    category_options = sorted(
        DATA["category"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_categories = st.sidebar.multiselect(
        "Product category",
        category_options,
        placeholder="All categories",
    )

    # --------------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------------

    filtered = DATA.copy()

    if (
        isinstance(selected_dates, (list, tuple))
        and len(selected_dates) == 2
    ):

        start_date = pd.Timestamp(selected_dates[0])

        end_date = (
            pd.Timestamp(selected_dates[1])
            + pd.Timedelta(days=1)
        )

        filtered = filtered[
            (filtered["order_purchase_timestamp"] >= start_date)
            & (filtered["order_purchase_timestamp"] < end_date)
        ]

    if selected_states:

        filtered = filtered[
            filtered["customer_state"].isin(selected_states)
        ]

    if selected_categories:

        filtered = filtered[
            filtered["category"].isin(selected_categories)
        ]

    if filtered.empty:

        st.warning("No orders match the current filters.")
        st.stop()

    orders = make_order_table(filtered)

    reviewed = orders.dropna(subset=["review_score"])

    # --------------------------------------------------------
    # KPIs
    # --------------------------------------------------------

    total_orders = len(orders)

    total_revenue = filtered["price"].sum()

    late_rate = orders["is_late"].mean() * 100

    on_time_rate = 100 - late_rate

    avg_review = reviewed["review_score"].mean()

    platform_late_rate = ALL_ORDERS["is_late"].mean() * 100

    late_vs_platform = late_rate - platform_late_rate

    ontime_review = reviewed[~reviewed["is_late"]]["review_score"].mean()
    late_review = reviewed[reviewed["is_late"]]["review_score"].mean()

    if abs(late_vs_platform) < 0.05:
        late_chip = f"{late_rate:.1f}% late"
        late_chip_tone = "neutral"

    else:
        late_chip = (
            f"{late_rate:.1f}% late · "
            f"{late_vs_platform:+.1f} pts vs all orders"
        )
        late_chip_tone = "good" if late_vs_platform < 0 else "bad"

    kpi_grid(
        [
            kpi_card(
                "Orders",
                f"{total_orders:,}",
                "shopping_bag",
                chip=f"{total_orders / len(ALL_ORDERS) * 100:.1f}% of all orders",
                chip_tone="primary",
            ),
            kpi_card(
                "Revenue",
                f"{total_revenue / 1_000_000:.1f}M BRL",
                "payments",
                chip=f"{total_revenue / total_orders:,.1f} BRL / order",
            ),
            kpi_card(
                "On-time rate",
                f"{on_time_rate:.1f}%",
                "local_shipping",
                tone="good",
                chip=late_chip,
                chip_tone=late_chip_tone,
            ),
            kpi_card(
                "Avg review",
                f"{avg_review:.2f}" if pd.notna(avg_review) else "N/A",
                "star",
                tone="warn",
                chip=(
                    f"{ontime_review:.2f} on-time avg"
                    if pd.notna(ontime_review)
                    else None
                ),
            ),
        ]
    )

    # --------------------------------------------------------
    # MONTHLY TREND
    # --------------------------------------------------------

    monthly = (
        orders
        .groupby("month", as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue=("revenue", "sum"),
            late_rate=("is_late", "mean"),
        )
        .sort_values("month")
    )

    # 2016 is almost empty
    monthly = monthly[
        monthly["month"] >= pd.Timestamp("2017-01-01")
    ].copy()

    monthly["3-month average"] = (
        monthly["orders"].rolling(3).mean()
    )

    monthly["3-month avg revenue"] = (
        monthly["revenue"].rolling(3).mean()
    )

    monthly["late_rate"] = monthly["late_rate"] * 100

    # --------------------------------------------------------
    # STATE SUMMARY
    # --------------------------------------------------------

    state_summary = (
        orders
        .groupby("customer_state", as_index=False)
        .agg(
            orders=("order_id", "count"),
            late_orders=("is_late", "sum"),
            late_rate=("is_late", "mean"),
        )
    )

    state_summary["late_rate"] *= 100

    state_chart = (
        state_summary[state_summary["orders"] >= 100]
        .sort_values("late_rate", ascending=False)
        .head(10)
    )

    # --------------------------------------------------------
    # REVIEW BY DELAY
    # --------------------------------------------------------

    review_delay = reviewed.copy()

    review_delay["delay_group"] = (
        review_delay["days_late"].apply(delay_band)
    )

    review_summary = (
        review_delay
        .groupby("delay_group", as_index=False)
        .agg(
            average_review=("review_score", "mean"),
            orders=("order_id", "count"),
        )
    )

    review_summary["delay_group"] = pd.Categorical(
        review_summary["delay_group"],
        categories=DELAY_ORDER,
        ordered=True,
    )

    review_summary = review_summary.sort_values("delay_group")

    # --------------------------------------------------------
    # CATEGORY SUMMARY
    # --------------------------------------------------------

    category_summary = (
        filtered
        .groupby("category", as_index=False)["price"]
        .sum()
        .sort_values("price", ascending=False)
        .head(10)
    )

    # average review of each category (one review per order and category)
    category_reviews = (
        filtered[["order_id", "category", "review_score"]]
        .drop_duplicates(["order_id", "category"])
        .dropna(subset=["review_score"])
        .groupby("category", as_index=False)
        .agg(avg_review=("review_score", "mean"))
    )

    category_summary = category_summary.merge(
        category_reviews,
        on="category",
        how="left",
    )

    # --------------------------------------------------------
    # INSIGHT STRIP (all numbers come from the filtered data)
    # --------------------------------------------------------

    insights = []

    if not state_chart.empty:

        worst = state_chart.iloc[0]

        insights.append(
            (
                "bad",
                "warning",
                "Highest late rate",
                f"{worst['customer_state']} · {worst['late_rate']:.1f}%",
                f"{int(worst['late_orders']):,} late of "
                f"{int(worst['orders']):,} orders "
                f"(states with 100+ orders).",
            )
        )

    if not monthly.empty:

        peak = monthly.loc[monthly["orders"].idxmax()]

        insights.append(
            (
                "primary",
                "trending_up",
                "Peak month",
                f"{peak['month'].strftime('%b %Y')} · {int(peak['orders']):,}",
                f"Highest order volume; revenue that month "
                f"{peak['revenue'] / 1_000:,.0f}K BRL.",
            )
        )

    if pd.notna(ontime_review) and pd.notna(late_review):

        insights.append(
            (
                "warn",
                "star_half",
                "Review gap when late",
                f"{ontime_review - late_review:.2f} stars lower",
                f"On-time {ontime_review:.2f} vs late {late_review:.2f}. "
                "An association, not proof of cause.",
            )
        )

    if insights:
        insight_grid(insights)

    # ========================================================
    # TAKEAWAY SENTENCES (all numbers come from the filtered data)
    # ========================================================

    def trend_sentence(noun, col, col3, fmt):

        if monthly.empty:
            return None

        first = monthly.iloc[0]
        last = monthly.iloc[-1]
        peak = monthly.loc[monthly[col].idxmax()]

        text = (
            f"{noun} went from {fmt(first[col])} in "
            f"{month_label(first['month'])} to {fmt(last[col])} in "
            f"{month_label(last['month'])}, peaking at {fmt(peak[col])} "
            f"in {month_label(peak['month'])}"
        )

        if pd.notna(last[col3]):
            text += f"; the latest 3-month average is {fmt(last[col3])}"

        return text + "."

    tk_orders = trend_sentence(
        "Monthly orders", "orders", "3-month average",
        lambda v: f"{v:,.0f}",
    )

    tk_revenue = trend_sentence(
        "Monthly revenue", "revenue", "3-month avg revenue",
        lambda v: f"{compact_number(v)} BRL",
    )

    category_plot = category_summary.sort_values(
        "price",
        ascending=False,
    ).reset_index(drop=True)

    tk_cat = None
    tk_cat_review = None

    if not category_plot.empty:

        top_cat = category_plot.iloc[0]

        top_share = category_plot["price"].sum() / filtered["price"].sum() * 100

        tk_cat = (
            f"{top_cat['category']} earns the most "
            f"({compact_number(top_cat['price'])} BRL); the top 10 "
            f"categories make up {top_share:.0f}% of revenue."
        )

        rated = category_plot.dropna(subset=["avg_review"])

        if not rated.empty:

            low_cat = rated.loc[rated["avg_review"].idxmin()]
            high_cat = rated.loc[rated["avg_review"].idxmax()]

            tk_cat_review = (
                f"Among the top 10, {low_cat['category']} has the lowest "
                f"review ({low_cat['avg_review']:.2f}) and "
                f"{high_cat['category']} the highest "
                f"({high_cat['avg_review']:.2f})."
            )

    tk_state = None

    if not state_chart.empty and late_rate > 0:

        worst_state = state_chart.iloc[0]

        tk_state = (
            f"{worst_state['customer_state']} has the highest late rate "
            f"({worst_state['late_rate']:.1f}%), about "
            f"{worst_state['late_rate'] / late_rate:.1f} times the "
            f"{late_rate:.1f}% average for these orders."
        )

    over_week = (orders["days_late"] > 7).mean() * 100

    tk_punct = (
        f"{late_rate:.1f}% of orders arrive late, and {over_week:.1f}% "
        f"are more than a week late."
    )

    tk_delay = None

    band_avg = dict(
        zip(
            review_summary["delay_group"].astype(str),
            review_summary["average_review"],
        )
    )

    band_n = dict(
        zip(
            review_summary["delay_group"].astype(str),
            review_summary["orders"],
        )
    )

    if "On time" in band_avg:

        parts = [f"Reviews fall from {band_avg['On time']:.2f} for on-time orders"]

        if "1-7 days late" in band_avg:
            parts.append(f"to {band_avg['1-7 days late']:.2f} for 1-7 days late")

        if "8-30 days late" in band_avg:
            parts.append(f"and {band_avg['8-30 days late']:.2f} for 8-30 days late")

        tk_delay = " ".join(parts) + "."

        if band_n.get("30+ days late", 10**9) < 500:

            tk_delay += (
                f" The 30+ group has only {int(band_n['30+ days late']):,} "
                f"orders, so read it with care."
            )

    tk_late_trend = None

    if not monthly.empty:

        hi = monthly.loc[monthly["late_rate"].idxmax()]
        lo = monthly.loc[monthly["late_rate"].idxmin()]

        tk_late_trend = (
            f"The late rate peaks at {hi['late_rate']:.1f}% in "
            f"{month_label(hi['month'])} and is lowest at "
            f"{lo['late_rate']:.1f}% in {month_label(lo['month'])}."
        )

    tk_gap = None

    if pd.notna(ontime_review) and pd.notna(late_review):

        tk_gap = (
            f"Late orders score {late_review:.2f} stars against "
            f"{ontime_review:.2f} for on-time orders, a gap of "
            f"{ontime_review - late_review:.2f} stars."
        )

    late_scores_dash = reviewed[reviewed["is_late"]]["review_score"]
    ontime_scores_dash = reviewed[~reviewed["is_late"]]["review_score"]

    tk_star = None

    if len(late_scores_dash) and len(ontime_scores_dash):

        tk_star = (
            f"{(late_scores_dash == 1).mean() * 100:.1f}% of late orders get "
            f"1 star, against {(ontime_scores_dash == 1).mean() * 100:.1f}% "
            f"of on-time orders."
        )

    late_days_only = orders.loc[
        orders["is_late"] & (orders["days_late"] <= 30),
        "days_late",
    ]

    tk_hist = None

    if orders["is_late"].any():

        very_late = int((orders["days_late"] > 30).sum())

        tk_hist = (
            f"Most late orders are late by only a few days (median "
            f"{orders.loc[orders['is_late'], 'days_late'].median():.1f}); "
            f"{very_late:,} orders ({very_late / len(orders) * 100:.2f}% of "
            f"all) were more than 30 days late."
        )

    vol_table = state_summary.sort_values(
        "late_orders",
        ascending=False,
    ).head(10)

    tk_volume = None

    if len(vol_table) >= 2 and state_summary["late_orders"].sum() > 0:

        v1 = vol_table.iloc[0]

        top2_share = (
            vol_table["late_orders"].iloc[:2].sum()
            / state_summary["late_orders"].sum()
            * 100
        )

        tk_volume = (
            f"{v1['customer_state']} has the most late orders "
            f"({int(v1['late_orders']):,}) with a {v1['late_rate']:.1f}% late "
            f"rate; the top two states cause {top2_share:.0f}% of all "
            f"late orders."
        )

    # ========================================================
    # CHART LAYOUT (follows the team mock-up)
    #   row 1: Monthly trend | Monthly revenue
    #   row 2: Review rating by top category | Top category
    #   row 3: Late rate by state | Delivery punctuality mix
    #   row 4: Review by delay | Late rate over time
    # ========================================================

    # ---------- ROW 1 : monthly trend + monthly revenue ----------

    left, right = st.columns(2, gap="medium")

    with left:

        if monthly.empty:
            empty_note()

        else:

            fig_month = go.Figure()

            fig_month.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["orders"],
                    name="Orders",
                    mode="lines+markers",
                    line=dict(color=C["primary"], width=3),
                    marker=dict(size=6),
                    fill="tozeroy",
                    fillcolor="rgba(31,16,142,0.06)",
                    hovertemplate="%{x|%b %Y}: %{y:,} orders<extra></extra>",
                )
            )

            fig_month.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["3-month average"],
                    name="3-month avg",
                    mode="lines",
                    line=dict(color=C["green"], width=3),
                    hovertemplate="%{x|%b %Y}: %{y:,.0f} avg<extra></extra>",
                )
            )

            peak_row = monthly.loc[monthly["orders"].idxmax()]

            fig_month.add_annotation(
                x=peak_row["month"],
                y=peak_row["orders"],
                text=(
                    f"{peak_row['month'].strftime('%b %y')}: "
                    f"{int(peak_row['orders']):,}"
                ),
                showarrow=True,
                arrowhead=0,
                arrowcolor=C["ink"],
                ax=0,
                ay=-34,
                bgcolor=C["ink"],
                font=dict(color="#FFFFFF", size=11, family=FONT_MONO),
                borderpad=5,
            )

            style_fig(
                fig_month,
                "Monthly trend",
                "Q1 · Orders vs 3-month average",
                height=420,
                legend=True,
            )

            fig_month.update_xaxes(title_text="Month")
            fig_month.update_yaxes(title_text="Orders")

            show_chart(fig_month)

            takeaway(tk_orders)

    with right:

        if monthly.empty:
            empty_note()

        else:

            fig_revenue = go.Figure()

            fig_revenue.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["revenue"],
                    name="Revenue",
                    mode="lines+markers",
                    line=dict(color=C["green_dark"], width=3),
                    marker=dict(size=6),
                    fill="tozeroy",
                    fillcolor="rgba(0,165,114,0.08)",
                    hovertemplate="%{x|%b %Y}: %{y:,.0f} BRL<extra></extra>",
                )
            )

            fig_revenue.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["3-month avg revenue"],
                    name="3-month avg",
                    mode="lines",
                    line=dict(color=C["orange"], width=3),
                    hovertemplate="%{x|%b %Y}: %{y:,.0f} BRL avg<extra></extra>",
                )
            )

            peak_rev = monthly.loc[monthly["revenue"].idxmax()]

            fig_revenue.add_annotation(
                x=peak_rev["month"],
                y=peak_rev["revenue"],
                text=(
                    f"{peak_rev['month'].strftime('%b %y')}: "
                    f"{compact_number(peak_rev['revenue'])}"
                ),
                showarrow=True,
                arrowhead=0,
                arrowcolor=C["ink"],
                ax=0,
                ay=-34,
                bgcolor=C["ink"],
                font=dict(color="#FFFFFF", size=11, family=FONT_MONO),
                borderpad=5,
            )

            style_fig(
                fig_revenue,
                "Monthly revenue",
                "Q1 · Revenue vs 3-month average (BRL)",
                height=420,
                legend=True,
            )

            fig_revenue.update_xaxes(title_text="Month")
            fig_revenue.update_yaxes(title_text="Revenue (BRL)")

            show_chart(fig_revenue)

            takeaway(tk_revenue)

    # ---------- ROW 2 : review rating by top category + top category ----------

    left, right = st.columns([1, 2], gap="medium")

    with left:

        if category_plot.empty:
            empty_note()

        else:

            # green = at or above the average review of the selected orders
            review_colors = [
                C["outline"]
                if pd.isna(value)
                else (
                    C["green"]
                    if pd.isna(avg_review) or value >= avg_review
                    else C["orange"]
                )
                for value in category_plot["avg_review"]
            ]

            fig_cat_review = go.Figure(
                go.Bar(
                    x=category_plot["avg_review"],
                    y=category_plot["category"],
                    orientation="h",
                    marker_color=review_colors,
                    text=[
                        f"{v:.2f}" if pd.notna(v) else "N/A"
                        for v in category_plot["avg_review"]
                    ],
                    textposition="outside",
                    textfont=dict(family=FONT_MONO, size=12, color=C["ink"]),
                    cliponaxis=False,
                    hovertemplate=(
                        "%{y}: %{x:.2f} stars<extra></extra>"
                    ),
                )
            )

            style_fig(
                fig_cat_review,
                "Review rating by top category",
                "Q4 · Average review, top 10 categories",
                height=460,
            )

            fig_cat_review.update_yaxes(
                autorange="reversed",
                title_text="Category",
            )

            fig_cat_review.update_xaxes(
                range=[0, 5.6],
                title_text="Average review (1-5)",
            )

            show_chart(fig_cat_review)

            takeaway(tk_cat_review)

    with right:

        if category_plot.empty:
            empty_note()

        else:

            fig_category = go.Figure(
                go.Bar(
                    x=category_plot["price"],
                    y=category_plot["category"],
                    orientation="h",
                    marker_color=C["primary"],
                    text=[compact_number(v) for v in category_plot["price"]],
                    textposition="outside",
                    textfont=dict(family=FONT_MONO, size=12, color=C["ink"]),
                    cliponaxis=False,
                    hovertemplate="%{y}: %{x:,.0f} BRL<extra></extra>",
                )
            )

            style_fig(
                fig_category,
                "Top category",
                "Q4 · Highest revenue categories (BRL)",
                height=460,
            )

            fig_category.update_yaxes(
                autorange="reversed",
                title_text="Category",
            )

            fig_category.update_xaxes(
                range=[0, category_plot["price"].max() * 1.18],
                title_text="Revenue (BRL)",
            )

            show_chart(fig_category)

            takeaway(tk_cat)

    # ---------- ROW 3 : late rate by state + delivery punctuality mix ----------

    left, right = st.columns([2, 1], gap="medium")

    with left:

        if state_chart.empty:
            empty_note("No state has 100+ orders under the current filters.")

        else:

            state_plot = state_chart.copy().reset_index(drop=True)

            # Rank decides the colour: top 2 red, next 3 orange, rest indigo
            state_plot["tier"] = [
                "Highest 2" if i < 2 else "Elevated" if i < 5 else "Other"
                for i in range(len(state_plot))
            ]

            state_plot = state_plot.sort_values("late_rate")

            fig_state = px.bar(
                state_plot,
                x="late_rate",
                y="customer_state",
                orientation="h",
                text="late_rate",
                color="tier",
                color_discrete_map={
                    "Highest 2": C["red"],
                    "Elevated": C["orange"],
                    "Other": C["primary"],
                },
            )

            fig_state.update_yaxes(
                categoryorder="array",
                categoryarray=list(state_plot["customer_state"]),
            )

            fig_state.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False,
            )

            style_fig(
                fig_state,
                "Late rate by state",
                "Q2 · Top 10 states by late rate (min 100 orders)",
                height=440,
            )

            # explicit axis titles with room below the tick labels,
            # so the x-axis label is always visible
            fig_state.update_xaxes(
                range=[0, state_plot["late_rate"].max() * 1.18],
                title_text="Late delivery rate (%)",
                title_standoff=14,
                ticksuffix="%",
            )

            fig_state.update_yaxes(title_text="State")

            show_chart(fig_state)

            takeaway(tk_state)

    with right:

        severity = orders["days_late"].apply(delay_band)

        severity = (
            severity[severity != "Unknown"]
            .value_counts()
            .reindex(DELAY_ORDER)
            .dropna()
            .reset_index()
        )

        severity.columns = ["delay_group", "orders"]

        fig_severity = px.pie(
            severity,
            names="delay_group",
            values="orders",
            hole=0.62,
            color="delay_group",
            color_discrete_map=DELAY_COLORS,
            category_orders={"delay_group": DELAY_ORDER},
        )

        fig_severity.update_traces(
            sort=False,
            textinfo="percent",
            textfont=dict(family=FONT_MONO, size=12),
            hovertemplate="%{label}: %{value:,} orders<extra></extra>",
            marker=dict(line=dict(color="#FFFFFF", width=2)),
        )

        style_fig(
            fig_severity,
            "Delivery punctuality mix",
            "Q2 · Share of orders by delay",
            height=440,
            legend=True,
        )

        fig_severity.update_layout(
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.02,
                xanchor="center",
                x=0.5,
            ),
            annotations=[
                dict(
                    text=f"<b>{late_rate:.1f}%</b><br>late",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(family=FONT_HEAD, size=20, color=C["ink"]),
                )
            ],
        )

        show_chart(fig_severity)

        takeaway(tk_punct)

    # ---------- ROW 4 : review by delay + late rate over time ----------

    left, right = st.columns([1, 2], gap="medium")

    with left:

        if review_summary.empty:
            empty_note("No reviews under the current filters.")

        else:

            fig_review = px.bar(
                review_summary,
                x="delay_group",
                y="average_review",
                text="average_review",
                color="delay_group",
                category_orders={"delay_group": DELAY_ORDER},
                color_discrete_map=DELAY_COLORS,
                hover_data={"orders": ":,"},
            )

            fig_review.update_traces(
                texttemplate="%{text:.2f}",
                textposition="outside",
                width=0.55,
                textfont=dict(family=FONT_MONO, size=13, color=C["ink"]),
            )

            style_fig(
                fig_review,
                "Review by delay",
                "Q3 · Average rating by timeliness",
                height=420,
            )

            fig_review.update_xaxes(title_text="Delivery")

            fig_review.update_yaxes(
                range=[0, 5.4],
                title_text="Average review (1-5)",
            )

            show_chart(fig_review)

            takeaway(tk_delay)

    with right:

        if monthly.empty:
            empty_note()

        else:

            fig_late_trend = go.Figure()

            # no horizontal reference line (team feedback: cleaner chart)
            fig_late_trend.add_trace(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["late_rate"],
                    name="Late rate",
                    mode="lines+markers",
                    line=dict(color=C["red"], width=3),
                    marker=dict(size=6),
                    fill="tozeroy",
                    fillcolor="rgba(186,26,26,0.07)",
                    hovertemplate="%{x|%b %Y}: %{y:.1f}% late<extra></extra>",
                )
            )

            style_fig(
                fig_late_trend,
                "Late rate over time",
                "Q2 · Share of orders delivered late (%)",
                height=420,
            )

            fig_late_trend.update_xaxes(title_text="Month")

            fig_late_trend.update_yaxes(
                title_text="Late rate (%)",
                ticksuffix="%",
                rangemode="tozero",
            )

            show_chart(fig_late_trend)

            takeaway(tk_late_trend)

    # ---------- ROW 5 : Brazil map + late orders by state ----------

    state_map = state_summary.copy()

    state_map["avg_review"] = state_map["customer_state"].map(
        reviewed.groupby("customer_state")["review_score"].mean()
    )

    metric = st.radio(
        "Map metric",
        ["Late rate (%)", "Late orders", "Average review"],
        horizontal=True,
        key="map_metric",
    )

    left, right = st.columns([3, 2], gap="medium")

    with left:

        if metric == "Late rate (%)":

            map_fig = brazil_map(
                state_map, "late_rate", "Late rate (%)", "Reds",
                "Late rate by state",
                "Q2 · Share of delivered orders that arrived late",
            )

            pool = state_map[state_map["orders"] >= 100].nlargest(3, "late_rate")

            tk_map = (
                "Darkest states (100+ orders): "
                + ", ".join(
                    f"{r.customer_state} {r.late_rate:.1f}%"
                    for r in pool.itertuples()
                )
                + "."
                if not pool.empty
                else None
            )

        elif metric == "Late orders":

            map_fig = brazil_map(
                state_map, "late_orders", "Late orders", "Reds",
                "Late orders by state",
                "Q2 · Number of late orders",
            )

            pool = state_map.nlargest(3, "late_orders")

            tk_map = (
                "Most late orders: "
                + ", ".join(
                    f"{r.customer_state} {int(r.late_orders):,}"
                    for r in pool.itertuples()
                )
                + "."
                if not pool.empty
                else None
            )

        else:

            map_fig = brazil_map(
                state_map.dropna(subset=["avg_review"]),
                "avg_review", "Average review", "RdYlGn",
                "Average review by state",
                "Q3 · Average rating (1-5), red = lower",
            )

            pool = state_map[
                (state_map["orders"] >= 100) & state_map["avg_review"].notna()
            ].nsmallest(3, "avg_review")

            tk_map = (
                "Lowest average review (100+ orders): "
                + ", ".join(
                    f"{r.customer_state} {r.avg_review:.2f}"
                    for r in pool.itertuples()
                )
                + "."
                if not pool.empty
                else None
            )

        show_chart(map_fig)

        takeaway(tk_map)

        if load_brazil_geo() is None:

            st.caption(
                "State borders could not be downloaded, so the map shows "
                "one bubble per state. Put a brazil_states.geojson file in "
                "app/assets/ to get the full map."
            )

    with right:

        if vol_table.empty:
            empty_note()

        else:

            fig_volume = px.bar(
                vol_table,
                x="customer_state",
                y="late_orders",
                color="late_rate",
                color_continuous_scale="Reds",
                text="late_orders",
            )

            fig_volume.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                cliponaxis=False,
                constraintext="none",
                textfont=dict(family=FONT_MONO, size=12, color=C["ink"]),
            )

            style_fig(
                fig_volume,
                "Late orders by state",
                "Q2 · Top 10 by number of late orders",
                height=520,
            )

            fig_volume.update_xaxes(title_text="State")

            fig_volume.update_yaxes(title_text="Number of late orders")

            fig_volume.update_layout(
                coloraxis_colorbar=dict(
                    title=dict(text="Late rate (%)", side="right"),
                    thickness=14,
                    len=0.75,
                ),
            )

            show_chart(fig_volume)

            takeaway(tk_volume)

    # ---------- ROW 6 : heat map (state x month) ----------

    heat_rate, heat_count = heatmap_tables(orders)

    if heat_rate is None or heat_rate.empty:

        empty_note("No orders from 2017 onwards under the current filters.")

    else:

        heat_view = heat_rate.copy()

        heat_view.columns = [c.strftime("%b %Y") for c in heat_rate.columns]

        fig_heat = px.imshow(
            heat_view,
            aspect="auto",
            color_continuous_scale="Reds",
            zmin=0,
            zmax=0.4,
            text_auto=".0%",
            labels={"x": "Month", "y": "State", "color": "Late rate"},
        )

        style_fig(
            fig_heat,
            "Late rate by state and month",
            "When and where is lateness worst? (10 biggest states)",
            height=520,
        )

        fig_heat.update_yaxes(type="category", dtick=1, tickfont=dict(size=13))

        fig_heat.update_xaxes(
            type="category",
            tickangle=-45,
            tickfont=dict(size=11),
            title_text="Month",
        )

        fig_heat.update_yaxes(title_text="State")

        fig_heat.update_traces(textfont_size=9)

        fig_heat.update_layout(
            coloraxis_colorbar=dict(tickformat=".0%", thickness=14),
        )

        show_chart(fig_heat)

        cell = worst_heat_cell(heat_rate, heat_count)

        heat_text = None

        if cell is not None:

            heat_text = (
                f"The worst cell is {cell['customer_state']} in "
                f"{cell['month'].strftime('%b %Y')} ({cell['rate'] * 100:.0f}% "
                f"late, {int(cell['n'])} orders)."
            )

            if len(monthly) >= 2:

                top_months = monthly.nlargest(2, "late_rate")["month"]

                heat_text += (
                    " Overall, late rates are highest in "
                    + " and ".join(month_label(m) for m in top_months)
                    + "."
                )

        takeaway(heat_text)

    # ---------- ROW 7 : three charts in one row ----------

    col_a, col_b, col_c = st.columns(3, gap="medium")

    with col_a:

        if pd.isna(ontime_review) or pd.isna(late_review):
            empty_note("No reviews under the current filters.")

        else:

            fig_gap = compare_bar(
                ["On time", "Late"],
                [ontime_review, late_review],
                [C["green"], C["red"]],
                "Average review score",
                "Q3 · On-time vs late orders",
                ".2f",
                y_range=[0, 5.4],
                height=420,
                x_title="Delivery",
                y_title="Average review (1-5)",
            )

            show_chart(fig_gap)

            takeaway(tk_gap)

    with col_b:

        if len(late_scores_dash) and len(ontime_scores_dash):

            show_chart(
                star_share_fig(late_scores_dash, ontime_scores_dash)
            )

            takeaway(tk_star)

        else:
            empty_note("No reviews under the current filters.")

    with col_c:

        if late_days_only.empty:
            empty_note("No late orders under the current filters.")

        else:

            fig_hist = go.Figure(
                go.Histogram(
                    x=late_days_only,
                    xbins=dict(start=0, end=30, size=1),
                    marker_color=C["red"],
                    hovertemplate="%{x} days late: %{y} orders<extra></extra>",
                )
            )

            style_fig(
                fig_hist,
                "How late are late orders?",
                "Q2 · Late orders, up to 30 days",
                height=420,
            )

            fig_hist.update_xaxes(title_text="Days late")

            fig_hist.update_yaxes(title_text="Number of late orders")

            show_chart(fig_hist)

            takeaway(tk_hist)


    # ========================================================
    # AI ANALYSIS
    # ========================================================

    section_head(
        "auto_awesome",
        "AI analysis",
        "Only aggregate figures are sent to the AI model; "
        "raw order-level data is not sent.",
    )

    button_column, _spacer = st.columns([1, 3])

    run_ai = button_column.button("Explain current results with AI")

    if run_ai:

        top_states = (
            state_summary
            .sort_values("late_rate", ascending=False)
            .head(3)
        )

        facts = [
            f"Orders: {total_orders:,}",
            f"Revenue: {total_revenue:,.0f} BRL",
            f"On-time rate: {on_time_rate:.1f}%",
            f"Late rate: {late_rate:.1f}%",
        ]

        if pd.notna(avg_review):
            facts.append(f"Average review: {avg_review:.2f}")

        if not top_states.empty:

            top_state_text = ", ".join(
                f"{row.customer_state}: {row.late_rate:.1f}%"
                for row in top_states.itertuples()
            )

            facts.append(
                "Highest late-rate states: " + top_state_text
            )

        with st.spinner("The AI is analysing the current results..."):
            result = ai_summary("\n".join(facts))

        st.markdown(result)

        st.caption(
            "AI-generated interpretation. "
            "Always verify it against the charts "
            "before using it in the report."
        )

    # ========================================================
    # CSV DOWNLOAD
    # ========================================================

    st.sidebar.divider()

    csv_data = (
        filtered
        .drop(columns=["month"], errors="ignore")
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.sidebar.download_button(
        "Download CSV",
        data=csv_data,
        file_name="olist_filtered_data.csv",
        mime="text/csv",
    )


# ============================================================
# 11. STATISTICAL TEST
# ============================================================

elif page == "Statistical Test":

    review_data = ALL_ORDERS.dropna(subset=["review_score"])

    late_scores = review_data[review_data["is_late"]]["review_score"]

    ontime_scores = review_data[~review_data["is_late"]]["review_score"]

    late_mean = late_scores.mean()
    ontime_mean = ontime_scores.mean()

    gap = ontime_mean - late_mean

    t_stat, p_value = stats.ttest_ind(
        late_scores,
        ontime_scores,
        equal_var=False,
        nan_policy="omit",
    )

    # 95% confidence interval for the gap (Welch standard error)
    n_late = len(late_scores)
    n_ontime = len(ontime_scores)

    standard_error = (
        late_scores.var(ddof=1) / n_late
        + ontime_scores.var(ddof=1) / n_ontime
    ) ** 0.5

    ci_low = gap - 1.96 * standard_error
    ci_high = gap + 1.96 * standard_error

    # Cohen's d (effect size)
    pooled_sd = (
        (
            (n_late - 1) * late_scores.var(ddof=1)
            + (n_ontime - 1) * ontime_scores.var(ddof=1)
        )
        / (n_late + n_ontime - 2)
    ) ** 0.5

    cohen_d = (late_mean - ontime_mean) / pooled_sd

    size_label = (
        "small" if abs(cohen_d) < 0.5
        else "medium" if abs(cohen_d) < 0.8
        else "large"
    )

    p_text = "< 0.001" if p_value < 0.001 else f"{p_value:.4f}"

    significant = p_value < 0.05

    hero(
        "Welch two-sample t-test",
        "Statistical Test",
        "Do late deliveries receive significantly lower customer reviews?",
        badge=(
            f"p {p_text} · Significant"
            if significant
            else f"p = {p_text} · Not significant"
        ),
        badge_tone="" if significant else "warn",
        icon="science",
        dot=False,
    )

    kpi_grid(
        [
            kpi_card(
                "On-time review",
                f"{ontime_mean:.2f}",
                "verified",
                tone="good",
                chip=f"{n_ontime:,} reviewed orders",
            ),
            kpi_card(
                "Late review",
                f"{late_mean:.2f}",
                "schedule",
                tone="bad",
                chip=f"{n_late:,} reviewed orders",
                value_tone="bad",
            ),
            kpi_card(
                "Review gap",
                f"{gap:.2f} stars",
                "trending_down",
                tone="primary",
                chip="On-time minus late",
                value_tone="primary",
            ),
        ],
        cols=3,
    )

    callout(
        "info",
        "forum",
        f"<b>Q3 answer:</b> late orders score {late_mean:.2f} stars on "
        f"average against {ontime_mean:.2f} for on-time orders, a gap of "
        f"{gap:.2f} stars. In plain words: customers whose orders arrive "
        f"late rate Olist about {gap:.1f} stars lower, and this is not a "
        f"coincidence (Welch t-test, p {p_text}). "
        f"{len(ALL_ORDERS) - len(review_data):,} delivered orders without a "
        f"review are excluded.",
    )

    left, right = st.columns(2, gap="medium")

    with left:

        card_html(
            "Welch t-test summary",
            "Comparing customer review scores across delivery groups",
            html_table(
                ["Measure", "Result"],
                [
                    ["On-time orders with review", f"{n_ontime:,}"],
                    ["Late orders with review", f"{n_late:,}"],
                    ["Gap (on-time minus late)", f"{gap:.2f} stars"],
                    [
                        "95% confidence interval",
                        f"{ci_low:.2f} to {ci_high:.2f}",
                    ],
                    ["Welch t-statistic", (f"{t_stat:.2f}", "accent")],
                    ["p-value", (p_text, "good" if significant else "bad")],
                    [
                        "Effect size (Cohen's d)",
                        f"{cohen_d:.2f} ({size_label})",
                    ],
                ],
                aligns=["l", "r"],
                classes=["", "mono"],
            ),
        )

        if significant:

            callout(
                "success",
                "check_circle",
                "Late deliveries are associated with "
                "significantly lower customer review scores "
                f"(Welch t-test, p {p_text}).",
            )

        else:

            callout(
                "warn",
                "help",
                "The difference in review scores is not statistically "
                "significant at the 5% level.",
            )

        callout(
            "warn",
            "info",
            "Association does not prove causation. "
            "Other factors such as product quality or carrier distance "
            "may also affect review scores.",
        )

    with right:

        fig_test = compare_bar(
            ["On time", "Late"],
            [ontime_mean, late_mean],
            [C["green"], C["red"]],
            "Average review: on-time vs late",
            "Mean star rating (1 to 5 scale)",
            ".2f",
            y_range=[0, 5.4],
            height=520,
        )

        show_chart(fig_test)

        takeaway(
            f"Late orders score {gap:.2f} stars lower than on-time orders "
            f"({late_mean:.2f} against {ontime_mean:.2f})."
        )

    # ---------- star distribution ----------

    left, right = st.columns([7, 5], gap="medium")

    with left:

        star_mix = pd.DataFrame(
            {
                "Stars": [1, 2, 3, 4, 5],
                "On time": [
                    (ontime_scores == s).mean() * 100
                    for s in [1, 2, 3, 4, 5]
                ],
                "Late": [
                    (late_scores == s).mean() * 100
                    for s in [1, 2, 3, 4, 5]
                ],
            }
        )

        fig_stars = go.Figure()

        fig_stars.add_trace(
            go.Bar(
                x=star_mix["Stars"],
                y=star_mix["On time"],
                name="On time",
                marker_color=C["green"],
                hovertemplate="%{x} stars: %{y:.1f}%<extra>On time</extra>",
            )
        )

        fig_stars.add_trace(
            go.Bar(
                x=star_mix["Stars"],
                y=star_mix["Late"],
                name="Late",
                marker_color=C["red"],
                hovertemplate="%{x} stars: %{y:.1f}%<extra>Late</extra>",
            )
        )

        style_fig(
            fig_stars,
            "Star rating distribution",
            "Share of reviewed orders giving each rating (%)",
            height=380,
            legend=True,
        )

        fig_stars.update_layout(barmode="group")

        fig_stars.update_xaxes(
            tickvals=[1, 2, 3, 4, 5],
            ticktext=["1 ★", "2 ★", "3 ★", "4 ★", "5 ★"],
        )

        fig_stars.update_yaxes(ticksuffix="%")

        show_chart(fig_stars)

        takeaway(
            f"{(late_scores == 1).mean() * 100:.1f}% of late orders get 1 "
            f"star, against {(ontime_scores == 1).mean() * 100:.1f}% of "
            f"on-time orders; on-time orders are mostly 5 stars."
        )

    with right:

        card_html(
            "How to read this test",
            "A plain-language summary",
            "<ul>"
            "<li><b>Null hypothesis:</b> shipping late makes no difference "
            "to the average review score.</li>"
            "<li><b>Alternative:</b> late orders have a different (lower) "
            "average review.</li>"
            "<li><b>Welch test:</b> compares two means without assuming "
            "equal variances, which suits groups of very different size.</li>"
            f"<li><b>p-value:</b> the chance of a gap this big if the null "
            f"were true. Here p {p_text}, so we reject the null.</li>"
            f"<li><b>Effect size:</b> d = {cohen_d:.2f} is a "
            f"{size_label} difference, so the gap matters in practice, not "
            "just statistically.</li>"
            "<li><b>Caution:</b> the test shows an association only; other "
            "problems may travel with late delivery.</li>"
            "</ul>",
        )


# ============================================================
# 12. SELLER LOOKUP
# ============================================================

elif page == "Seller Lookup":

    hero_slot = st.empty()

    with hero_slot.container():

        hero(
            "Seller performance",
            "Seller Lookup",
            "Compare one seller's delivery and review performance "
            "with the overall platform, and see which sellers are late most often.",
            icon="storefront",
            dot=False,
        )

    seller_orders = get_seller_orders()

    seller_counts = (
        seller_orders
        .groupby("seller_id")["order_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    tab_lookup, tab_rank = st.tabs(
        ["Seller look-up", "Worst sellers (Q5)"]
    )

    with tab_lookup:
        seller_lookup_tab(seller_orders, seller_counts, hero_slot)

    with tab_rank:
        worst_sellers_tab(seller_orders)


# ============================================================
# 12B. RECOMMENDATIONS
# ============================================================

elif page == "Recommendations":

    numbers = recommendation_numbers(ALL_ORDERS, get_seller_orders())

    r1 = numbers["rec1"]
    r2 = numbers["rec2"]
    r3 = numbers["rec3"]

    gap_1star = numbers["star_gap"]
    rev_per_late = numbers["avg_rev_late"]

    hero(
        "From evidence to action",
        "Recommendations",
        "Three actions to cut late deliveries, each tied to a number "
        "from the analysis and an estimated business impact.",
        badge=f"{numbers['total_late']:,} late orders",
        badge_tone="neutral",
        icon="lightbulb",
        dot=False,
    )

    kpi_grid(
        [
            kpi_card(
                "Revenue on late orders",
                f"{numbers['late_revenue'] / 1_000_000:.2f}M BRL",
                "payments",
                tone="warn",
                chip=f"{numbers['late_revenue_share'] * 100:.1f}% of revenue",
            ),
            kpi_card(
                "1-star reviews: late orders",
                f"{numbers['star_late'] * 100:.1f}%",
                "sentiment_dissatisfied",
                tone="bad",
                chip="share of late orders",
                value_tone="bad",
            ),
            kpi_card(
                "1-star reviews: on-time orders",
                f"{numbers['star_ontime'] * 100:.1f}%",
                "sentiment_satisfied",
                tone="good",
                chip="share of on-time orders",
                value_tone="good",
            ),
        ],
        cols=3,
    )

    def rec_card(number, title, text, stats):

        stat_html = "".join(
            f'<div class="rec-stat"><b>{html.escape(value)}</b>'
            f"<span>{html.escape(label)}</span></div>"
            for value, label in stats
        )

        render(
            f"""
            <div class="rec">
                <div class="rec-n">{number}</div>
                <div class="rec-body">
                    <div class="rec-title">{html.escape(title)}</div>
                    <p>{text}</p>
                    <div class="rec-stats">{stat_html}</div>
                </div>
            </div>
            """
        )

    others = ", ".join(r1["top5"][1:])

    rec_card(
        1,
        f"Fix delivery routes into {r1['top_state']} first (then {others})",
        f"{r1['top_state']} has about {r1['state_fewer']:,.0f} more late "
        f"orders than the national rate would give; the top 5 states have "
        f"about {r1['top5_fewer']:,.0f} "
        f"({r1['top5_fewer'] / numbers['total_late'] * 100:.0f}% of all late "
        f"orders). Late orders get 1-star reviews "
        f"{numbers['star_late'] * 100:.1f}% of the time against "
        f"{numbers['star_ontime'] * 100:.1f}% for on-time orders.",
        [
            (f"{r1['state_fewer']:,.0f}", f"fewer late orders ({r1['top_state']})"),
            (f"{r1['state_fewer'] * gap_1star:,.0f}", "fewer 1-star reviews"),
            (f"{r1['state_fewer'] * rev_per_late:,.0f} BRL", "revenue on those orders"),
            (f"{r1['top5_fewer']:,.0f}", "fewer late orders (top 5 states)"),
            (f"{r1['top5_fewer'] * rev_per_late:,.0f} BRL", "revenue (top 5 states)"),
        ],
    )

    rec_card(
        2,
        "Put the worst sellers on an improvement plan",
        f"The worst 10% of sellers with at least 30 orders "
        f"({r2['n_worst']} sellers) are late "
        f"{r2['worst_late_rate'] * 100:.1f}% of the time against "
        f"{numbers['avg_late'] * 100:.1f}% for the platform. At the platform "
        f"average they would have about {r2['fewer']:,.0f} fewer late orders "
        f"(about {r2['fewer'] / numbers['total_late'] * 100:.0f}% of all). "
        f"Impact is limited because lateness is spread across many sellers.",
        [
            (f"{r2['fewer']:,.0f}", "fewer late orders"),
            (f"{r2['fewer'] * gap_1star:,.0f}", "fewer 1-star reviews"),
            (f"{r2['fewer'] * rev_per_late:,.0f} BRL", "revenue on those orders"),
        ],
    )

    rec_card(
        3,
        "Plan extra capacity and longer estimates for peak months",
        f"Nov-Dec 2017 and Feb-Mar 2018 contain "
        f"{r3['peak_share_orders'] * 100:.0f}% of orders but "
        f"{r3['peak_share_late'] * 100:.1f}% of late orders "
        f"({r3['peak_late_rate'] * 100:.1f}% late against "
        f"{r3['rest_late_rate'] * 100:.1f}% in other months). Action: agree "
        f"carrier capacity in advance for these months, especially for the "
        f"worst states, and show customers longer delivery estimates.",
        [
            (f"{r3['fewer']:,.0f}", "fewer late orders"),
            (f"{r3['fewer'] * gap_1star:,.0f}", "fewer 1-star reviews"),
            (f"{r3['fewer'] * rev_per_late:,.0f} BRL", "revenue on those orders"),
        ],
    )

    impact = pd.DataFrame(
        {
            "action": [
                f"Top 5 states",
                "Worst 10% of sellers",
                "Peak months",
            ],
            "fewer": [r1["top5_fewer"], r2["fewer"], r3["fewer"]],
        }
    )

    fig_impact = go.Figure(
        go.Bar(
            x=impact["fewer"],
            y=impact["action"],
            orientation="h",
            marker_color=[C["primary"], C["orange"], C["green"]],
            text=[f"{v:,.0f}" for v in impact["fewer"]],
            textposition="outside",
            textfont=dict(family=FONT_MONO, size=13, color=C["ink"]),
            cliponaxis=False,
            hovertemplate="%{y}: %{x:,.0f} late orders<extra></extra>",
        )
    )

    style_fig(
        fig_impact,
        "Estimated late orders avoided",
        "If each area reached its comparison level (areas overlap, so do not add them up)",
        height=340,
    )

    fig_impact.update_yaxes(autorange="reversed", title_text="Action")

    fig_impact.update_xaxes(
        range=[0, impact["fewer"].max() * 1.2],
        title_text="Late orders avoided",
    )

    show_chart(fig_impact)

    takeaway(
        f"Peak-month planning has the biggest estimated effect "
        f"({r3['fewer']:,.0f} late orders), ahead of the top 5 states "
        f"({r1['top5_fewer']:,.0f}) and the worst sellers ({r2['fewer']:,.0f})."
        if r3["fewer"] >= max(r1["top5_fewer"], r2["fewer"])
        else
        f"The largest estimated effect is in the top 5 states "
        f"({r1['top5_fewer']:,.0f} late orders), then peak months "
        f"({r3['fewer']:,.0f}) and the worst sellers ({r2['fewer']:,.0f})."
    )

    callout(
        "warn",
        "info",
        "These estimates assume that on-time delivery would give the review "
        "pattern of on-time orders. The t-test shows an association, not "
        "proof of cause, so treat them as upper bounds. Late orders carry "
        f"{numbers['late_revenue'] / 1_000_000:.2f} million BRL "
        f"({numbers['late_revenue_share'] * 100:.1f}% of revenue); this is "
        "revenue on orders that arrived late, not revenue lost.",
    )

    card_html(
        "Limitations",
        "What this analysis can and cannot say",
        "<ul>"
        "<li>The analysis shows association, not proof of cause: late delivery "
        "goes with low reviews, but other problems (for example damaged items) "
        "may travel with late delivery.</li>"
        "<li>\"Late\" is measured against Olist's own estimated delivery date, "
        "which is padded (typical orders arrive about 12 days early).</li>"
        "<li>Revenue is item price only (no freight). The data covers "
        "Sep 2016 to Aug 2018; 2016 is almost empty, so the trend starts in "
        "January 2017.</li>"
        "<li>Delivered orders without a review (0.7%) are excluded from the "
        "review analysis.</li>"
        "<li>Seller IDs are anonymised, so sellers can be ranked but not "
        "named.</li>"
        "<li>Causes of the spikes (peak months, north-east states) are "
        "hypotheses; the data does not test them.</li>"
        "</ul>",
    )


# ============================================================
# 13. DATA CLEANING
# ============================================================

elif page == "Data Cleaning":

    RAW_ORDERS = 99441

    retention = len(ALL_ORDERS) / RAW_ORDERS * 100

    hero(
        "Pipeline audit trail",
        "Data Cleaning",
        "Cleaning and preparation steps used for the Olist analysis.",
        badge=f"{retention:.1f}% retention",
        icon="cleaning_services",
        dot=False,
    )

    kpi_grid(
        [
            kpi_card(
                "Raw orders",
                f"{RAW_ORDERS:,}",
                "inventory",
                chip="Before cleaning",
            ),
            kpi_card(
                "Delivered orders analysed",
                f"{len(ALL_ORDERS):,}",
                "task_alt",
                tone="good",
                chip=f"{retention:.1f}% of raw orders kept",
                chip_tone="good",
                value_tone="primary",
            ),
            kpi_card(
                "Late orders",
                f"{int(ALL_ORDERS['is_late'].sum()):,}",
                "schedule",
                tone="bad",
                chip=f"{ALL_ORDERS['is_late'].mean() * 100:.1f}% of analysed orders",
                value_tone="bad",
            ),
        ],
        cols=3,
    )

    cleaning_steps = [
        ["01", "Convert date columns to datetime", "Needed to subtract and resample dates", "99,441", "99,441"],
        ["02", "Keep delivered orders only", "Only delivered orders can be late", "99,441", "96,478"],
        ["03", "Drop orders with no delivery date", "Cannot calculate delivery time", "96,478", "96,470"],
        ["04", "Merge item prices into orders", "Needed revenue per order (sum of item prices)", "96,470", "96,470"],
        ["05", "Check extreme delays (>30 days late)", "Real late orders are kept in all calculations; delay-size charts are capped at 30 days", "96,470", "96,470"],
        ["06", "Start monthly trend from Jan 2017", "Sep-Dec 2016 have almost no orders (incomplete start of data)", "24 months", "20 months"],
        ["07", "Keep one review per order", "Some orders have several reviews", "99,224", "98,673"],
        ["08", "Fill missing category names", "1,537 items have no category, 22 have no English name", "1,559 missing", ("0 missing", "good")],
    ]

    card_html(
        "Cleaning log",
        "8-step transformation pipeline from raw CSVs to analytics-ready dataset",
        html_table(
            ["Step", "Action", "Reason", "Before", "After"],
            cleaning_steps,
            aligns=["l", "l", "l", "r", "r"],
            classes=["mono accent", "", "muted", "mono muted", "mono"],
        ),
    )

    left, right = st.columns(2, gap="medium")

    with left:

        card_html(
            "Definition of a late order",
            None,
            '<div class="callout info" style="margin-top:8px">'
            '<span class="ms">info</span>'
            "<div>An order is late when "
            '<span class="code-chip">days_late &gt; 0</span>, '
            "meaning that it arrived after Olist's estimated delivery date."
            "</div></div>",
        )

    with right:

        card_html(
            "Important data decisions",
            None,
            "<ul>"
            "<li>One order may contain several products.</li>"
            "<li>Order-level KPIs are calculated after collapsing item rows to one order.</li>"
            "<li>Revenue is the sum of item prices and excludes freight.</li>"
            "<li>Extreme delivery delays are kept because they are valid observations.</li>"
            "<li>Orders without reviews remain in delivery analysis.</li>"
            "<li>Missing reviews are excluded only from review-score calculations.</li>"
            "</ul>",
        )

    very_late_n = int((ALL_ORDERS["days_late"] > 30).sum())
    late_n = int(ALL_ORDERS["is_late"].sum())

    left, right = st.columns(2, gap="medium")

    with left:

        card_html(
            "Very long delays (more than 30 days late)",
            "Kept in every calculation, only capped on the delay-size chart",
            "<ul>"
            f"<li>{very_late_n:,} of {len(ALL_ORDERS):,} delivered orders "
            f"({very_late_n / len(ALL_ORDERS) * 100:.2f}%) were more than 30 "
            "days late.</li>"
            f"<li>They are {very_late_n / late_n * 100:.1f}% of all late "
            f"orders; the longest delay is "
            f"{ALL_ORDERS['days_late'].max():.0f} days.</li>"
            f"<li>The median order arrives about "
            f"{abs(ALL_ORDERS['days_late'].median()):.0f} days before the "
            "estimate, so Olist's estimates are padded.</li>"
            "</ul>",
        )

    with right:

        card_html(
            "Columns created",
            "New fields built during cleaning",
            "<ul>"
            '<li><span class="code-chip">days_late</span> delivery date minus '
            "estimated date, in fractional days.</li>"
            '<li><span class="code-chip">is_late</span> true when '
            '<span class="code-chip">days_late &gt; 0</span>.</li>'
            '<li><span class="code-chip">revenue</span> sum of item prices per '
            "order (freight excluded).</li>"
            '<li><span class="code-chip">month</span> purchase month, used for '
            "the trend charts.</li>"
            '<li><span class="code-chip">category</span> English category name '
            "with fallbacks.</li>"
            "</ul>",
        )


# ============================================================
# 14. ASK THE DATA
# ============================================================

elif page == "Ask the data":

    chat_page()


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()

st.caption(
    "Team 2 · Pandas Pioneers · "
    "Programming for Business Analytics · "
    "Olist Brazilian E-commerce Dataset"
)
