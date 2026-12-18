#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : gee_terraclimate_batch_export.py
Category      : 02_gee_cloud_exporters (Google Earth Engine Python API 自动提交版)
Universality  : ★★★ 100% 通用级 (免网页手动点击 RUN，一键后台批量提交数十年云端任务)
Summary       : GEE TerraClimate 全球高分辨率气候变量批量导出至 Google Drive 的 Python 自动提交器。
                相比网页版 JS 编辑器需要手动点击几十上百次 RUN 按钮，运行本脚本即可在几秒内全自动向
                GEE 云端提交全部年度或月度导出任务；支持 GEE 云端矢量 Asset 或直接填入经纬度矩形框 `[west, south, east, north]`。
Dependencies  : Python 3.x (earthengine-api -> `pip install earthengine-api`)
Input         : GEE Project ID + 研究区 Asset ID (或经纬度边界框) + 目标气候波段名
Output        : 自动在 Google Drive 指定文件夹内生成已换算真实物理量纲的年度/月度 GeoTIFF
================================================================================
"""

import ee

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
GEE_PROJECT_ID = "your-gcp-project-id"                        # 你的 Google Cloud / GEE 项目 ID

# 研究区范围设置（二选一：若填写 BBOX_WGS84 列表则直接使用经纬度框，无需上传 Shapefile 到 GEE！）
BBOX_WGS84     = None                                         # 示例: [73.5, 18.0, 135.1, 53.6] ([西经, 南纬, 东经, 北纬])；设为 None 则读取下方 ROI_ASSET_ID
ROI_ASSET_ID   = "users/your_gee_username/study_area_boundary"# GEE 云端矢量边界 Asset 路径

START_YEAR     = 1990
END_YEAR       = 2023
TARGET_VAR     = "pr"        # 可选: 'pr', 'pet', 'aet', 'def', 'ro', 'tmmx', 'tmmn', 'srad', 'vpd', 'pdsi', 'soil', 'vs'
TEMPORAL_MODE  = "annual"    # 'annual' (逐年导出) 或 'monthly' (逐月导出)
ANNUAL_REDUCER = "auto"      # 'auto' (降水/蒸散自动 sum，气温/辐射/干旱指数自动 mean)，亦可强制填 'sum' 或 'mean'

DRIVE_FOLDER   = "GEE_TerraClimate_Exports"
EXPORT_SCALE   = 4638.3      # 原生 ~4.6km 分辨率
EXPORT_CRS     = "EPSG:4326"
# ====================================================================================

VAR_META = {
    "pr":   (1.0,  "sum"),  "pet":  (0.1,  "sum"),  "aet":  (0.1,  "sum"),
    "def":  (0.1,  "sum"),  "ro":   (1.0,  "sum"),  "tmmx": (0.1,  "mean"),
    "tmmn": (0.1,  "mean"), "srad": (0.1,  "mean"), "vpd":  (0.01, "mean"),
    "pdsi": (0.01, "mean"), "soil": (0.1,  "mean"), "vs":   (0.01, "mean"),
}


def init_gee():
    try:
        ee.Initialize(project=GEE_PROJECT_ID)
    except Exception:
        ee.Authenticate()
        ee.Initialize(project=GEE_PROJECT_ID)


def get_roi_geometry():
    if BBOX_WGS84 and len(BBOX_WGS84) == 4:
        return ee.Geometry.Rectangle(BBOX_WGS84, proj="EPSG:4326", geodesic=False)
    return ee.FeatureCollection(ROI_ASSET_ID).geometry().bounds()


def submit_annual_exports(roi):
    col = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
    factor, default_agg = VAR_META.get(TARGET_VAR, (1.0, "mean"))
    agg_mode = default_agg if ANNUAL_REDUCER == "auto" else ANNUAL_REDUCER

    for year in range(START_YEAR, END_YEAR + 1):
        col_yr = col.filterDate(f"{year}-01-01", f"{year + 1}-01-01").select(TARGET_VAR)
        reduced = col_yr.sum() if agg_mode == "sum" else col_yr.mean()
        img = reduced.multiply(factor).toFloat().clip(roi).rename(f"{TARGET_VAR}_{year}")

        fname = f"{TARGET_VAR}_Annual_{agg_mode}_{year}"
        task = ee.batch.Export.image.toDrive(
            image=img,
            description=fname,
            folder=DRIVE_FOLDER,
            fileNamePrefix=fname,
            region=roi,
            scale=EXPORT_SCALE,
            crs=EXPORT_CRS,
            maxPixels=int(1e13),
            fileFormat="GeoTIFF",
        )
        task.start()
        print(f"[已自动提交云端任务] {fname}.tif -> Google Drive/{DRIVE_FOLDER}")


def submit_monthly_exports(roi):
    factor, _ = VAR_META.get(TARGET_VAR, (1.0, "mean"))
    col = (
        ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE")
        .filterDate(f"{START_YEAR}-01-01", f"{END_YEAR + 1}-01-01")
        .select(TARGET_VAR)
    )
    indices = col.reduceColumns(ee.Reducer.toList(), ["system:index"]).get("list").getInfo()

    for idx in indices:
        img = (
            col.filter(ee.Filter.eq("system:index", idx))
            .first()
            .multiply(factor)
            .toFloat()
            .clip(roi)
            .rename(f"{TARGET_VAR}_{idx}")
        )
        fname = f"{TARGET_VAR}_{idx}"
        task = ee.batch.Export.image.toDrive(
            image=img,
            description=fname,
            folder=f"{DRIVE_FOLDER}_Monthly",
            fileNamePrefix=fname,
            region=roi,
            scale=EXPORT_SCALE,
            crs=EXPORT_CRS,
            maxPixels=int(1e13),
            fileFormat="GeoTIFF",
        )
        task.start()
        print(f"[已自动提交月度任务] {fname}.tif")


if __name__ == "__main__":
    init_gee()
    roi_geom = get_roi_geometry()
    if TEMPORAL_MODE.strip().lower() == "monthly":
        submit_monthly_exports(roi_geom)
    else:
        submit_annual_exports(roi_geom)
