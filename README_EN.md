<div align="center">

# 📊 GeoSpatial-LUCC-Cloud-Viz

**🌐 Language / 语言切换**: [**简体中文 (`README.md`)**](./README.md) | **English**

**Memory-safe large-scale LUCC transition matrices, 600 DPI journal heatmaps, interactive Sankey/Alluvial trajectories, Rank-Size regressions & zero-click GEE cloud exporters.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-1e3a5f?logo=python&logoColor=white)](https://www.python.org/)
[![No ArcGIS Needed](https://img.shields.io/badge/10%2F11_Scripts-100%25_Pure_Open_Source_(No_ArcGIS)-0f766e)]()
[![Visualization](https://img.shields.io/badge/Plots-600_DPI_Seaborn_%7C_Interactive_Plotly_%7C_Zipf_OLS-0284c7)]()
[![Google Earth Engine](https://img.shields.io/badge/Cloud-GEE_JS_%26_Zero--Click_Python_API-d97706?logo=googleearth&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

[Why This Toolkit?](#-why-this-toolkit) •
[3-Minute Quick Start (No ArcGIS Needed)](#-3-minute-quick-start-no-arcgis-needed) •
[Task-to-Script Finder](#-task-to-script-finder) •
[11 Scripts Guide (Examples & Usage)](#-all-11-scripts-real-world-examples--usage) •
[Beginner FAQ](#-beginner-faq--troubleshooting)

</div>

---

## 💡 Why This Toolkit?

Researchers working on Land-Use and Land-Cover Change (LUCC), urban economics, ecological restoration, and climate impacts routinely hit three bottlenecks:
1. **`MemoryError` Crashes on 30m National Rasters**: Loading two billion-pixel 30m land-cover rasters into RAM at once crashes standard Python and desktop GIS tools;
2. **Tedious Journal Figure Formatting**: Unchanged diagonal cells dominate raw transition heatmaps (washing out off-diagonal conversions), while coding multi-period Alluvial trajectories or Zipf Rank-Size regressions with Head/Middle/Tail asymptotes from scratch takes days;
3. **Clicking `RUN` 400 Times in Google Earth Engine**: Exporting 35 years or 420 months of climate rasters in the GEE web editor normally forces you to click `RUN` manually on every single task.

**`GeoSpatial-LUCC-Cloud-Viz` solves all three in clean, top-configured scripts**:
- **10 of 11 Scripts Run 100% Without ArcGIS**: Built on `2048×2048` windowed tile streaming (`rasterio` + `arcpy` dual-engine), processing massive 30m transition matrices and 30-year change-frequency maps effortlessly on a standard laptop;
- **Publication-Ready Bilingual Figures (`PLOT_LANG = "EN"` / `"ZH"`)**: Ships with built-in class dictionaries for **CLCD**, **CNLUCC**, and **GLC_FCS30D**, 95th-percentile color stretching on 600 DPI heatmaps, $\text{km}^2$ area conversion on interactive Plotly Sankey/Alluvial charts, and 600 DPI journal-styled Rank-Size log-log plots;
- **Zero-Click GEE Python Batch Submitter**: Includes both Browser `.js` scripts and Python `.py` auto-submitters—supporting direct `[west, south, east, north]` bounding boxes so you don't even have to upload a shapefile to GEE.

---

## 🚀 3-Minute Quick Start (No ArcGIS Needed)

### Step 1: Set Up the Pure Open-Source Environment

Run two commands in Anaconda / Miniconda to install everything needed for tiled raster matrices, plotting, and GEE cloud exports:

```bash
conda create -n lucc_viz python=3.10 numpy pandas scipy matplotlib seaborn plotly openpyxl rasterio geopandas earthengine-api -c conda-forge -y
conda activate lucc_viz
```

### Step 2: Organize Your Local `data/` Folder

Unzip this repository and drop your inputs into `data/input/` (protected by `.gitignore` so large files are never pushed to GitHub):

```text
GeoSpatial-LUCC-Cloud-Viz/
├── data/
│   ├── input/                         👈 Put multi-year land-cover .tif files, city .xlsx tables, or .zip/.rar archives here
│   └── output/                        👈 Auto-created: transition CSVs, 600 DPI PNGs, and interactive HTML Sankeys appear here!
├── 01_lucc_transition_and_plotting/   # Transition matrices, change frequency, 600 DPI heatmaps, Sankey/Alluvial & Rank-Size (6 scripts)
├── 02_gee_cloud_exporters/            # GEE TerraClimate & 30m annual ImageCollection exporters (2 JS + 2 Python scripts)
└── 03_archive_batch_utilities/        # Multi-archive (.zip/.rar/.tar.gz) flattening & collision-safe merger (1 script)
```

### Step 3: Edit Only the Top Configuration Block & Run!

Open any script, adjust 3–5 constants at the very top (e.g., set `PLOT_LANG = "EN"` for English journal figures), and execute:

```bash
python 01_lucc_transition_and_plotting/lucc_tiled_pairwise_transition_csv.py
python 01_lucc_transition_and_plotting/plot_annual_sankey_plotly.py
python 01_lucc_transition_and_plotting/plot_5yr_alluvial_sankey_plotly.py
```

---

## 🧭 Task-to-Script Finder

| What Do I Want to Compute or Visualize? | Script to Run | Module | Needs ArcGIS? |
| :--- | :--- | :---: | :---: |
| Compute **pairwise annual transition matrix CSVs** on huge 30m rasters without running out of RAM | `lucc_tiled_pairwise_transition_csv.py` | `01` | **No** (Dual-Engine) |
| Extract transitions across multiple provinces/countries + plot **600 DPI heatmaps & summary Excel** | `lucc_region_transition_and_heatmap.py` | `01` | Stage 1 only; Plot No |
| Count **how many times each pixel changed land-cover class** over 30+ years (`0` to `N-1` map) | `lucc_change_frequency_counter.py` | `01` | **No** (Dual-Engine) |
| Plot **pure-conversion interactive Sankey diagrams** (diagonal removed, blue-to-red flow gradient) | `plot_annual_sankey_plotly.py` | `01` | **No** |
| Chain 5 (or $N$) consecutive years into a **multi-step Alluvial trajectory diagram** (`2015→...→2020`) | `plot_5yr_alluvial_sankey_plotly.py` | `01` | **No** |
| Fit **Rank-Size (Zipf's Law) log-log OLS** with Head/Middle/Tail tertile dashed asymptotes (600 DPI) | `plot_rank_size_log_asymptote.py` | `01` | **No** |
| Export 12 global **TerraClimate** variables (annual sum/mean or monthly) in GEE Browser Editor | `gee_terraclimate_batch_export.js` | `02` | **No** |
| **Auto-submit 35–400+ TerraClimate GEE Drive tasks in 3 seconds** via Python (no manual clicking!) | `gee_terraclimate_batch_export.py` | `02` | **No** |
| Export any 30m annual GEE `ImageCollection` band-by-band to Google Drive (Browser JS & Python API) | `gee_cropland_mrainland_annual_export.js` / `.py` | `02` | **No** |
| Flatten dozens of nested `.zip` / `.rar` / `.tar.gz` data archives into one folder without overwriting | `batch_unrar_auto_rename_merge.py` | `03` | **No** |

---

## 📖 All 11 Scripts: Real-World Examples & Usage

### 🎨 Module 01: LUCC Transition Matrices & Academic Visualization (`01_lucc_transition_and_plotting/`)

1. **`lucc_tiled_pairwise_transition_csv.py`** — *Memory-Safe Tiled Land-Cover Transition Matrix Calculator*
   - **Example**: Compute annual 30m CLCD transition matrices (`1990–2022`) across the Yellow River Basin on a 16GB laptop.
   - **Usage**: Set `TIF_DIR`, optional `MASK_SHP_PATH` (`None` for full extent), `OUT_CSV_DIR`, and optional `CLASS_LABELS` dict. Automatically uses `ArcPy` or pure-Python `Rasterio`. Outputs `Transition_YYYY_to_YYYY.csv`.

2. **`lucc_region_transition_and_heatmap.py`** — *Multi-Region Transition Extractor, 600 DPI Heatmap & Excel Pipeline*
   - **Example**: Compare decadal land-cover transitions (`1990–2000`, `2000–2010`, `2010–2020`) across 5 Central Asian countries or 31 provinces, generating 95th-percentile contrast-stretched 600 DPI heatmaps and a master Excel workbook.
   - **Usage**: Pick `CLASS_SCHEME` (`"CLCD"`, `"CNLUCC_L1"`, `"GLC_FCS30D"`, or `"CUSTOM"`), set `PLOT_LANG = "EN"` (or `"ZH"`), and choose `RUN_STAGE` (`"BOTH"`, `"EXTRACT_ONLY"`, or `"PLOT_ONLY"`).

3. **`lucc_change_frequency_counter.py`** — *Multi-Decade Pixel-Level Change Frequency Hotspot Counter*
   - **Example**: Map agro-pastoral ecotone instability by counting how many times each pixel switched land-cover class between 1990 and 2022 (`0` = stable, `5` = changed 5 times).
   - **Usage**: Set `INPUT_TIF_FOLDER` and `OUTPUT_TOTAL_COUNT_TIF`. Set `SAVE_PAIRWISE_BINARY_LAYERS = True` to also save intermediate `Change_Y1_Y2.tif` (`0/1`) rasters. Runs on either `ArcPy` or `Rasterio`.

4. **`plot_annual_sankey_plotly.py`** — *Pure-Conversion Interactive Sankey Diagram Generator*
   - **Example**: Visualize exact off-diagonal land conversions (e.g., how much lost cropland became urban impervious surface vs. forest) with blue-to-red magnitude gradients.
   - **Usage**: Point `CSV_INPUT_DIR` to your `Transition_*_to_*.csv` folder. Set `PIXEL_AREA_KM2 = 0.0009` (for 30m pixels) to automatically report flows in $\text{km}^2$, and set `PLOT_LANG = "EN"`.

5. **`plot_5yr_alluvial_sankey_plotly.py`** — *Multi-Step Consecutive-Year Alluvial Trajectory Plotter*
   - **Example**: Chain 5 consecutive annual transition matrices (`2015→2016→2017→2018→2019→2020`) into a 6-column Alluvial diagram with ecological class colors that deepen over time.
   - **Usage**: Set `START_YEARS = [2000, 2005, 2010, 2015]`, `WINDOW_SPAN_YEARS = 5`, and `PLOT_LANG = "EN"`.

6. **`plot_rank_size_log_asymptote.py`** — *Journal-Style Rank-Size (Zipf's Law) Log-Log Regression Plotter*
   - **Example**: Test city-size distribution across urban GDP, population, or nighttime lights for the whole country and regional subgroups (East / Central / West), complete with OLS equation, $R^2$, and Head / Middle / Tail tertile dashed arrows.
   - **Usage**: Set `INPUT_TABLE_PATH` (`.xlsx` or `.csv`), `VALUE_COLUMN = "GDP"`, optional `GROUP_COLUMN = "Region"`, and `PLOT_LANG = "EN"`. Automatically locks a unified Y-axis ceiling across regional subplots for clean side-by-side multi-panel figures.

---

### ☁️ Module 02: Google Earth Engine Cloud Exporters (`02_gee_cloud_exporters/`)

7. & 8. **`gee_terraclimate_batch_export.js` & `.py`** — *TerraClimate 12-Variable Global Climate Exporter (JS & Zero-Click Python)*
   - **Example**: Export 1990–2023 annual total precipitation (`pr`), potential evapotranspiration (`pet`), mean max/min temperature (`tmmx`/`tmmn`), solar radiation (`srad`), or PDSI drought index directly to Google Drive in physical units.
   - **Usage**: In the Python version, authenticate once (`earthengine authenticate`), set `GEE_PROJECT_ID`, provide either `BBOX_WGS84 = [west, south, east, north]` or `ROI_ASSET_ID`, and run—all tasks start automatically in the cloud!

9. & 10. **`gee_cropland_mrainland_annual_export.js` & `.py`** — *Universal Annual GEE `ImageCollection` Band-by-Band Exporter*
   - **Example**: Export annual 30m land-cover, cropland, or surface-water `ImageCollection` assets from GEE to Drive, supporting both integer year properties (`FILTER_MODE = "PROPERTY"`) and standard dates (`"DATE"`).
   - **Usage**: Set `COLLECTION_ID`, `BBOX_WGS84` / `ROI_ASSET_ID`, `COMPOSITE_MODE` (`"max"`, `"mode"`, `"mean"`), and `EXPORT_SCALE = 30`.

---

### 🗂️ Module 03: Archive Batch Utilities (`03_archive_batch_utilities/`)

11. **`batch_unrar_auto_rename_merge.py`** — *Multi-Format (`.zip` / `.rar` / `.tar.gz`) Flattening & Collision-Safe Merger*
    - **Example**: Extract 80 nested remote-sensing `.zip` or `.rar` downloads into a single flat directory while filtering only `.tif` files (`ONLY_EXTENSIONS = {".tif"}`) and auto-renaming duplicates (`tile (1).tif`) so nothing is overwritten.

---

## ❓ Beginner FAQ & Troubleshooting

- **How do I export high-res PNGs from Plotly `.html` Sankey charts?**
  Open the `.html` file in Chrome/Edge, drag any node vertically to fine-tune the layout, and click the **camera icon (`Download plot as a png`)** in the top-right toolbar.
- **Where is the version history and refactoring log?**
  See [`CHANGELOG.md`](./CHANGELOG.md).

---

## 📄 License

Released under the [MIT License](./LICENSE). If this repository helps your research figures or GEE workflows, please give it a **⭐ Star**!
