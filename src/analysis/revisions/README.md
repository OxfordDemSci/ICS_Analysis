# Revised figures for The SHAPE of Research Impact

The [December 2026 correction](https://github.com/OxfordDemSci/ICS_Analysis/pull/78) changed six topic labels. The case identifiers and numeric topic assignments are unchanged. Of 4,000 cases, 146 had incorrect labels and 108 moved between Grand Impact Themes.

| Report figure | Page | Subject | Published cases | Revised cases |
| --- | ---: | --- | ---: | ---: |
| 2 | 13 | Topic distribution within each Unit of Assessment | 4,000 | 4,000 |
| 5 | 29 | Archaeology and Exhibits (History and Cultural Heritage in section 2.2) | 613 | 644 |
| 12 | 67 | Health and Wellbeing | 668 | 628 |
| 13 | 72 | Sustainability and Infrastructure | 365 | 374 |

Figure 2 preserves the printed order. Its key follows the logarithmic colour scale, white denotes zero and the Health bracket includes Neurodiversity. The other three figures each recompute all eight panels, including the research linked to each case. To isolate the topic correction, they use the report-era case data from commit `775a41d` with the corrected lookup. This preserves the country coding used for the original maps. Fisher–Jenks breaks reproduce all the original map intervals before the correction. Word clouds have a fixed random seed for each figure.

## Reproduction

Use a checkout with Git history, the corrected Git LFS archive at `data/final/enhanced_ref_data.zip`, and the analysis dependencies in `requirements.txt`. The revisions also use `mapclassify` and `PyMuPDF` (tested with 2.10.0 and 1.26.5 respectively). Install the Lato font for the published replacement layout. The theme figures require the original Dimensions workbook at `data/dimensions_returns/merged_dimensions.xlsx`, which is not distributed with the repository.

From the repository root, run the following commands in order.

```bash
python src/analysis/revisions/figure_2.py
python src/analysis/revisions/themes.py
python src/analysis/revisions/collection.py
```

The scripts write the [dashboard artwork and four-page PDF](../../dashboard/www/public_html/revised-figures/). The collection uses the captions and report page links from that directory’s `index.html`. To check the published assets and the notice without the Dimensions workbook, run `python src/analysis/revisions/check.py`.
