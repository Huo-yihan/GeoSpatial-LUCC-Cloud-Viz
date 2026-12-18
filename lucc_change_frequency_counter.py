#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : lucc_change_frequency_counter.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (已合并版本 A/B 开关，解除特定命名绑定，新增开源 Rasterio 备用引擎)
Summary       : 长时序分类栅格（土地利用、作物轮作、沙地进退、城市扩张）像元级累计变化频次统计器。
                按文件名中的 4 位年份自动排序，逐期比对相邻两年每个像元是否发生类别变化（`prev != curr`），
                输出整个研究期内每个像元的累计变化次数栅格（`0` 表示从未改变，`N-1` 表示每年都变）。
                【泛化改进】已移除原版本 B 对 `MrainlandType_*` 文件名的硬编码绑定，合并为顶部布尔开关
                `SAVE_PAIRWISE_BINARY_LAYERS`（设为 `True` 时同步导出每两年一期的 `Change_Y1_Y2.tif` 二值变化图），
                并新增纯开源 `rasterio` 备用引擎，无 ArcGIS 亦可直接运行。
Dependencies  : ArcGIS Pro (arcpy, Spatial Analyst) 或 纯开源 Python (rasterio, numpy)
Input         : 多期分类栅格 GeoTIFF 文件夹
Output        : 累计变化频次栅格 (Total_Change_Count.tif) 及可选的逐期二值变化栅格
================================================================================
"""

import os
import re
import importlib.util
import numpy as np

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
INPUT_TIF_FOLDER            = r"./data/input/lucc_rasters"          # 多期分类栅格文件夹
OUTPUT_TOTAL_COUNT_TIF      = r"./data/output/Total_Change_Count.tif" # 输出累计变化次数栅格路径

FILE_PREFIX_FILTER          = ""                                    # 可选文件名前缀过滤 (设为空 "" 则匹配目录下全部带年份的 .tif)
YEAR_REGEX                  = r"((?:19|20)\d{2})"                   # 从文件名自动提取 4 位年份的正则表达式

SAVE_PAIRWISE_BINARY_LAYERS = False                                 # True: 同步输出每相邻两年的二值变化图 (Change_Y1_Y2.tif, 1=变/0=未变)
PAIRWISE_OUT_FOLDER         = r"./data/output/pairwise_changes"     # 当上方开关为 True 时的逐期二值图保存目录
# ====================================================================================


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def discover_sorted_tifs(folder: str, prefix: str) -> list:
    """扫描目录下带 4 位年份的 .tif 文件并严格按时间升序排列。"""
    year_files = []
    for fn in os.listdir(folder):
        if not fn.lower().endswith(".tif"):
            continue
        if prefix and not fn.startswith(prefix):
            continue
        m = re.search(YEAR_REGEX, fn)
        if m:
            year_files.append((int(m.group(1)), os.path.join(folder, fn)))
    year_files.sort(key=lambda x: x[0])
    return year_files


def run_arcpy_counter(year_files: list):
    import arcpy
    from arcpy.sa import Raster, Con

    arcpy.env.overwriteOutput = True
    arcpy.env.addOutputsToMap = False
    if arcpy.CheckExtension("Spatial") == "Available":
        arcpy.CheckOutExtension("Spatial")
    else:
        raise RuntimeError("Spatial Analyst 扩展模块未授权或不可用。")

    if SAVE_PAIRWISE_BINARY_LAYERS:
        os.makedirs(PAIRWISE_OUT_FOLDER, exist_ok=True)

    try:
        total_change = None
        for i in range(len(year_files) - 1):
            y1, p1 = year_files[i]
            y2, p2 = year_files[i + 1]
            print(f"  [{i+1}/{len(year_files)-1}] 正在比对像元变化: {y1} -> {y2}")

            r1, r2 = Raster(p1), Raster(p2)
            diff_bin = Con(r1 != r2, 1, 0)

            if SAVE_PAIRWISE_BINARY_LAYERS:
                pair_out = os.path.join(PAIRWISE_OUT_FOLDER, f"Change_{y1}_{y2}.tif")
                diff_bin.save(pair_out)

            total_change = diff_bin if total_change is None else (total_change + diff_bin)
            del r1, r2

        os.makedirs(os.path.dirname(os.path.abspath(OUTPUT_TOTAL_COUNT_TIF)), exist_ok=True)
        total_change.save(OUTPUT_TOTAL_COUNT_TIF)
        max_v = arcpy.management.GetRasterProperties(OUTPUT_TOTAL_COUNT_TIF, "MAXIMUM").getOutput(0)
        print(f"\n[完成] 累计变化次数栅格已保存: {OUTPUT_TOTAL_COUNT_TIF} (最大变化次数: {max_v})")

    finally:
        arcpy.CheckInExtension("Spatial")


def run_rasterio_counter(year_files: list):
    import rasterio

    if SAVE_PAIRWISE_BINARY_LAYERS:
        os.makedirs(PAIRWISE_OUT_FOLDER, exist_ok=True)

    with rasterio.open(year_files[0][1]) as src0:
        profile = src0.profile.copy()
        height, width = src0.height, src0.width
        nd0 = src0.nodata

    total_arr = np.zeros((height, width), dtype=np.uint16)
    valid_ever = np.zeros((height, width), dtype=bool)

    for i in range(len(year_files) - 1):
        y1, p1 = year_files[i]
        y2, p2 = year_files[i + 1]
        print(f"  [{i+1}/{len(year_files)-1}] 正在比对像元变化 (Rasterio): {y1} -> {y2}")

        with rasterio.open(p1) as s1, rasterio.open(p2) as s2:
            a1 = s1.read(1)
            a2 = s2.read(1)
            valid = np.isfinite(a1) & np.isfinite(a2)
            if s1.nodata is not None:
                valid &= (a1 != s1.nodata)
            if s2.nodata is not None:
                valid &= (a2 != s2.nodata)

            valid_ever |= valid
            changed = np.where(valid & (a1 != a2), 1, 0).astype(np.uint8)
            total_arr += changed

            if SAVE_PAIRWISE_BINARY_LAYERS:
                p_prof = profile.copy()
                p_prof.update(dtype=rasterio.uint8, count=1, nodata=255, compress="lzw")
                out_pair = np.where(valid, changed, 255).astype(np.uint8)
                with rasterio.open(os.path.join(PAIRWISE_OUT_FOLDER, f"Change_{y1}_{y2}.tif"), "w", **p_prof) as dst:
                    dst.write(out_pair, 1)

    os.makedirs(os.path.dirname(os.path.abspath(OUTPUT_TOTAL_COUNT_TIF)), exist_ok=True)
    out_prof = profile.copy()
    out_prof.update(dtype=rasterio.uint16, count=1, nodata=65535, compress="lzw")
    final_arr = np.where(valid_ever, total_arr, 65535).astype(np.uint16)
    with rasterio.open(OUTPUT_TOTAL_COUNT_TIF, "w", **out_prof) as dst:
        dst.write(final_arr, 1)

    max_chg = int(total_arr[valid_ever].max()) if np.any(valid_ever) else 0
    print(f"\n[完成] 累计变化次数栅格已保存: {OUTPUT_TOTAL_COUNT_TIF} (最大变化次数: {max_chg})")


if __name__ == "__main__":
    y_files = discover_sorted_tifs(INPUT_TIF_FOLDER, FILE_PREFIX_FILTER)
    if len(y_files) < 2:
        raise RuntimeError(f"在 {INPUT_TIF_FOLDER} 中需要至少 2 期带年份的 .tif 文件，当前仅找到 {len(y_files)} 个。")

    print(f"共识别到 {len(y_files)} 期栅格 ({y_files[0][0]} - {y_files[-1][0]}): {[y for y, _ in y_files]}")
    if has_module("arcpy"):
        run_arcpy_counter(y_files)
    elif has_module("rasterio"):
        run_rasterio_counter(y_files)
    else:
        raise ImportError("当前环境既未检测到 arcpy，也未安装 rasterio。")
