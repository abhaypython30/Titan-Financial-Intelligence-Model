"""
Titan Company - Week 7 Day 4
Interactive Financial Intelligence Dashboard
Run:
    streamlit run week07_visualization/W7D4_Streamlit_Dashboard.py
"""
from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
# ---------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Titan Company - Financial Model",
    page_icon="📊",
    layout="wide",
)
# ---------------------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
def find_project_root(start: Path) -> Path:
    """Find the Titan project root from either root or a subfolder."""
    for folder in [start, *start.parents]:
        if (folder / "data").is_dir() and (folder / "week04_financial_model").is_dir():
            return folder
    raise FileNotFoundError("Titan project root could not be located.")
try:
    PROJECT_ROOT = find_project_root(SCRIPT_DIR)
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()
DATA_DIR = PROJECT_ROOT / "data"
CHARTS_DIR = PROJECT_ROOT / "charts"
DCF_DIR = PROJECT_ROOT / "week04_financial_model"
DCF_FILE = DCF_DIR / "W4D5_dcf_valuation.py"
if not DCF_FILE.exists():
    st.error(f"DCF engine not found:\n\n{DCF_FILE}")
    st.stop()
if str(DCF_DIR) not in sys.path:
    sys.path.append(str(DCF_DIR))
try:
    import W4D5_dcf_valuation as w4d5
except Exception as exc:
    st.error("Could not import the DCF engine.")
    st.code(str(exc))
    st.stop()
MODEL_VERSION = DCF_FILE.stat().st_mtime
MIN_WACC_TG_GAP = 0.5
# ---------------------------------------------------------------------
# SAFE TITAN-INSPIRED THEME
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    html, body {
        font-family: "Segoe UI", Arial, sans-serif;
    }
    .stApp {
        background:
            radial-gradient(circle at 12% 12%, rgba(212,175,55,.10), transparent 30%),
            radial-gradient(circle at 90% 18%, rgba(192,57,43,.07), transparent 28%),
            linear-gradient(145deg, #090c14 0%, #111827 45%, #17172a 75%, #0b0d15 100%);
        color: #f4f4f5;
    }
    .block-container {
        padding-top: 2rem;
    }
    h1, h2, h3, p, label {
        color: #f4f4f5;
    }
    h1 {
        font-family: Georgia, "Times New Roman", serif !important;
        text-shadow: 0 0 16px rgba(212,175,55,.18);
    }
    h2 {
        border-bottom: 1px solid rgba(212,175,55,.24);
        padding-bottom: 6px;
    }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,.045);
        border: 1px solid rgba(212,175,55,.22);
        border-radius: 12px;
        padding: 14px 12px;
        box-shadow: 0 8px 22px rgba(0,0,0,.18);
    }
    section[data-testid="stSidebar"] {
        background: #0c101b;
        border-right: 1px solid rgba(212,175,55,.16);
    }
    section[data-testid="stSidebar"] * {
        color: #f4f4f5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# ---------------------------------------------------------------------
# DATA + MODEL HELPERS
# ---------------------------------------------------------------------
@st.cache_data
def _read_csv(path: str, modified_time: float) -> pd.DataFrame:
    """Cache a CSV until its modification time changes."""
    return pd.read_csv(path)
def load_csv(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    return _read_csv(str(path), path.stat().st_mtime)
@st.cache_data
def load_base_checks(model_version: float) -> dict:
    """Refresh preflight results when the DCF engine changes."""
    return w4d5.preflight_cross_check()
@st.cache_data(show_spinner=False)
def run_live_dcf(
    pipeline_df: pd.DataFrame,
    checks: dict,
    wacc: float,
    terminal_growth: float,
    model_version: float,
):
    """Run Bear/Base/Bull scenarios using the actual DCF engine."""
    rows = []
    forecasts = {}
    for scenario in ("bear", "base", "bull"):
        forecast = w4d5.project_financials(
            pipeline_df.copy(),
            dict(checks),
            scenario,
            terminal_growth,
        )
        valuation = w4d5.discount_and_value(
            forecast,
            wacc,
            terminal_growth,
            pipeline_df.copy(),
            dict(checks),
        )
        forecasts[scenario] = forecast
        rows.append({
            "scenario": scenario.upper(),
            "value_per_share": float(valuation["value_per_share"]),
        })
    results = pd.DataFrame(rows)
    base_live_value = results.loc[
        results["scenario"] == "BASE",
        "value_per_share"
    ].iloc[0]
    results["vs_base_pct"] = np.where(
        base_live_value != 0,
        (results["value_per_share"] / base_live_value - 1) * 100,
        np.nan,
    )
    return results, forecasts
def get_base_value(dcf_df: pd.DataFrame):
    required = {"scenario", "value_per_share"}
    if dcf_df.empty or not required.issubset(dcf_df.columns):
        return None
    rows = dcf_df[
        dcf_df["scenario"].astype(str).str.lower() == "base"
    ]
    if rows.empty:
        return None
    value = pd.to_numeric(
        rows["value_per_share"],
        errors="coerce"
    ).iloc[0]
    return value if pd.notna(value) else None
def get_top_driver(ranking_df: pd.DataFrame) -> str:
    required = {"rank", "driver"}
    if ranking_df.empty or not required.issubset(ranking_df.columns):
        return "N/A"
    ranked = ranking_df.copy()
    ranked["rank"] = pd.to_numeric(ranked["rank"], errors="coerce")
    ranked = ranked.dropna(subset=["rank"]).sort_values("rank")
    if ranked.empty:
        return "N/A"
    row = ranked.iloc[0]
    display = row.get("driver_display")
    if pd.notna(display) and str(display).strip():
        return str(display)
    return str(row["driver"])
def csv_bytes(dataframe: pd.DataFrame) -> bytes:
    return dataframe.to_csv(index=False).encode("utf-8")
# ---------------------------------------------------------------------
# LOAD + VALIDATE DATA
# ---------------------------------------------------------------------
df = load_csv("titan_pipeline_new.csv")
dcf = load_csv("titan_dcf_valuation.csv")
driver_ranking = load_csv("titan_driver_ranking.csv")
try:
    base_checks = load_base_checks(MODEL_VERSION)
except Exception as exc:
    st.error("DCF preflight cross-check failed.")
    st.code(str(exc))
    st.stop()
if df.empty:
    st.error("titan_pipeline_new.csv is missing or empty.")
    st.stop()
if "year" not in df.columns:
    st.error("The pipeline dataset does not contain a 'year' column.")
    st.stop()
df["year"] = pd.to_numeric(df["year"], errors="coerce")
if df["year"].isna().any():
    st.error("The year column contains missing or invalid values.")
    st.stop()
df = df.sort_values("year").reset_index(drop=True)
try:
    base_wacc = float(base_checks["wacc_at_C9"])
    base_tg = float(base_checks["terminal_growth_C22"])
except (KeyError, TypeError, ValueError) as exc:
    st.error("Required WACC / Terminal Growth assumptions are invalid.")
    st.code(str(exc))
    st.stop()
base_value = get_base_value(dcf)
top_driver = get_top_driver(driver_ranking)
start_year = int(df["year"].min())
end_year = int(df["year"].max())
year_window = f"FY{str(start_year)[-2:]}-{str(end_year)[-2:]}"
# ---------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------
st.sidebar.title("Valuation Controls")
st.sidebar.caption("Adjust assumptions and rerun the actual DCF model.")
if "wacc_slider" not in st.session_state:
    st.session_state.wacc_slider = base_wacc
if "tg_slider" not in st.session_state:
    st.session_state.tg_slider = base_tg
def reset_assumptions():
    st.session_state.wacc_slider = base_wacc
    st.session_state.tg_slider = base_tg
st.sidebar.button("Reset to Base Case", on_click=reset_assumptions)
wacc_input = st.sidebar.slider(
    "WACC (%)",
    min_value=float(min(2.0, base_wacc)),
    max_value=float(max(12.0, base_wacc)),
    step=0.1,
    key="wacc_slider",
)
tg_input = st.sidebar.slider(
    "Terminal Growth (%)",
    min_value=float(min(0.5, base_tg)),
    max_value=float(max(6.0, base_tg)),
    step=0.1,
    key="tg_slider",
)
selected_scenario = st.sidebar.selectbox(
    "Forecast Scenario",
    ("base", "bear", "bull"),
    format_func=str.upper,
)
st.sidebar.divider()
st.sidebar.metric("Current WACC", f"{wacc_input:.1f}%")
st.sidebar.metric("Current Terminal Growth", f"{tg_input:.1f}%")
st.sidebar.metric("WACC - Growth Gap", f"{wacc_input - tg_input:.1f}%")
# ---------------------------------------------------------------------
# HEADER + KPI CARDS
# ---------------------------------------------------------------------
st.title("Titan Company Ltd — Financial Intelligence Dashboard")
st.caption(
    f"{year_window} historical window | Standalone DCF valuation | "
    "Sensitivity | Monte Carlo | Financial analytics"
)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Base WACC", f"{base_wacc:.2f}%")
k2.metric("Terminal Growth", f"{base_tg:.2f}%")
k3.metric(
    "Base Value / Share",
    f"Rs.{base_value:,.2f}" if base_value is not None else "N/A",
)
k4.metric("Top Driver", top_driver)
st.divider()
# ---------------------------------------------------------------------
# LIVE DCF SENSITIVITY
# ---------------------------------------------------------------------
st.header("Live Sensitivity Explorer")
st.write(
    "Change WACC and Terminal Growth in the sidebar. "
    "The dashboard reruns the DCF engine instead of using a static lookup table."
)
valid_assumptions = tg_input < wacc_input - MIN_WACC_TG_GAP
live_results = pd.DataFrame()
live_forecasts = {}
if not valid_assumptions:
    st.error(
        f"Terminal Growth must remain at least "
        f"{MIN_WACC_TG_GAP:.1f}% below WACC."
    )
else:
    live_checks = {
        **base_checks,
        "wacc_at_C9": wacc_input,
        "terminal_growth_C22": tg_input,
    }
    try:
        with st.spinner("Recalculating DCF..."):
            live_results, live_forecasts = run_live_dcf(
                df,
                live_checks,
                wacc_input,
                tg_input,
                MODEL_VERSION,
            )
    except Exception as exc:
        st.error("The live DCF calculation failed.")
        st.code(str(exc))
if not live_results.empty:
    chart_col, table_col = st.columns([2, 1])
    with chart_col:
        fig, ax = plt.subplots(figsize=(8, 4))
        labels = live_results["scenario"].tolist()
        values = live_results["value_per_share"].tolist()
        colors = ["#8f2d2d", "#b8871a", "#2f6b5f"]
        ax.barh(labels, values, color=colors)
        for i, value in enumerate(values):
            ax.text(
                value,
                i,
                f" Rs.{value:,.0f}",
                va="center",
                fontsize=9
            )
        ax.set_xlabel("Value per Share (Rs.)")
        ax.set_title(
            f"Live DCF | WACC {wacc_input:.1f}% | "
            f"Terminal Growth {tg_input:.1f}%"
        )
        ax.margins(x=0.15)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)
    with table_col:
        st.subheader("Scenario Comparison")
        st.dataframe(
            live_results,
            width="stretch",
            hide_index=True,
            column_config={
                "scenario": "Scenario",
                "value_per_share": st.column_config.NumberColumn(
                    "Value / Share",
                    format="Rs. %.2f"
                ),
                "vs_base_pct": st.column_config.NumberColumn(
                    "vs Base",
                    format="%+.1f%%"
                ),
            },
        )
        st.download_button(
            "Download Valuation Results",
            data=csv_bytes(live_results),
            file_name="titan_live_valuation.csv",
            mime="text/csv",
        )
st.divider()
# ---------------------------------------------------------------------
# SCENARIO FORECAST
# ---------------------------------------------------------------------
st.header("Scenario Forecast")
if selected_scenario in live_forecasts:
    forecast = live_forecasts[selected_scenario]
    st.caption(
        f"Currently displaying the {selected_scenario.upper()} scenario."
    )
    st.dataframe(
        forecast,
        width="stretch",
        hide_index=True
    )
    st.download_button(
        f"Download {selected_scenario.upper()} Forecast",
        data=csv_bytes(forecast),
        file_name=f"titan_{selected_scenario}_forecast.csv",
        mime="text/csv",
    )
else:
    st.info(
        "A forecast will appear when the DCF assumptions are valid."
    )
st.divider()
# ---------------------------------------------------------------------
# FULL ANALYSIS
# ---------------------------------------------------------------------
st.header("Full Analysis")
visual_tab, history_tab, health_tab = st.tabs(
    ["Visual Analysis", "Historical Explorer", "Model Health"]
)
# -------------------- VISUAL ANALYSIS --------------------
with visual_tab:
    chart_files = [
        ("football_field.png", "Valuation Range"),
        ("tornado_chart.png", "Driver Sensitivity"),
        ("montecarlo_histogram.png", "Monte Carlo Distribution"),
        ("wacc_tg_heatmap.png", "WACC × Terminal Growth Grid"),
        ("margin_driver_bars.png", "Margin Correlation"),
    ]
    cols = st.columns(2, gap="small")
    for i, (filename, title) in enumerate(chart_files):
        with cols[i % 2]:
            st.subheader(title)
            path = CHARTS_DIR / filename
            if path.exists():
                st.image(str(path), width="stretch")
            else:
                st.warning(
                    f"{filename} not found. "
                    "Run the Week 7 Day 1 chart script first."
                )
# -------------------- HISTORICAL EXPLORER --------------------
with history_tab:
    st.subheader("Historical Metric Explorer")
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    metric_columns = [col for col in numeric_columns if col != "year"]
    preferred_metrics = [
        "sales",
        "ebitda_margin",
        "roce",
        "cash_conversion_cycle",
        "debt_to_ebitda",
    ]
    defaults = [
        col for col in preferred_metrics
        if col in metric_columns
    ][:3] or metric_columns[:3]
    selected_metrics = st.multiselect(
        "Select metrics",
        metric_columns,
        default=defaults,
    )
    chart_mode = st.radio(
        "Chart scale",
        ("Normalized (First Observation = 100)", "Raw Values"),
        horizontal=True,
    )
    if selected_metrics:
        chart_data = df[["year", *selected_metrics]].set_index("year")
        if chart_mode.startswith("Normalized"):
            normalized = {}
            skipped = []
            for metric in selected_metrics:
                valid = chart_data[metric].dropna()
                first_value = valid.iloc[0] if not valid.empty else np.nan
                if (
                    pd.isna(first_value)
                    or not np.isfinite(first_value)
                    or first_value == 0
                ):
                    skipped.append(metric)
                else:
                    normalized[metric] = (
                        chart_data[metric] / first_value * 100
                    )
            if normalized:
                st.caption(
                    "Each metric starts at 100, making trends comparable "
                    "even when their original units differ."
                )
                st.line_chart(
                    pd.DataFrame(normalized),
                    width="stretch"
                )
            if skipped:
                st.warning(
                    "Could not normalize: "
                    + ", ".join(skipped)
                    + ". First valid value was zero or unavailable."
                )
        else:
            st.caption(
                "Raw mode uses original units; "
                "large-scale metrics may dominate the chart."
            )
            st.line_chart(
                chart_data,
                width="stretch"
            )
        st.subheader("Underlying Data")
        st.dataframe(
            df[["year", *selected_metrics]],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Select at least one metric to display the chart.")
    st.download_button(
        "Download Historical Dataset",
        data=csv_bytes(df),
        file_name="titan_historical_data.csv",
        mime="text/csv",
    )
# -------------------- MODEL HEALTH --------------------
with health_tab:
    st.subheader("Model Health & Data Validation")
    numeric_df = df.select_dtypes(include="number")
    infinity_count = int(
        ((~np.isfinite(numeric_df)) & numeric_df.notna())
        .sum()
        .sum()
    )
    checks = [
        ("Pipeline dataset loaded", not df.empty),
        ("DCF valuation file loaded", not dcf.empty),
        ("Driver ranking file loaded", not driver_ranking.empty),
        (
            "DCF output contains required columns",
            {"scenario", "value_per_share"}.issubset(dcf.columns),
        ),
        (
            "Driver ranking contains required columns",
            {"rank", "driver"}.issubset(driver_ranking.columns),
        ),
        ("No duplicate years", not df["year"].duplicated().any()),
        ("Years sorted correctly", df["year"].is_monotonic_increasing),
        ("No infinite numeric values", infinity_count == 0),
        ("Terminal Growth safely below WACC", valid_assumptions),
    ]
    if not live_results.empty:
        live_values = pd.to_numeric(
            live_results["value_per_share"],
            errors="coerce",
        )
        checks.extend([
            (
                "Live DCF outputs are finite",
                bool(np.isfinite(live_values).all())
            ),
            (
                "All live valuations are positive",
                bool((live_values > 0).all())
            ),
        ])
    passed = sum(bool(result) for _, result in checks)
    st.caption(
        f"Model health: {passed} of {len(checks)} checks passed"
    )
    st.progress(passed / len(checks))
    for name, result in checks:
        if result:
            st.success(f"✓ {name}")
        else:
            st.warning(f"⚠ {name}")
    missing_count = int(df.isna().sum().sum())
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Historical Years", len(df))
    h2.metric("Data Columns", len(df.columns))
    h3.metric("Missing Cells", missing_count)
    h4.metric("Infinite Values", infinity_count)
    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    if not missing.empty:
        st.info(
            "Missing values are not automatically errors. "
            "First-year growth and lag-based metrics "
            "may legitimately contain NaN."
        )
        missing_table = (
            missing
            .rename_axis("column")
            .reset_index(name="missing_values")
        )
        st.dataframe(
            missing_table,
            width="stretch",
            hide_index=True,
        )
# ---------------------------------------------------------------------
# COMMENTARY
# ---------------------------------------------------------------------
st.divider()
st.header("Analytical Commentary")
commentary_path = SCRIPT_DIR / "commentary.txt"
if not commentary_path.exists():
    commentary_path = (
        PROJECT_ROOT
        / "week07_visualization"
        / "commentary.txt"
    )
if commentary_path.exists():
    with st.expander(
        "View Generated Commentary",
        expanded=True
    ):
        st.markdown(
            commentary_path.read_text(
                encoding="utf-8"
            )
        )
else:
    st.warning(
        "commentary.txt not found. "
        "Run the Week 7 Day 2 commentary script first."
    )
# ---------------------------------------------------------------------
# MODEL NOTES + WEEK 8 PLACEHOLDER
# ---------------------------------------------------------------------
st.divider()
with st.expander("Model Notes"):
    st.markdown(
        """
        - WACC and forecast assumptions come from the Week 4 DCF preflight check.
        - Bear, Base and Bull values are recalculated with the actual DCF engine.
        - Historical normalized charts use the first valid observation as index 100.
        - Static sensitivity and Monte Carlo charts are generated by Week 7 Day 1.
        """
    )
st.header("Ask the Model")
st.info(
    "Coming in Week 8: a grounded Q&A layer using Titan's historical data, "
    "DCF outputs, sensitivity analysis and Monte Carlo results."
)
