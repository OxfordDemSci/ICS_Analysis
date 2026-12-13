"""Check the revised figures and dashboard links against the reassignment sheet."""
from collections import Counter
import csv
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image
import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "src/dashboard/www/public_html"
OUT = WEB / "revised-figures"
PAGES = {2: 13, 5: 29, 12: 67, 13: 72}


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def check_notices():
    seed = rows("src/dashboard/api/app/data/db-data/WEBSITE_TEXT.csv")
    assert len(seed) == 1 and seed == rows("src/dashboard/api/tests/test_data/WEBSITE_TEXT.csv")
    for field, fragment in [("about", "about"), ("all_topics_description", "all_topics")]:
        markup = (WEB / f"html/{fragment}.html").read_text(encoding="utf-8")
        assert markup.replace("\n", " ") == seed[0][field]
        html = BeautifulSoup(markup, "html.parser")
        report = html.find("a", href="./data/tBA_REF_ICS_report_final.pdf")
        notice = report.find_parent("p").find_next_sibling("p")
        assert notice.a["href"] == "./revised-figures/" and "146" in notice.text


def check_artwork():
    topics = rows("data/dashboard/topics.csv")
    cases = rows("data/manual/topic_lookup/topic_reassignment.csv")
    counts = Counter(row["final_topic"] for row in cases if row["REF impact case study identifier"])
    assert sum(counts.values()) == 4000 and len(counts) == len(topics) == 84
    html = BeautifulSoup((OUT / "index.html").read_text(encoding="utf-8"), "html.parser")
    with pdf.open(OUT / "revised-figures.pdf") as collection:
        assert len(collection) == len(PAGES)
        for index, (number, original) in enumerate(PAGES.items()):
            name = f"figure-{number}"
            section = html.find(id=name)
            assert section.h2.span.text == f"Figure {number}"
            assert section.a["href"] == f"../data/tBA_REF_ICS_report_final.pdf#page={original}"
            assert section.find("a", download=True)["href"] == name + ".pdf"
            assert f"Figure {number}." in collection[index].get_text()
            assert collection[index].get_links()[0]["uri"].endswith(f"#page={original}")
            with Image.open(OUT / section.img["src"]) as image:
                assert image.size == (int(section.img["width"]), int(section.img["height"]))
                image.verify()
            with pdf.open(OUT / (name + ".pdf")) as chart:
                assert len(chart) == 1 and chart.metadata["title"].startswith(f"Figure {number}.")
                page = chart[0]
                if number == 2:
                    assert all(t["topic_name"].strip() in page.get_text()
                               for t in topics if 68 <= int(t["topic_id"]) <= 73)
                else:
                    # Read the two columns of panel e from top to bottom.
                    names = page.get_text(clip=pdf.Rect(715, 239, 940, 628), sort=True)
                    labels = [line.strip() for line in names.splitlines() if line.strip()]
                    values = page.get_text(clip=pdf.Rect(600, 239, 715, 628), sort=True).split()
                    expected = {t["topic_name"].strip(): counts[t["topic_id"]] for t in topics
                                if int(t["group_id"]) == number - 3}
                    assert len(labels) == len(values) == len(expected)
                    assert dict(zip(labels, map(int, values))) == expected
                    assert str(sum(expected.values())) in section.p.text
            print(f"Figure {number} verified against the corrected labels. Original on page {original}.")


if __name__ == "__main__":
    check_notices()
    check_artwork()
