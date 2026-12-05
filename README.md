# PCL urban morphology data and cultural validation

This repository contains the PCL prototype features used for the study of urban morphological similarity, together with an external validation against WVS/EVS cultural distance.

## File classification

See [`FILE_CLASSIFICATION.md`](FILE_CLASSIFICATION.md) for a Chinese index that
classifies the repository's source code, raw and derived data, raster datasets,
result figures, documentation, archives, and temporary files without changing
the paths required by the analysis scripts.

## Data

The original archive is stored at `data/PCL.tar.gz` (18.9 MB). Extract it at the repository root before rerunning the validation:

```bash
tar -xzf data/PCL.tar.gz --strip-components=1
```

It contains three prototype resolutions (`K=200, 500, 1000`), city label rasters, representative image patches, and 128-dimensional prototype features for 130 cities.

## Cultural validation

See [`cultural_validation/README.md`](cultural_validation/README.md) for data sources, methodology, reproduction instructions, and interpretation limits. The main result is stable across all three prototype resolutions: larger independently measured WVS/EVS cultural distance is associated with lower satellite-derived Covered Index.

![CI versus WVS/EVS cultural distance](cultural_validation/output/ci_vs_cultural_distance_nature.png)

External source files are not redistributed in this repository. Download them from their original providers as documented before rerunning the script. Derived analysis tables and results are included under `cultural_validation/output/`.

## Historical connection validation

Aggregate results and code for the shared historical-regime layer are available in [`shared_regime_validation/`](shared_regime_validation/README.md). The restored historical input workbook and figure-level source tables are now provided in [`data/figure_source_data/`](data/figure_source_data/README.md).

Aggregate results, reproducible code, and a publication figure for the combined direct-tie layer are available in [`direct_tie_layer_validation/`](direct_tie_layer_validation/README.md). The corresponding historical workbook and reconstructed pair-level figure data are included in the source-data package linked above.

The geographic-distance baseline, including Spearman correlations and single-predictor QAP regression across all city pairs, is available in [`geographic_baseline_validation/`](geographic_baseline_validation/README.md).

## Figure source data

[Download and inspect the organized figure data](data/figure_source_data/README.md): per-panel Excel/CSV tables for 11 saved figures plus the script-defined four-panel figure, historical input workbooks, original figure previews, reproducible preparation code, and validation records. Start with the [figure index](data/figure_source_data/00_figure_data_index.xlsx).
