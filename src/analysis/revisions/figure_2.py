"""Rebuild Figure 2 on page 13 of The SHAPE of Research Impact."""

from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import PathPatch
from matplotlib.path import Path as PlotPath

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "src/dashboard/www/public_html/revised-figures"
CASE = "REF impact case study identifier"
UOA = "Unit of assessment number"

# Keep the published row order. Sorting by theme alone gives a different order
# across pandas versions. These IDs are from the corrected topic lookup.
TOPICS = [
    3, 66, 80, 57, 46, 20, 76, 60, 36,
    23, 31, 30, 27, 68, 75, 77, 35, 12, 11, 10, 59,
    50, 9, 7, 52, 29,
    22, 56, 65, 2,
    25, 16, 13,
    39, 48, 79, 1,
    18, 15, 58, 81, 54, 4, 42,
    64, 78, 63, 84, 21, 45, 14, 17, 43, 19, 83, 28, 24, 38, 37,
    69, 70, 49, 73, 6, 71, 67, 0, 32, 44, 53, 47, 40, 55, 34,
    74, 41, 72, 62, 8, 51, 5, 82, 61, 26,
]


def read_data():
    lookup = pd.read_csv(ROOT / "data/manual/topic_lookup/topic_lookup.csv",
                         encoding="cp1252", index_col="topic_id").loc[TOPICS]
    cases = pd.read_csv(ROOT / "data/final/enhanced_ref_data.zip",
                        usecols=[CASE, UOA, "topic_id", "cluster_id", "topic_name_short"])
    cases = cases.dropna(subset=["topic_id"]).astype({"topic_id": int, UOA: int})
    if len(cases) != 4000 or cases[CASE].nunique() != 4000:
        raise ValueError("Expected 4,000 distinct case studies with a final topic")
    for field in ("topic_name_short", "cluster_id"):
        if not cases[field].eq(cases.topic_id.map(lookup[field])).all():
            raise ValueError(f"Enhanced data and lookup disagree on {field}")

    counts = pd.crosstab(cases.topic_id, cases[UOA]).loc[TOPICS]
    if list(counts.columns) != [4, *range(13, 35)] or counts.values.sum() != 4000:
        raise ValueError("Unexpected topic or Unit of Assessment coverage")
    corrected = counts.loc[range(68, 74)].sum(axis=1).tolist()
    if corrected != [48, 19, 19, 17, 26, 17] or not lookup.cluster_id.is_monotonic_increasing:
        raise ValueError("Expected the corrected topic lookup")
    return counts.div(counts.sum(axis=0), axis="columns"), lookup


def brace(ax, start, end, *, vertical=False):
    """Draw the grouping braces in heatmap coordinates."""
    mid = (start + end) / 2
    radius = min((end - start) / 4, 0.6 if vertical else 0.35)
    points = [(start, 0), (start + radius, 0), (start, 0.5), (start + radius, 0.5),
              (mid - radius, 0.5), (mid, 0.5), (mid - radius / 2, 0.8), (mid, 1),
              (mid + radius / 2, 0.8), (mid, 0.5), (mid + radius, 0.5),
              (end - radius, 0.5), (end, 0.5), (end - radius, 0), (end, 0)]
    if vertical:
        points = [(23.4 + y * 0.85, x) for x, y in points]
    else:
        points = [(x, -3.4 - y * 1.6) for x, y in points]
    cubic = [PlotPath.CURVE4] * 3
    path = PlotPath(points, [PlotPath.MOVETO, *cubic, PlotPath.LINETO, *cubic,
                             *cubic, PlotPath.LINETO, *cubic])
    ax.add_patch(PathPatch(path, fill=False, linewidth=1, clip_on=False))


def make_figure(frequency, lookup):
    fig = Figure(figsize=(18, 20))
    ax = fig.add_axes([0.18, 0.075, 0.67, 0.85])
    # The report draws the cell colours on a log scale. Use the same mapping
    # for the legend, reserving white for zero rather than the smallest count.
    cmap = mpl.colors.LinearSegmentedColormap.from_list(
        "topics", [(0, "#e9ecf3"), (0.08, "#e1e4ed"), (0.5, "#41558c"), (1, "#e89818")]
    )
    cmap.set_bad("white")
    mesh = ax.pcolormesh(np.ma.masked_equal(frequency.values, 0), cmap=cmap,
                         norm=mpl.colors.LogNorm(), linewidth=0.5, edgecolors="white")
    ax.set(xlim=(0, frequency.shape[1]), ylim=(frequency.shape[0], 0))
    ax.set_xticks(np.arange(frequency.shape[1]) + 0.5, labels=frequency.columns)
    # These two short names and the Business theme follow the printed wording.
    labels = lookup.topic_name_short.str.strip().copy()
    labels.loc[30] = "Arts and Engagement"
    labels.loc[45] = "Internatl. Rights & Justice"
    ax.set_yticks(np.arange(frequency.shape[0]) + 0.5, labels=labels)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.set_xlabel("Unit of Assessment", fontsize=17, labelpad=4)
    ax.tick_params(right=True, labelsize=13)
    for spine in ax.spines.values():
        spine.set_position(("outward", 4))
    for start, end, name in [(0, 1, "UoA 4"), (1, 13, "Panel C"), (13, 23, "Panel D")]:
        brace(ax, start + 0.08, end - 0.08)
        ax.text((start + end) / 2, -5.6, name, ha="center", va="bottom", fontsize=21)
    start = 0
    for number, group in lookup.groupby("cluster_id"):
        end = start + len(group)
        name = "Business" if number == 4 else group.cluster_name_short.iloc[0]
        brace(ax, start + 0.35, end - 0.35, vertical=True)
        ax.text(24.5, (start + end) / 2, f"{number}. {name}", va="center", fontsize=16)
        start = end

    key = fig.colorbar(mesh, cax=fig.add_axes([0.18, 0.04, 0.67, 0.013]),
                       orientation="horizontal")
    ticks = [0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8]
    key.set_ticks(ticks, labels=[str(t) for t in ticks])
    key.minorticks_off()
    key.ax.tick_params(labelsize=14)
    key.ax.set_title("Relative frequency (logarithmic scale)     White cells indicate no cases",
                     fontsize=17, pad=7)
    return fig


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"font.family": ["Lato", "DejaVu Sans"], "pdf.fonttype": 42}):
        chart = make_figure(*read_data())
        title = "Figure 2. Relative frequency of final topic allocation across UoAs, topics and Grand Impact Themes"
        chart.savefig(OUTPUT / "figure-2.pdf", bbox_inches="tight",
                      metadata={"Title": title, "CreationDate": None})
        chart.savefig(OUTPUT / "figure-2.png", dpi=130, bbox_inches="tight",
                      metadata={"Title": title})
