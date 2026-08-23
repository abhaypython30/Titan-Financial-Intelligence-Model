"""
Titan Company - Week 7 Day 2 - Commentary Generator (Advanced Rewrite)

This version deliberately showcases several intermediate/advanced Python
patterns worth learning, each explained inline:

  1. Enum          - a fixed, named set of choices (Scenario type)
  2. dataclass      - a clean way to define a structured data container
                      without writing __init__ by hand
  3. Type hints     - function signatures that state what goes in/out
  4. A real class    - CommentaryGenerator bundles related data + methods
                      together (this is what "OOP" actually looks like
                      in practice, not just theory)
  5. pathlib.Path   - the modern, more readable alternative to os.path
  6. Optional LLM   - graceful fallback pattern: tries a real API call
                      if a key is configured, falls back to rule-based
                      generation if not. This is the EXACT pattern
                      Week8's Q&A layer will build on.

Guaranteed to run correctly with ZERO external dependencies or API keys
- the LLM path is opt-in only, never required.
"""

from __future__ import annotations

import os
import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

# pathlib.Path instead of os.path - operators like `/` build paths
# naturally, and .exists() / .parent read more clearly than os.path calls.
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_TXT = SCRIPT_DIR / "commentary.txt"


# ---------------------------------------------------------------------------
# ENUM - a fixed, named set of valid values. Prevents typos like "Bull"
# vs "bull" vs "BULL" ever being silently treated as different things.
# ---------------------------------------------------------------------------
class Scenario(Enum):
    BEAR = "bear"
    BASE = "base"
    BULL = "bull"


# ---------------------------------------------------------------------------
# DATACLASS - a clean container for structured data. Python auto-generates
# __init__, __repr__, and equality comparison from the field list below -
# you'd otherwise write ~15 lines of boilerplate to get the same thing.
# ---------------------------------------------------------------------------
@dataclass
class Finding:
    """One discrete, sourced fact extracted from the project's CSVs."""
    label: str
    value: float
    unit: str = ""
    interpretation: Optional[str] = None

    def as_text(self) -> str:
        """Type hint '-> str' documents the return type for anyone reading this."""
        base = f"{self.label}: {self.value:,.2f}{self.unit}"
        if self.interpretation:
            base += f" — {self.interpretation}"
        return base


# ---------------------------------------------------------------------------
# THE CLASS - bundles the data (self.data_dir) with the methods that
# operate on it (the various *_finding methods). This is what a class
# actually buys you: related state and behavior kept together, instead
# of passing the same arguments into ten separate free functions.
# ---------------------------------------------------------------------------
class CommentaryGenerator:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.findings: list[Finding] = []

    def _safe_read(self, filename: str, required_columns: Optional[list[str]] = None) -> Optional[pd.DataFrame]:
        path = self.data_dir / filename
        if not path.exists():
            log.warning(f"{filename} not found — that section will be skipped.")
            return None
        df = pd.read_csv(path)
        if df.empty:
            log.warning(f"{filename} is empty — skipped.")
            return None
        if required_columns:
            missing = [c for c in required_columns if c not in df.columns]
            if missing:
                log.warning(f"{filename} missing columns {missing} — skipped.")
                return None
        return df

    def add_valuation_finding(self) -> None:
        dcf = self._safe_read("titan_dcf_valuation.csv", required_columns=["scenario", "value_per_share"])
        if dcf is None:
            return

        try:
            bear = dcf[dcf["scenario"] == Scenario.BEAR.value]["value_per_share"].iloc[0]
            base = dcf[dcf["scenario"] == Scenario.BASE.value]["value_per_share"].iloc[0]
            bull = dcf[dcf["scenario"] == Scenario.BULL.value]["value_per_share"].iloc[0]
        except IndexError:
            log.warning("A DCF scenario is missing — skipping valuation finding.")
            return

        if not (bear < base < bull):
            log.warning("Bear<Base<Bull ordering violated — skipping this finding "
                        "rather than reporting an untrustworthy number.")
            return

        spread = bull / bear
        interpretation = (
            "a notably tight range, reflecting a stable margin band"
            if spread < 3 else "a meaningfully wide range"
        )
        self.findings.append(Finding("Base case value/share", base, " Rs.", None))
        self.findings.append(Finding("Bear-to-Bull spread", spread, "x", interpretation))

    def add_driver_finding(self) -> None:
        driver = self._safe_read("titan_driver_ranking.csv",
                                  required_columns=["driver", "rank", "swing_as_pct_of_base_value"])
        if driver is None:
            return

        top = driver.sort_values("rank").iloc[0]
        # Use the capitalized display name (added in Week5 Day4's rewrite)
        # if present, falling back to the raw key for older CSV versions -
        # keeps this consistent with how the charts label the same driver.
        driver_label = top["driver_display"] if "driver_display" in driver.columns else top["driver"]
        self.findings.append(Finding(
            f"Top driver ({driver_label})",
            top["swing_as_pct_of_base_value"],
            "% of base value",
            "the single most consequential assumption to get right",
        ))

    def add_montecarlo_finding(self) -> None:
        mc = self._safe_read("titan_montecarlo_summary.csv",
                              required_columns=["median", "p5", "p95", "probability_negative_equity_pct"])
        if mc is None:
            return

        row = mc.iloc[0]
        prob_neg = row["probability_negative_equity_pct"]
        interpretation = (
            "a real, quantified downside risk" if prob_neg > 0
            else "no simulated downside to negative equity value"
        )
        self.findings.append(Finding("Monte Carlo median", row["median"], " Rs.", None))
        self.findings.append(Finding("Probability of negative equity", prob_neg, "%", interpretation))

    def generate_rule_based(self) -> str:
        """The guaranteed-to-work fallback path - pure string assembly, no API needed."""
        lines = ["TITAN COMPANY — COMMENTARY (rule-based)", "=" * 50, ""]
        for finding in self.findings:
            lines.append(finding.as_text())
        return "\n".join(lines)

    def generate_llm(self, api_key: str) -> Optional[str]:
        """
        Advanced path: real LLM call, using the SAME structured Finding
        objects as the rule-based path — the LLM only phrases facts
        already computed, never invents numbers. This grounding
        principle is exactly what Week8's Q&A layer will rely on.

        Returns None on any failure, so the caller can fall back cleanly.
        """
        try:
            import anthropic
        except ImportError:
            log.info("anthropic package not installed - skipping LLM path, "
                     "using rule-based fallback. (pip install anthropic to enable)")
            return None

        try:
            client = anthropic.Anthropic(api_key=api_key)
            facts = "\n".join(f.as_text() for f in self.findings)
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=400,
                messages=[{
                    "role": "user",
                    "content": (
                        "Write a short, professional 3-4 sentence financial "
                        "summary using ONLY these facts, without adding any "
                        "numbers not listed here:\n\n" + facts
                    ),
                }],
            )
            return response.content[0].text
        except Exception as e:
            log.warning(f"LLM call failed ({e}) - falling back to rule-based.")
            return None

    def generate(self) -> str:
        """
        Public entry point: tries the LLM path ONLY if an API key is
        configured via environment variable, otherwise uses the
        guaranteed rule-based path. This optional-feature pattern
        (check for a key, fall back gracefully) is worth internalizing -
        it's how most real AI features are built defensively.
        """
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            log.info("ANTHROPIC_API_KEY found - attempting real LLM commentary.")
            result = self.generate_llm(api_key)
            if result:
                return result
        log.info("Using rule-based commentary (no API key configured, or LLM call failed).")
        return self.generate_rule_based()


def main() -> None:
    generator = CommentaryGenerator(DATA_DIR)
    generator.add_valuation_finding()
    generator.add_driver_finding()
    generator.add_montecarlo_finding()

    text = generator.generate()

    OUTPUT_TXT.write_text(text, encoding="utf-8")
    log.info(f"Commentary saved to {OUTPUT_TXT}")
    print(text)


if __name__ == "__main__":
    main()