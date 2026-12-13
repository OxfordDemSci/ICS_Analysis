"""Regenerate the revised Grand Impact Theme figures from the project root.

Run python src/analysis/revisions/themes.py in a checkout with Git history,
mapclassify and the original data/dimensions_returns/merged_dimensions.xlsx
workbook used by make_all_analysis.py. The workbook is not redistributed.
"""
import os
from io import BytesIO
from pathlib import Path
import subprocess
import sys

import matplotlib as mpl
import pandas as pd

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator

ANALYSIS = Path(__file__).resolve().parents[1]
ROOT = ANALYSIS.parents[1]
OUTPUT = ROOT / "src/dashboard/www/public_html/revised-figures"
sys.path.insert(0, str(ANALYSIS))
from helpers import cluster_by_cluster as charts

KEY = "REF impact case study identifier"
UOA = "Unit of assessment number"
REPORT_DATA = "775a41d8211ecc4559b4def06fe6f0a3bd14d507:data/final/enhanced_ref_data.zip"
# Theme ID, figure number in the published report, caption and corrected case total.
THEMES = {
    2: (5, "Archaeology and Exhibits", 644),
    9: (12, "Health and Wellbeing", 628),
    10: (13, "Sustainability and Infrastructure", 374),
}
# Panel h originally ordered fields by iterating over a Python set. Preserve
# each published layout, starting at three o'clock and moving anticlockwise.
FIELDS = {
    2: "Earth Tourism Chem Physics Environmental Urban Engineering Religion IT "
       "Language Education Biology Society Economics Agriculture Psychology "
       "Biomedical Creative Mathematics Health Law History",
    9: "Education Creative Economics History Environmental Biology Biomedical "
       "Earth Engineering Society Language Chem IT Health Agriculture Physics "
       "Psychology Urban Religion Mathematics Tourism Law",
    10: "Education Creative Environmental Economics History Biology Biomedical "
        "Earth Engineering Society Language Chem IT Physics Health Agriculture "
        "Psychology Urban Religion Mathematics Tourism Law",
}


def load_data():
    # Keep the report's beneficiary coding, which changed after the figure
    # artwork was prepared. The case IDs and numerical topic IDs are unchanged.
    archive = subprocess.check_output(["git", "show", REPORT_DATA], cwd=ROOT)
    cases = pd.read_csv(BytesIO(archive), compression="zip", usecols=[
        KEY, UOA, "Main panel", "funders_extracted", "countries_extracted", "topic_id",
    ]).dropna(subset=["topic_id"])
    lookup = pd.read_csv(ROOT / "data/manual/topic_lookup/topic_lookup.csv",
                         encoding="cp1252", usecols=["topic_id", "cluster_id", "topic_name_short"])
    cases = cases.merge(lookup, how="left", on="topic_id", validate="m:1")
    if len(cases) != 4000 or cases[["cluster_id", "topic_name_short"]].isna().any().any():
        raise ValueError("Expected all 4,000 case studies to have a topic and theme")
    papers = pd.read_excel(ROOT / "data/dimensions_returns/merged_dimensions.xlsx",
                           usecols=["Key", "id", "authors", "category_for", "concepts", "date_normal"])
    papers = papers.merge(cases[[KEY, UOA, "Main panel", "cluster_id"]],
                          left_on="Key", right_on=KEY, validate="m:1")
    return cases, papers


def draw_theme(theme, cases, papers):
    number, caption, total = THEMES[theme]
    if len(cases) != total:
        raise ValueError(f"Incorrect theme allocation for Figure {number}")
    fields, _ = charts.make_and_clean_for(papers)
    order = FIELDS[theme].split()
    if set(fields.index) != set(order):
        raise ValueError(f"Unexpected fields of research for Figure {number}")
    authors = charts.make_author_level(papers)

    # Keep the eight panels of the printed artwork in the same positions.
    # Place the axes in points so both export formats have the same layout.
    width, height = 940, 1120
    fig = plt.figure(figsize=(width / 72, height / 72))

    def panel(left, top, w, h, **kwargs):
        return fig.add_axes([left / width, 1 - (top + h) / height,
                             w / width, h / height], **kwargs)

    distribution = charts.make_uoa_ax(cases, panel(60, 34, 262, 297), "a.")
    distribution.yaxis.set_major_locator(MultipleLocator(5))
    charts.make_wc_ax(papers, panel(364, 34, 206, 330), "b.", random_state=number)
    charts.make_ts_ax(papers, panel(604, 34, 172, 130), "c.")
    # Fisher-Jenks gives deterministic natural breaks, matching all five
    # published intervals in each figure before applying the correction.
    charts.make_geo_ax(cases, panel(60, 402, 550, 240), "d.", scheme="FisherJenks")
    charts.make_topic_value_counts(cases, panel(649, 234, 64, 397), "e.")
    charts.make_funder_ax(cases, authors, panel(60, 674, 347, 405), theme, "f.", "g.")
    circle = panel(479, 720, 329, 329, polar=True)
    charts.make_inter_ax(fields.loc[order, order], circle, "")
    circle.set_title("h.", loc="left", x=-0.05, y=1.025, fontsize=18, fontweight="bold")

    title = f"Figure {number}. Main characteristics for Grand Impact Theme {theme}: {caption} (revised)"
    stem = OUTPUT / f"figure-{number}"
    fig.savefig(stem.with_suffix(".pdf"), dpi=220, metadata={"Title": title, "CreationDate": None})
    fig.savefig(stem.with_suffix(".png"), dpi=160, metadata={"Title": title})
    plt.close(fig)
    print(f"Figure {number} — {len(cases)} case studies, {len(papers)} research outputs")


def main():
    # The original plotting helpers resolve their asset paths from src/analysis.
    os.chdir(ANALYSIS)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    mpl.rcParams.update({"font.family": ["Lato", "DejaVu Sans"], "font.weight": "normal",
                         "axes.labelweight": "normal", "pdf.fonttype": 42})
    cases, papers = load_data()
    for theme in THEMES:
        draw_theme(theme, cases.loc[cases.cluster_id == theme].copy(),
                   papers.loc[papers.cluster_id == theme].copy())


if __name__ == "__main__":
    main()
