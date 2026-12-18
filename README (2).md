# Module 02 · Google Earth Engine 云端遥感批量导出 (`02_gee_cloud_exporters`)

> 🌐 **Language**: **简体中文** | [**English (`README_EN.md`)**](./README_EN.md)

无需在本地下载几百 GB 的全球原始气象与遥感底图！直接在 Google 云端按你的研究区范围裁剪、换算好真实物理量纲（`mm`、`°C`、`W/m²`）并批量导出轻量级 `.tif` 到 Google Drive。每套工具同时提供 **网页版 JavaScript (`.js`)** 与 **免手动点击 RUN 的 Python 自动提交版 (`.py`)**。

| 脚本文件 | 一句话解决的问题 | 亮点功能 |
| :--- | :--- | :--- |
| `gee_terraclimate_batch_export.js` | 网页端 GEE Code Editor 一键导出 1958–至今 TerraClimate 12 大全球气候变量（~4.6km） | 内置官方缩放因子字典；智能区分降水/蒸散年度求和（`sum`）与气温/辐射年度均值（`mean`） |
| `gee_terraclimate_batch_export.py` | 本地终端运行 Python **几秒内自动向云端提交几十年/几百个月导出任务**（告别手点 400 次 RUN） | 支持直接填写 `[西经, 南纬, 东经, 北纬]` 矩形框，甚至无需往 GEE 上传 Shapefile！ |
| `gee_cropland_mrainland_annual_export.js` | 网页端将任意公开或私有 GEE `ImageCollection`（如 30m 耕地/土地利用/水体）逐年分波段导出 | 同时兼容按年份元数据属性（`time`/`year`）过滤和按标准日期（`filterDate`）过滤 |
| `gee_cropland_mrainland_annual_export.py` | 上述通用年度影像集导出的 Python 全自动批量提交版 | 导出的逐年 30m `.tif` 可直接喂给模块 `01` 算转移矩阵、变化频次与桑基图 |
