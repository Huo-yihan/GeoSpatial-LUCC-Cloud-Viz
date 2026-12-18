# Changelog (版本演进记录)

All notable changes to **GeoSpatial-LUCC-Cloud-Viz** are documented in this file.

## [v1.0.0] - 2026-12-18 — Initial Universal Open-Source Release

### Highlights
- **11 Universal LUCC, Publication Visualization & GEE Cloud Scripts**: Released Modules `01` (Land-Use Transition Matrices, Change Frequency & Academic Visualization, 6 scripts), `02` (Google Earth Engine Cloud Batch Exporters in JS & Python, 4 scripts), and `03` (Multi-Format Archive Flattening Utility, 1 script).
- **Zero-ArcGIS Open-Source Ready**: 10 out of 11 scripts run completely without ArcGIS (`lucc_tiled_pairwise_transition_csv.py` and `lucc_change_frequency_counter.py` now feature dual ArcPy + Rasterio engines; all Plotly/Seaborn/Matplotlib visualizers, GEE exporters, and archive utilities are 100% pure open-source).

### Generalization & Engineering Upgrades (v0.9 Legacy -> v1.0.0)
- **`01/lucc_tiled_pairwise_transition_csv.py`**: Added a pure-Python `rasterio` windowed tiling fallback alongside ArcPy, 64-bit integer key-packing acceleration, optional `CLASS_LABELS` mapping, and `EXCLUDE_CODES` background filtering.
- **`01/lucc_region_transition_and_heatmap.py`**: Built in preset dictionaries for `"CLCD"`, `"CNLUCC_L1"`, and `"GLC_FCS30D"` plus `CUSTOM_CLASS_DICT`, decoupled extraction and plotting stages (`RUN_STAGE`), and added bilingual (`PLOT_LANG = "ZH"` / `"EN"`) 600 DPI heatmap labels.
- **`01/lucc_change_frequency_counter.py`**: Merged Versions A and B behind `SAVE_PAIRWISE_BINARY_LAYERS`, removed hardcoded `MrainlandType_*` filename assumptions via regex year sorting, and added a pure-Python `rasterio` engine.
- **`01/plot_annual_sankey_plotly.py` & `plot_5yr_alluvial_sankey_plotly.py`**: Added optional pixel-to-$\text{km}^2$ area scaling (`PIXEL_AREA_KM2`), configurable multi-year window span (`WINDOW_SPAN_YEARS`), bilingual titles/tooltips, and automatic fallback palettes for custom land-cover classes.
- **`01/plot_rank_size_log_asymptote.py`**: Parameterized `VALUE_COLUMN`, `GROUP_COLUMN`, adaptive unified `Y_MAX` scaling across subplots, bilingual Head/Middle/Tail annotations, and CSV/Excel auto-loading.
- **`02/gee_terraclimate_batch_export.js` & `.py`**: Expanded official scale-factor dictionary to 12 TerraClimate variables, added smart `auto` annual aggregation (`sum` for precipitation/evapotranspiration/runoff vs. `mean` for temperature/radiation/PDSI), and added direct `BBOX_WGS84` coordinate-box support in Python so users do not even need to upload a shapefile to GEE.
- **`02/gee_cropland_mrainland_annual_export.js` & `.py`**: Generalized into a universal annual GEE `ImageCollection` exporter supporting both metadata year properties (`FILTER_MODE = "PROPERTY"`) and standard date ranges (`"DATE"`), plus configurable reducers (`max`, `mode`, `mean`, `first`).
- **`03/batch_unrar_auto_rename_merge.py`**: Extended from `.rar`-only to natively extract `.zip`, `.tar.gz`, `.tgz`, `.tar`, and `.rar` archives with optional extension filtering (`ONLY_EXTENSIONS`).
