# Source data for previously generated figures

This directory organizes Excel and CSV tables by figure panel. `Fig1.xlsx` was used only as a formatting reference; its data are not included.

- Complete plotting data for 11 saved figures, with their original PNG/PDF images.
- Source data for the additional script-defined `combined_external_validation_k1000` four-panel figure. Its original rendered image is not tracked in Git.
- Start with the [figure and data index](00_figure_data_index.xlsx). Sheets a/b/c/d correspond to the original figure panels; boxplots also have summary tables.
- [Validation results](validation_results.json) record workbook readback checks and comparisons against saved distances, historical group counts and statistics.

`input_workbooks/` contains the historical input workbook and the derived five-type interaction workbook. `source_tables/` retains saved analysis tables, and `plotting_code/` retains plotting scripts. The combined city-pair table includes K=200/500/1000, historical city names, countries, direct-tie labels and shared-regime labels.

## Validation

There are 130 cities and 8,385 unordered city pairs per K. Direct ties cover 1,848 pairs and shared regimes cover 1,880 pairs. The five interaction categories contain 1,814, 13, 23, 1,809 and 43 pairs respectively; categories can overlap. The diagnostic figure uses historical country labels, giving 182 same-country pairs, rather than the 180 pairs obtained from ISO labels.

Whiskers follow the original 5th/95th percentile rule. The K1000 cultural-distance figure uses 4,693 pairs. The original permutation function with 9,999 permutations and seed 20260803 gives Spearman rho=-0.4433247195366277 and two-sided P=0.0001. Other regression bar values and test results are taken from saved outputs; the underlying models were not all refitted.

## Rebuild

```bash
python3 -m venv .venv-source-data
.venv-source-data/bin/pip install -r data/figure_source_data/requirements.txt
PCL_OUTPUT=/tmp/pcl-figure-source-rebuilt .venv-source-data/bin/python data/figure_source_data/organize_complete_figures.py
```

The script prefers bundled input tables and code. It writes a new output directory and ZIP archive without overwriting the input workbook. The included PNG/PDF files are copies of existing figures; rebuilding the tables does not rerun every plotting script.

## English translation and provenance

File names, sheet names, titles, notes and the 12 Chinese definition strings in the historical input workbook have been translated into English. Numerical cells, formulas, city names and group labels are unchanged. The original downloaded workbook remains available in the previous Git commit; its bytes are not identical to the translated workbook.

Original downloaded workbook SHA-256: `26a8b12787646e5a7dbfe0597e711f5bc23ea77171ee1ab3ac1b414104fbffba`.

English workbook SHA-256: `a75f7c4708b1b53dafe261ddbad7cf6d52cad43b16c3abb84c8982eb724c9745`.

See [translation validation](english_translation_validation.json) for per-workbook hashes and numerical/formula preservation checks.
