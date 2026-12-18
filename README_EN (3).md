# Module 02 · Google Earth Engine Cloud Batch Exporters (`02_gee_cloud_exporters`)

> 🌐 **Language**: [**简体中文 (`README.md`)**](./README.md) | **English**

Skip downloading ratusan of gigabytes of raw global climate archives. Clip to your study region, apply official physical scale factors (`mm`, `°C`, `W/m²`), and export lightweight GeoTIFFs straight to Google Drive—available in both **Browser Code Editor (`.js`)** and **Zero-Click Auto-Submit Python API (`.py`)** editions.

| Script | Core Problem Solved | Key Feature |
| :--- | :--- | :--- |
| `gee_terraclimate_batch_export.js` | Browser GEE script for exporting 12 TerraClimate global climate variables (annual or monthly) | Official scale factors + smart `auto` reducer (`sum` for pr/pet/aet/def vs. `mean` for temp/srad/pdsi) |
| `gee_terraclimate_batch_export.py` | Python auto-submitter that launches 30–400+ Drive export tasks in seconds without clicking `RUN` | Supports direct `BBOX_WGS84 = [west, south, east, north]` without uploading any Asset to GEE |
| `gee_cropland_mrainland_annual_export.js` | Universal annual `ImageCollection` band-by-band exporter (30m land cover, cropland, water, etc.) | Supports both integer metadata filtering (`PROPERTY`) and standard `filterDate` (`DATE`) |
| `gee_cropland_mrainland_annual_export.py` | Python zero-click auto-submitter for universal annual `ImageCollection` exports | Outputs feed directly into Module `01` for transition matrices, frequency maps, and Sankey plots |
