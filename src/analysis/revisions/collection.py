"""Create the printable set from the four vector PDFs and the dashboard captions."""
from pathlib import Path

from bs4 import BeautifulSoup
import pymupdf as pdf

DIRECTORY = Path(__file__).resolve().parents[3] / "src/dashboard/www/public_html/revised-figures"
TITLE = "The SHAPE of Research Impact"
NAVY = (0, 33 / 255, 71 / 255)
BLUE = (24 / 255, 84 / 255, 135 / 255)


def make_collection():
    html = BeautifulSoup((DIRECTORY / "index.html").read_text(encoding="utf-8"), "html.parser")
    with pdf.open() as document:
        toc = []
        for section in html.select("section"):
            page = document.new_page(width=595, height=842)
            page.insert_text((30, 35), TITLE, fontname="hebo", fontsize=11, color=NAVY)
            page.insert_textbox((320, 25, 565, 42), "Revised figures   /   December 2026",
                                fontsize=10, color=BLUE, align=pdf.TEXT_ALIGN_RIGHT)
            page.draw_line((30, 48), (565, 48), color=NAVY, width=1.3)

            label, title = section.h2.stripped_strings
            heading = f"{label}. {title}"
            if pdf.get_text_length(heading, fontname="hebo", fontsize=16) > 535:
                raise ValueError(f"Heading does not fit for {label}")
            page.insert_text((30, 76), heading, fontname="hebo", fontsize=16, color=NAVY)
            caption = " ".join(section.p.get_text().split())
            space = page.insert_textbox((30, 88, 565, 137), caption, fontsize=10.5,
                                        color=NAVY, lineheight=1.33)
            if space < 0:
                raise ValueError(f"Caption does not fit for {label}")
            with pdf.open(DIRECTORY / (section["id"] + ".pdf")) as chart:
                page.show_pdf_page(pdf.Rect(30, 142, 565, 790), chart, 0)

            page.draw_line((30, 801), (565, 801), color=BLUE, width=0.5)
            page.insert_text((30, 818), "Topic labels corrected for 146 of 4,000 impact case studies.",
                             fontsize=9, color=NAVY)
            page.insert_textbox((410, 808, 565, 826), section.a.get_text(), fontsize=9,
                                color=BLUE, align=pdf.TEXT_ALIGN_RIGHT)
            page.insert_link({"kind": pdf.LINK_URI, "from": pdf.Rect(475, 804, 565, 826),
                              "uri": "https://shape-impact.co.uk/" + section.a["href"].removeprefix("../")})
            toc.append([1, heading, len(document)])
        document.set_metadata({"title": f"{TITLE} | Revised figures, December 2026"})
        document.set_toc(toc)
        document.save(DIRECTORY / "revised-figures.pdf", garbage=4, deflate=True, no_new_id=True)


if __name__ == "__main__":
    make_collection()
