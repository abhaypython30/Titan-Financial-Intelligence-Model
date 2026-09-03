"""
Titan Company - Week 7 Day 1 - Core Visualizations (REVISED per code review)

"""

import os
import logging
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "charts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

log.info(f"PROJECT_ROOT resolved to: {os.path.abspath(PROJECT_ROOT)}")
log.info(f"DATA_DIR resolved to: {os.path.abspath(DATA_DIR)}")
if not os.path.isdir(DATA_DIR):
    log.warning(f"DATA_DIR does not exist - check your folder structure before proceeding.")

# --- Point 10: consistent formatting constants, used everywhere ---
NAVY = "#1a1a2e"
ACCENT = "#c0392b"
GREY = "#888888"
CURRENCY = "Rs."
DPI = 150
TITLE_FONT = {"fontsize": 12, "fontweight": "bold", "color": NAVY}
FIGSIZE_WIDE = (9, 4.5)
FIGSIZE_SQUARE = (7, 5.5)


# --- Point 2 & 5: validation helpers ---
def safe_read(filename, required_columns=None):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        log.warning(f"{filename} not found at {path} - skipping.")
        return None

    df = pd.read_csv(path)
    if df.empty:
        log.warning(f"{filename} is empty - skipping.")
        return None

    if required_columns:
        missing = [c for c in required_columns if c not in df.columns]
        if missing:
            log.warning(f"{filename} is missing required columns {missing} - skipping.")
            return None

    return df


def validate_scenario_ordering(bear, base, bull, label):
    """Point 9: financial sanity check before trusting data enough to plot."""
    if not (bear < base < bull):
        log.warning(f"{label}: Bear({bear:.2f}) < Base({base:.2f}) < Bull({bull:.2f}) "
                    f"ordering VIOLATED - do not trust this chart until investigated.")
        return False
    return True


def validate_percentile_ordering(p5, median, p95, label):
    if not (p5 < median < p95):
        log.warning(f"{label}: P5({p5:.2f}) < Median({median:.2f}) < P95({p95:.2f}) "
                    f"ordering VIOLATED - do not trust this chart until investigated.")
        return False
    return True


# ---------------------------------------------------------------------------
# 1. FOOTBALL FIELD - now only genuinely comparable OUTPUT distributions
# ---------------------------------------------------------------------------
def football_field_chart():
    dcf = safe_read("titan_dcf_valuation.csv", required_columns=["scenario", "value_per_share"])
    mc_summary = safe_read("titan_montecarlo_summary.csv",
                            required_columns=["p5", "p95", "median"])

    # Six explicit, individually labeled points - not two ambiguous
    # range-bars. Each row is one clearly named value, per review.
    points = []
    if dcf is not None:
        try:
            bear = dcf[dcf["scenario"] == "bear"]["value_per_share"].iloc[0]
            base = dcf[dcf["scenario"] == "base"]["value_per_share"].iloc[0]
            bull = dcf[dcf["scenario"] == "bull"]["value_per_share"].iloc[0]
            if validate_scenario_ordering(bear, base, bull, "DCF scenarios"):
                points.append(("DCF Bear", bear, NAVY))
                points.append(("DCF Base", base, ACCENT))
                points.append(("DCF Bull", bull, NAVY))
        except IndexError:
            log.warning("A DCF scenario is missing - skipping those points.")

    if mc_summary is not None:
        row = mc_summary.iloc[0]
        if validate_percentile_ordering(row["p5"], row["median"], row["p95"], "Monte Carlo"):
            points.append(("Monte Carlo P5", row["p5"], "#4a6fa5"))
            points.append(("Monte Carlo Median (P50)", row["median"], ACCENT))
            points.append(("Monte Carlo P95", row["p95"], "#4a6fa5"))

    if not points:
        log.warning("No valid data for football field chart - skipped entirely.")
        return

    fig, ax = plt.subplots(figsize=(9, 0.55 * len(points) + 1.5))
    labels = [p[0] for p in points]
    values = [p[1] for p in points]
    colors_list = [p[2] for p in points]

    ax.barh(labels, values, color=colors_list, height=0.55)
    for i, v in enumerate(values):
        ax.text(v, i, f" {CURRENCY}{v:,.0f}", va="center", fontsize=9, color=NAVY)

    ax.set_xlabel(f"Value per Share ({CURRENCY})")
    ax.set_title("Titan - Valuation Points, Clearly Separated (DCF vs Monte Carlo)", **TITLE_FONT)
    ax.axvline(0, color="black", linewidth=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "football_field.png"), dpi=DPI)
    plt.close()
    log.info("Saved football_field.png (6 explicit points)")


# ---------------------------------------------------------------------------
# 2. TORNADO - neutral title, highlights actual top driver only
# ---------------------------------------------------------------------------
def tornado_chart():
    ranking = safe_read("titan_driver_ranking.csv",
                         required_columns=["driver_display", "absolute_swing_rs",
                                           "direction_as_driver_increases", "perturbation_pp"])
    if ranking is None or ranking["absolute_swing_rs"].isna().any():
        log.warning("Driver ranking data missing/NaN, or uses the old schema "
                    "(re-run Week5 Day4 with the pp-based methodology first) "
                    "- skipping tornado chart.")
        return

    ranking = ranking.sort_values("absolute_swing_rs", ascending=True)
    top_driver = ranking["driver_display"].iloc[-1]
    pp = ranking["perturbation_pp"].iloc[0]

    fig, ax = plt.subplots(figsize=FIGSIZE_WIDE)
    colors_list = [ACCENT if d == top_driver else NAVY for d in ranking["driver_display"]]
    bars = ax.barh(ranking["driver_display"], ranking["absolute_swing_rs"], color=colors_list)

    for bar, (_, row) in zip(bars, ranking.iterrows()):
        # Direction shown as an explicit arrow, not left to the reader
        # to infer. Unambiguous Rs. figure leads; % is secondary, labeled.
        arrow = "^" if row["direction_as_driver_increases"] == "increases_value" else "v"
        label = (f"{CURRENCY}{row['absolute_swing_rs']:,.0f}/share swing "
                 f"({row['swing_as_pct_of_base_value']:.0f}% of base) {arrow}")
        ax.text(bar.get_width() + 15, bar.get_y() + bar.get_height() / 2,
                 label, va="center", fontsize=8.5, color=GREY)

    ax.set_xlabel(f"Value/Share Swing ({CURRENCY})")
    # Title now explicitly states the perturbation basis - no ambiguity
    # between relative % and percentage-point change.
    ax.set_title(f"Titan - Sensitivity to a +/-{pp:.2f} Percentage Point Move\n"
                 f"in Each Assumption (^ = driver up raises value, v = lowers it)",
                 fontsize=11, fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "tornado_chart.png"), dpi=DPI)
    plt.close()
    log.info(f"Saved tornado_chart.png (highlighted driver: {top_driver})")


# ---------------------------------------------------------------------------
# 3. MONTE CARLO HISTOGRAM
# ---------------------------------------------------------------------------
def montecarlo_histogram():
    results = safe_read("titan_montecarlo_results.csv", required_columns=["value_per_share"])
    mc_summary = safe_read("titan_montecarlo_summary.csv", required_columns=["p5", "median", "p95"])
    if results is None:
        return

    values = results["value_per_share"].dropna().values
    if len(values) == 0:
        log.warning("No valid (non-NaN) Monte Carlo values - skipping histogram.")
        return

    prob_negative = (values < 0).mean() * 100

    fig, ax = plt.subplots(figsize=FIGSIZE_WIDE)
    n, bins, patches = ax.hist(values, bins=40, color=NAVY, alpha=0.8, edgecolor="white")
    for patch, left_edge in zip(patches, bins[:-1]):
        if left_edge < 0:
            patch.set_facecolor(ACCENT)

    # Explicit P5 / Median (P50) / P95 lines - per review, these must be
    # labeled directly on the chart, not left implicit in the shape alone.
    if mc_summary is not None:
        row = mc_summary.iloc[0]
        y_max = ax.get_ylim()[1]
        for label, val, style in [
            ("P5", row["p5"], "--"),
            ("Median (P50)", row["median"], "-"),
            ("P95", row["p95"], "--"),
        ]:
            ax.axvline(val, color="black", linestyle=style, linewidth=1.2, alpha=0.7)
            ax.text(val, y_max * 0.95, f" {label}\n {CURRENCY}{val:,.0f}",
                     fontsize=7.5, color="black", ha="left" if val == row["p5"] else "center")

    # NOTE: a live current-market-price reference line would strengthen
    # this chart further (per review) - not added here since this
    # project has only pulled Titan's implied EV/EBITDA multiples, not
    # a directly sourced current share price. Add one if/when that
    # figure is fetched, using the same axvline pattern above.

    ax.axvline(0, color=ACCENT, linewidth=1.5, linestyle=":")
    ax.set_xlabel(f"Simulated Value per Share ({CURRENCY})")
    ax.set_ylabel("Number of Simulations")
    ax.set_title(f"Titan - Monte Carlo Distribution ({prob_negative:.1f}% Negative-Equity Outcomes)",
                 **TITLE_FONT)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "montecarlo_histogram.png"), dpi=DPI)
    plt.close()
    log.info("Saved montecarlo_histogram.png (P5/Median/P95 explicitly labeled)")


# ---------------------------------------------------------------------------
# 4. WACC x TG HEATMAP - dynamic text color, base-case cell marked
# ---------------------------------------------------------------------------
def wacc_tg_heatmap():
    grid = safe_read("titan_sensitivity_wacc_tg.csv", required_columns=["wacc"])
    if grid is None:
        return

    grid = grid.set_index("wacc")
    grid.columns = [c.replace("tg_", "") for c in grid.columns]
    matrix = grid.values.astype(float)

    if np.isnan(matrix).all():
        log.warning("WACC x TG grid is entirely NaN - skipping heatmap.")
        return

    valid_values = matrix[~np.isnan(matrix)]
    vmin, vmax = valid_values.min(), valid_values.max()
    midpoint = (vmin + vmax) / 2

    fig, ax = plt.subplots(figsize=FIGSIZE_SQUARE)
    im = ax.imshow(matrix, cmap="RdYlGn", aspect="auto")
    ax.set_xticks(range(len(grid.columns)))
    ax.set_xticklabels(grid.columns)
    ax.set_yticks(range(len(grid.index)))
    ax.set_yticklabels(grid.index)
    ax.set_xlabel("Terminal Growth (%)")
    ax.set_ylabel("WACC (%)")
    ax.set_title("Titan - Value/Share Across WACC x Terminal Growth", **TITLE_FONT)

    # Base-case cell: closest grid point to the actual locked WACC/TG
    assumptions = safe_read("titan_assumptions_derived.csv", required_columns=["wacc"])
    capex_dep = safe_read("titan_capex_dep_terminal.csv", required_columns=["terminal_growth_rate"])
    base_wacc_idx = base_tg_idx = None
    if assumptions is not None and capex_dep is not None:
        base_wacc = assumptions["wacc"].iloc[0]
        base_tg = capex_dep["terminal_growth_rate"].iloc[0]
        wacc_vals = [float(w) for w in grid.index]
        tg_vals = [float(t) for t in grid.columns]
        base_wacc_idx = min(range(len(wacc_vals)), key=lambda i: abs(wacc_vals[i] - base_wacc))
        base_tg_idx = min(range(len(tg_vals)), key=lambda i: abs(tg_vals[i] - base_tg))

    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            if np.isnan(val):
                continue
            # Point 6: dynamic text color based on where value sits
            # relative to the midpoint, not a hardcoded numeric range
            text_color = "black" if abs(val - midpoint) < (vmax - vmin) * 0.25 else "white"
            ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=8, color=text_color)

            if base_wacc_idx == i and base_tg_idx == j:
                rect = plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                       edgecolor="black", linewidth=2.5)
                ax.add_patch(rect)

    fig.colorbar(im, ax=ax, label=f"{CURRENCY} per share")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "wacc_tg_heatmap.png"), dpi=DPI)
    plt.close()
    log.info("Saved wacc_tg_heatmap.png" + (" (base case marked)" if base_wacc_idx is not None else ""))


# ---------------------------------------------------------------------------
# 5. MARGIN DRIVER BARS - "associated with", not "drives" (correlation != causation)
# ---------------------------------------------------------------------------
def margin_driver_bars():
    margin_drivers = safe_read("titan_margin_drivers.csv")
    if margin_drivers is None:
        return

    corr_cols = [c for c in margin_drivers.columns if c.startswith("corr_")]
    if not corr_cols:
        log.warning("No correlation columns found - skipping margin driver chart.")
        return

    row = margin_drivers.iloc[0]
    labels = [c.replace("corr_", "").replace("_", " ").title() for c in corr_cols]
    values = [row[c] for c in corr_cols]

    if any(pd.isna(v) for v in values):
        log.warning("Some correlation values are NaN - filtering before plotting.")
        pairs = [(l, v) for l, v in zip(labels, values) if pd.notna(v)]
        labels, values = zip(*pairs) if pairs else ([], [])
        if not labels:
            return

    sorted_pairs = sorted(zip(labels, values), key=lambda x: x[1])
    labels, values = zip(*sorted_pairs)
    strongest_idx = 0  # most negative, after ascending sort

    fig, ax = plt.subplots(figsize=(8, 4))
    colors_list = [ACCENT if i == strongest_idx else NAVY for i in range(len(values))]
    ax.barh(labels, values, color=colors_list)
    ax.axvline(0, color="black", linewidth=0.5)
    ax.set_xlabel("Correlation with EBITDA Margin Change")
    # Point 8: "associated with" - correlation is not causation
    ax.set_title("Titan - Cost Lines Most ASSOCIATED With Margin Change", **TITLE_FONT)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "margin_driver_bars.png"), dpi=DPI)
    plt.close()
    log.info("Saved margin_driver_bars.png")


def main():
    football_field_chart()
    tornado_chart()
    montecarlo_histogram()
    wacc_tg_heatmap()
    margin_driver_bars()
    log.info(f"All available charts saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()