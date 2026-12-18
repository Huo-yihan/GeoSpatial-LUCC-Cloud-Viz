# Module 01 · Land-Use Transition Matrices & Publication Plotting (`01_lucc_transition_and_plotting`)

> 🌐 **Language**: [**简体中文 (`README.md`)**](./README.md) | **English**

End-to-end **LUCC pixel transition accounting and journal-grade visualization**. 5 out of 6 scripts run **100% without ArcGIS** via pure-Python engines (`rasterio`, `plotly`, `seaborn`, `matplotlib`).

| Script | Core Problem Solved | Example Use Case | Needs ArcGIS? |
| :--- | :--- | :--- | :---: |
| `lucc_tiled_pairwise_transition_csv.py` | Memory-safe `2048×2048` tiled scanning of huge 30m rasters into pairwise transition CSVs | Annual 30m land-cover transition matrices across a river basin or continent | **No** (Dual-Engine) |
| `lucc_region_transition_and_heatmap.py` | Multi-region transition extraction + **600 DPI 95th-percentile stretched heatmaps** & Excel summary | Built-in CLCD / CNLUCC / GLC dictionaries with ZH/EN journal axis switch | Stage 1 only; Plot No |
| `lucc_change_frequency_counter.py` | Pixel-level cumulative land-cover change frequency counter (`0` to `N-1` transitions) | Mapping 30-year land-use disturbance hotspots & optional pairwise `0/1` change layers | **No** (Dual-Engine) |
| `plot_annual_sankey_plotly.py` | Interactive pure-change Sankey diagrams (auto-removes unchanged diagonal, optional $\text{km}^2$) | Visualizing where lost cropland went (urban expansion vs. reforestation) | **No** (Pure Python) |
| `plot_5yr_alluvial_sankey_plotly.py` | Multi-step consecutive-year Alluvial trajectory diagrams (e.g., `2015→2016→...→2020`) | Tracking year-by-year ecological restoration trajectories across 5-year plans | **No** (Pure Python) |
| `plot_rank_size_log_asymptote.py` | Log-log **Rank-Size (Zipf's Law)** OLS regression & Head/Middle/Tail tertile asymptote plots | Testing city-system concentration across population, GDP, or nighttime lights | **No** (Pure Python) |
