"""
Titan Company - Week 7 Day 3 - Executive Summary PDF

Combines Day1's charts + Day2's commentary into one polished PDF.
LEARNING FOCUS: reportlab basics (Paragraph, Image, Spacer flowables) -
notice the pattern: build a list of "flowables" first, then call
doc.build() once at the end. This is reportlab's core mental model.
"""

import os
import logging
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = r"G:\Titan"
CHARTS_DIR = os.path.join(PROJECT_ROOT, "charts")  # UPDATED: charts now saved
                                                     # at project root, not
                                                     # inside week07_visualization
COMMENTARY_TXT = os.path.join(SCRIPT_DIR, "commentary.txt")
OUTPUT_PDF = os.path.join(SCRIPT_DIR, "Titan_Executive_Summary.pdf")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle', fontSize=18, fontName='Helvetica-Bold', spaceAfter=6))
styles.add(ParagraphStyle(name='SectionHeader', fontSize=12, fontName='Helvetica-Bold',
                           spaceBefore=14, spaceAfter=4, textColor=colors.HexColor("#1a1a2e")))
styles.add(ParagraphStyle(name='Body', fontSize=9.5, leading=14))


def read_commentary_sections():
    """Parses Day2's plain-text output back into a dict by section header."""
    if not os.path.exists(COMMENTARY_TXT):
        log.warning("commentary.txt not found - run Day2 first. Proceeding without text.")
        return {}

    sections = {}
    current_header = None
    with open(COMMENTARY_TXT, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("="):
                continue
            if line.isupper() and len(line.split()) <= 5:
                current_header = line
                sections[current_header] = ""
            elif current_header:
                sections[current_header] += line + " "
    return sections


def build_pdf():
    doc = SimpleDocTemplate(OUTPUT_PDF, pagesize=letter,
                             topMargin=0.6*inch, bottomMargin=0.6*inch,
                             leftMargin=0.65*inch, rightMargin=0.65*inch)

    story = []
    story.append(Paragraph("Titan Company Ltd - Executive Summary", styles['ReportTitle']))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#999999")))
    story.append(Spacer(1, 10))

    commentary = read_commentary_sections()

    # Chart + matching commentary, interleaved - not all charts dumped
    # first then all text after. This pairing is intentional: each
    # visual sits next to the text explaining it.
    chart_commentary_pairs = [
        ("football_field.png", "VALUATION SUMMARY"),
        ("tornado_chart.png", "KEY DRIVER"),
        ("montecarlo_histogram.png", "RISK PROFILE (MONTE CARLO)"),
        ("wacc_tg_heatmap.png", None),
        ("margin_driver_bars.png", "MARKET CONTEXT"),
    ]

    for chart_file, section_key in chart_commentary_pairs:
        chart_path = os.path.join(CHARTS_DIR, chart_file)
        if not os.path.exists(chart_path):
            log.warning(f"{chart_file} not found - run Day1 first. Skipping.")
            continue

        title = chart_file.replace(".png", "").replace("_", " ").title()
        story.append(Paragraph(title, styles['SectionHeader']))
        story.append(Image(chart_path, width=6*inch, height=3.2*inch))

        if section_key and section_key in commentary:
            story.append(Spacer(1, 4))
            story.append(Paragraph(commentary[section_key], styles['Body']))

        story.append(Spacer(1, 10))

    doc.build(story)
    log.info(f"Saved to {OUTPUT_PDF}")


if __name__ == "__main__":
    build_pdf()