"""
Titan Company - Week 7 Day 4 - Interactive Streamlit Dashboard

LEARNING NOTE: Streamlit reruns this ENTIRE script, top to bottom, every
single time you interact with any widget (a slider, a button). There is
no "only update what changed" - the whole file executes again. This is
why the script structure below reads top-to-bottom like a linear script,
not like an event-driven GUI framework - because that's genuinely how
Streamlit works under the hood.

Run with: streamlit run day4_dashboard.py  (NOT `python day4_dashboard.py`)
"""

import sys
import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(SCRIPT_DIR, "..")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
CHARTS_DIR = os.path.join(PROJECT_ROOT, "charts")

DAY5_DIR = os.path.join(PROJECT_ROOT, "week04_financial_model")
sys.path.append(DAY5_DIR)
import W4D5_dcf_valuation as w4d5

st.set_page_config(page_title="Titan Company - Financial Model", layout="wide")

NAVY = "#1a1a2e"
ACCENT = "#c0392b"

# ---------------------------------------------------------------------------
# CACHED DATA LOADING - @st.cache_data means this function's result is
# stored and REUSED across reruns, as long as the inputs don't change.
# Without this, every slider drag would re-read the CSV from disk, which
# is wasteful since the pipeline data itself never changes mid-session.
# ---------------------------------------------------------------------------
@st.cache_data
def load_pipeline():
    df = pd.read_csv(os.path.join(DATA_DIR, "titan_pipeline_new.csv"))
    return df.sort_values("year").reset_index(drop=True)


@st.cache_data
def load_base_checks():
    return w4d5.preflight_cross_check()


df = load_pipeline()
base_checks = load_base_checks()

# ---------------------------------------------------------------------------
# HEADER + KPI CARDS
# ---------------------------------------------------------------------------
st.title("Titan Company Ltd — Financial Intelligence Dashboard")
st.caption("FY17-26 historical window | Standalone DCF valuation model")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("WACC", f"{base_checks['wacc_at_C9']:.2f}%")
kpi2.metric("Terminal Growth", f"{base_checks['terminal_growth_C22']:.2f}%")

dcf = pd.read_csv(os.path.join(DATA_DIR, "titan_dcf_valuation.csv"))
base_value = dcf[dcf["scenario"] == "base"]["value_per_share"].iloc[0]
kpi3.metric("Base Value/Share", f"Rs.{base_value:,.2f}")

driver_ranking = pd.read_csv(os.path.join(DATA_DIR, "titan_driver_ranking.csv"))
top_driver_row = driver_ranking.sort_values("rank").iloc[0]
top_driver_label = top_driver_row.get("driver_display", top_driver_row["driver"])
kpi4.metric("Top Driver", top_driver_label)

st.divider()

# ---------------------------------------------------------------------------
# LIVE INTERACTIVE SECTION - the highest-impact feature: dragging these
# sliders re-runs the ACTUAL DCF engine (not an approximation) and
# redraws the chart live. This directly showcases Week5's sensitivity
# work interactively instead of as a static image.
# ---------------------------------------------------------------------------
st.header("Live Sensitivity Explorer")
st.write("Drag the sliders below to see how WACC and Terminal Growth "
         "affect valuation in real time - this runs the actual DCF "
         "engine, not a lookup table.")

col_sliders, col_chart = st.columns([1, 2])

with col_sliders:
    wacc_input = st.slider("WACC (%)", min_value=2.0, max_value=8.0,
                            value=float(base_checks["wacc_at_C9"]), step=0.1)
    tg_input = st.slider("Terminal Growth (%)", min_value=0.5, max_value=5.0,
                          value=float(base_checks["terminal_growth_C22"]), step=0.1)

    if tg_input >= wacc_input - 0.5:
        st.warning("Terminal growth is too close to WACC - "
                    "results may be unstable or invalid. Widen the gap.")

# Recompute the DCF live, using the actual engine - not an approximation.
live_checks = dict(base_checks)
live_checks["wacc_at_C9"] = wacc_input
live_checks["terminal_growth_C22"] = tg_input

with col_chart:
    if tg_input < wacc_input - 0.5:
        results = []
        for scenario in ["bear", "base", "bull"]:
            forecast_df = w4d5.project_financials(df, live_checks, scenario, tg_input)
            valuation = w4d5.discount_and_value(forecast_df, wacc_input, tg_input, df, live_checks)
            results.append((scenario, valuation["value_per_share"]))

        fig, ax = plt.subplots(figsize=(7, 3.5))
        labels = [r[0].upper() for r in results]
        values = [r[1] for r in results]
        colors = [NAVY, ACCENT, NAVY]
        ax.barh(labels, values, color=colors)
        for i, v in enumerate(values):
            ax.text(v, i, f" Rs.{v:,.0f}", va="center", fontsize=9)
        ax.set_xlabel("Value per Share (Rs.)")
        ax.set_title(f"Live DCF - WACC={wacc_input:.1f}%, Terminal Growth={tg_input:.1f}%")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.error("Cannot compute - terminal growth too close to WACC.")

st.divider()

# ---------------------------------------------------------------------------
# STATIC CHART GALLERY - Day1's pre-built PNGs
# ---------------------------------------------------------------------------
st.header("Full Analysis")

chart_files = [
    ("football_field.png", "Valuation Range"),
    ("tornado_chart.png", "Driver Sensitivity"),
    ("montecarlo_histogram.png", "Monte Carlo Distribution"),
    ("wacc_tg_heatmap.png", "WACC x Terminal Growth Grid"),
    ("margin_driver_bars.png", "Margin Correlation"),
]

gallery_cols = st.columns(2)
for i, (filename, title) in enumerate(chart_files):
    path = os.path.join(CHARTS_DIR, filename)
    with gallery_cols[i % 2]:
        st.subheader(title)
        if os.path.exists(path):
            st.image(path, width='stretch')
        else:
            st.warning(f"{filename} not found - run week07_visualization/day1_charts.py first.")

st.divider()

# ---------------------------------------------------------------------------
# COMMENTARY PANEL - Day2's generated text
# ---------------------------------------------------------------------------
st.header("Analytical Commentary")
commentary_path = os.path.join(SCRIPT_DIR, "commentary.txt")
if os.path.exists(commentary_path):
    with open(commentary_path, "r", encoding="utf-8") as f:
        st.text(f.read())
else:
    st.warning("commentary.txt not found - run week07_visualization/day2_commentary.py first.")

st.divider()

# ---------------------------------------------------------------------------
# PLACEHOLDER for Week8's AI Q&A layer
# ---------------------------------------------------------------------------
st.header("Ask the Model")
st.info("Coming in Week 8: a grounded Q&A layer that answers questions "
        "about this analysis using only the numbers actually computed "
        "above - no invented figures.")