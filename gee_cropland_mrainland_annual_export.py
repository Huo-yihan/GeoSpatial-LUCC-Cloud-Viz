#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : gee_cropland_mrainland_annual_export.py
Category      : 02_gee_cloud_exporters (Google Earth Engine Python API 自动提交版)
Universality  : ★★★ 100% 通用级 (支持任意公开/私有 ImageCollection 按属性或日期过滤自动批量导出)
Summary       : GEE 任意分类或连续影像集合（如逐年耕地/土地利用/水体/夜间灯光集合）逐年合成与逐波段
                自动提交 Google Drive 导出的 Python 脚本（免手动在网页端点击 RUN）。
                产出栅格可直接无缝对接本仓库 `01_lucc_transition_and_plotting` 计算转移矩阵与变化频次。
Dependencies  : Python 3.x (earthengine-api -> `pip install earthengine-api`)
Input         : GEE Project ID + ImageCollection ID + 研究区 Asset ID (或 BBOX_WGS84 经纬度框)
Output        : 自动在 Google Drive 生成 <FILE_PREFIX>_<YYYY>_<band>.tif 序列
================================================================================
"""

import ee

# ==================== 【用户参数配置区】（修改此处即可导出任意 GEE 影像集） ====================
GEE_PROJECT_ID  = "your-gcp-project-id"                         # 你的 GEE Cloud Project ID
COLLECTION_ID   = "users/your_gee_username/Your_ImageCollection"# 目标 ImageCollection Asset ID

BBOX_WGS84      = None                                          # 可选经纬度边界框 [west, south, east, north]；None 则使用下方 ROI_ASSET_ID
ROI_ASSET_ID    = "users/your_gee_username/study_area_boundary" # 研究区边界矢量 Asset ID

FILTER_MODE     = "PROPERTY"                                    # "PROPERTY" (按年份元数据属性) 或 "DATE" (按标准 filterDate)
YEAR_PROPERTY   = "time"                                        # 当 FILTER_MODE="PROPERTY" 时的年份属性名 (如 "time" 或 "year")
COMPOSITE_MODE  = "max"                                         # 年内合成算子: "max", "mode", "mean", "first"

START_YEAR      = 1990
END_YEAR        = 2020
FILE_PREFIX     = "AnnualExport"                                # 导出文件名前缀
EXPORT_SCALE    = 30                                            # 导出空间分辨率 (米)
EXPORT_CRS      = "EPSG:4326"
DRIVE_FOLDER    = "GEE_Annual_Collection_Exports"
# ============================================================================================


def init_gee():
    try:
        ee.Initialize(project=GEE_PROJECT_ID)
    except Exception:
        ee.Authenticate()
        ee.Initialize(project=GEE_PROJECT_ID)


def get_yearly_image(col, year: int):
    sub = (
        col.filterDate(f"{year}-01-01", f"{year + 1}-01-01")
        if FILTER_MODE.upper() == "DATE"
        else col.filterMetadata(YEAR_PROPERTY, "equals", year)
    )
    mode = COMPOSITE_MODE.strip().lower()
    if mode == "mode":
        return sub.mode()
    elif mode == "mean":
        return sub.mean()
    elif mode == "first":
        return sub.first()
    return sub.max()


def main():
    init_gee()
    col = ee.ImageCollection(COLLECTION_ID)
    roi = (
        ee.Geometry.Rectangle(BBOX_WGS84, proj="EPSG:4326", geodesic=False)
        if (BBOX_WGS84 and len(BBOX_WGS84) == 4)
        else ee.FeatureCollection(ROI_ASSET_ID).geometry().bounds()
    )

    for year in range(START_YEAR, END_YEAR + 1):
        try:
            yearly_img = get_yearly_image(col, year)
            band_names = yearly_img.bandNames().getInfo()
        except Exception as e:
            print(f"[跳过] {year} 年无有效影像或读取失败: {e}")
            continue

        if not band_names:
            print(f"[跳过] {year} 年无有效波段")
            continue

        for b_name in band_names:
            single_img = yearly_img.select([b_name]).clip(roi)
            fname = f"{FILE_PREFIX}_{year}_{b_name}"
            task = ee.batch.Export.image.toDrive(
                image=single_img,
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


if __name__ == "__main__":
    main()
