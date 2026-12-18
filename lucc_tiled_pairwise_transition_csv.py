#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : lucc_tiled_pairwise_transition_csv.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (双引擎支持 ArcPy 或纯开源 Rasterio，零内存溢出分块扫描)
Summary       : 大尺度高分辨率（如全国/洲际 30m）分类栅格逐期转移矩阵分块计算工具。
                采用 2048×2048 瓦片流式分块（Tiled NumPy）扫描相邻两期土地利用栅格，
                彻底解决整幅大图读入内存导致的 MemoryError 崩溃；支持可选地类名称映射字典，
                自动输出可直接喂给桑基图/冲积图脚本的标准交叉矩阵 CSV（`Transition_Y1_to_Y2.csv`）。
Dependencies  : ArcGIS Pro (arcpy) 或 纯开源 Python (rasterio, geopandas, numpy, pandas)
Input         : 多期分类栅格 TIF 文件夹 (+ 可选研究区裁剪掩膜 Shapefile)
Output        : 相邻年份像元转移矩阵 CSV 序列 (Transition_YYYY_to_YYYY.csv)
================================================================================
"""

import os
import re
import importlib.util
import numpy as np
import pandas as pd

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
TIF_DIR        = r"./data/input/lucc_rasters"          # 存放多期分类栅格 (.tif) 的文件夹
MASK_SHP_PATH  = r"./data/input/study_area_mask.shp"   # 可选研究区裁剪掩膜 .shp (若无需裁剪整幅统计，设为 None)
OUT_CSV_DIR    = r"./data/output/transition_matrices"  # 转移矩阵 CSV 输出目录

TILE_SIZE      = 2048                                  # 分块扫描瓦片边长 (像素数，2048 兼顾极速与低内存占用)
START_YEAR     = None                                  # 起始年份过滤 (如 1990；设为 None 则自动从最早年份开始)
END_YEAR       = None                                  # 结束年份过滤 (如 2022；设为 None 则处理至最新年份)
YEAR_REGEX     = r"((?:19|20)\d{2})"                   # 从文件名自动提取 4 位年份的正则表达式

# 可选：将数字编码替换为可读地类名称（如 {1: "Cropland", 2: "Forest"}；设为空字典 {} 则保留原始数字编码）
CLASS_LABELS   = {}
EXCLUDE_CODES  = {0, 255, 65535, -9999}                # 视为无效背景自动剔除的分类编码集合
# ====================================================================================


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def parse_year(fname: str):
    m = re.search(YEAR_REGEX, os.path.basename(fname))
    return int(m.group(1)) if m else None


def accumulate_block(arr1: np.ndarray, arr2: np.ndarray, valid_mask: np.ndarray, trans_dict: dict):
    """在单个分块上使用 64 位整数编码极速统计 (from_class, to_class) 像元频次。"""
    if not np.any(valid_mask):
        return
    a1 = arr1[valid_mask].astype(np.int64)
    a2 = arr2[valid_mask].astype(np.int64)
    # 组合键打包加速 bincount / unique
    offset = max(int(a2.max()) + 1, 100000)
    keys = a1 * offset + a2
    uniq_keys, counts = np.unique(keys, return_counts=True)
    for k, cnt in zip(uniq_keys, counts):
        c_from = int(k // offset)
        c_to   = int(k % offset)
        trans_dict[(c_from, c_to)] = trans_dict.get((c_from, c_to), 0) + int(cnt)


def save_transition_csv(trans_dict: dict, y1: int, y2: int, out_dir: str):
    """将稀疏转移计数字典组装为对齐的方阵 DataFrame 并写出 CSV。"""
    all_codes = sorted(
        {c for pair in trans_dict.keys() for c in pair if c not in EXCLUDE_CODES}
    )
    if not all_codes:
        print(f"  [警告] {y1} -> {y2} 未统计到有效重叠分类像元。")
        return

    code_to_idx = {c: i for i, c in enumerate(all_codes)}
    mat = np.zeros((len(all_codes), len(all_codes)), dtype=np.int64)
    for (c1, c2), cnt in trans_dict.items():
        if c1 in code_to_idx and c2 in code_to_idx:
            mat[code_to_idx[c1], code_to_idx[c2]] += cnt

    labels = [CLASS_LABELS.get(c, str(c)) for c in all_codes]
    df = pd.DataFrame(mat, index=labels, columns=labels)
    csv_path = os.path.join(out_dir, f"Transition_{y1}_to_{y2}.csv")
    df.to_csv(csv_path, encoding="utf-8-sig")
    print(f"  [完成] 转移矩阵已写出: {csv_path} (类别数: {len(all_codes)}, 总像元: {int(mat.sum()):,})")


def run_pair_arcpy(p1: str, p2: str, mask_shp, y1: int, y2: int, out_dir: str):
    """引擎 1：ArcPy Spatial Analyst 掩膜提取 + 分块 NumPy 扫描。"""
    import arcpy
    ras1 = arcpy.sa.ExtractByMask(p1, mask_shp) if (mask_shp and arcpy.Exists(mask_shp)) else arcpy.Raster(p1)
    ras2 = arcpy.sa.ExtractByMask(p2, mask_shp) if (mask_shp and arcpy.Exists(mask_shp)) else arcpy.Raster(p2)

    width = min(ras1.width, ras2.width)
    height = min(ras1.height, ras2.height)
    xsize, ysize = ras1.meanCellWidth, abs(ras1.meanCellHeight)
    ll_x, top_y = ras1.extent.XMin, ras1.extent.YMax
    nd1, nd2 = ras1.noDataValue, ras2.noDataValue

    n_tx = int(np.ceil(width / TILE_SIZE))
    n_ty = int(np.ceil(height / TILE_SIZE))
    trans_dict = {}

    for ty in range(n_ty):
        for tx in range(n_tx):
            col, row = tx * TILE_SIZE, ty * TILE_SIZE
            ncols = min(TILE_SIZE, width - col)
            nrows = min(TILE_SIZE, height - row)
            # RasterToNumPyArray 左下角锚点
            blk_ll = arcpy.Point(ll_x + col * xsize, top_y - (row + nrows) * ysize)
            b1 = arcpy.RasterToNumPyArray(ras1, blk_ll, ncols, nrows)
            b2 = arcpy.RasterToNumPyArray(ras2, blk_ll, ncols, nrows)

            valid = np.isfinite(b1) & np.isfinite(b2)
            if nd1 is not None:
                valid &= (b1 != nd1)
            if nd2 is not None:
                valid &= (b2 != nd2)
            for ex in EXCLUDE_CODES:
                valid &= (b1 != ex) & (b2 != ex)

            accumulate_block(b1, b2, valid, trans_dict)

    save_transition_csv(trans_dict, y1, y2, out_dir)
    del ras1, ras2


def run_pair_rasterio(p1: str, p2: str, mask_shp, y1: int, y2: int, out_dir: str):
    """引擎 2：纯开源 Rasterio 窗口化分块扫描（无需安装 ArcGIS）。"""
    import rasterio
    from rasterio.windows import Window
    from rasterio.features import geometry_mask

    geoms = None
    if mask_shp and os.path.exists(mask_shp) and has_module("geopandas"):
        import geopandas as gpd
        gdf = gpd.read_file(mask_shp)
        with rasterio.open(p1) as src0:
            if src0.crs and gdf.crs and gdf.crs != src0.crs:
                gdf = gdf.to_crs(src0.crs)
        geoms = list(gdf.geometry)

    trans_dict = {}
    with rasterio.open(p1) as src1, rasterio.open(p2) as src2:
        width = min(src1.width, src2.width)
        height = min(src1.height, src2.height)
        nd1, nd2 = src1.nodata, src2.nodata

        for row in range(0, height, TILE_SIZE):
            for col in range(0, width, TILE_SIZE):
                nrows = min(TILE_SIZE, height - row)
                ncols = min(TILE_SIZE, width - col)
                win = Window(col, row, ncols, nrows)
                b1 = src1.read(1, window=win)
                b2 = src2.read(1, window=win)

                valid = np.isfinite(b1) & np.isfinite(b2)
                if nd1 is not None:
                    valid &= (b1 != nd1)
                if nd2 is not None:
                    valid &= (b2 != nd2)
                for ex in EXCLUDE_CODES:
                    valid &= (b1 != ex) & (b2 != ex)

                if geoms:
                    win_tf = src1.window_transform(win)
                    inside = geometry_mask(geoms, out_shape=(nrows, ncols), transform=win_tf, invert=True)
                    valid &= inside

                accumulate_block(b1, b2, valid, trans_dict)

    save_transition_csv(trans_dict, y1, y2, out_dir)


def main():
    os.makedirs(OUT_CSV_DIR, exist_ok=True)
    tifs = []
    for f in os.listdir(TIF_DIR):
        if f.lower().endswith(".tif"):
            yr = parse_year(f)
            if yr is not None:
                if (START_YEAR is None or yr >= START_YEAR) and (END_YEAR is None or yr <= END_YEAR):
                    tifs.append((yr, os.path.join(TIF_DIR, f)))

    tifs.sort(key=lambda x: x[0])
    if len(tifs) < 2:
        raise RuntimeError(f"在 {TIF_DIR} 中找到的带年份 .tif 不足 2 期，无法计算转移矩阵！")

    use_arcpy = has_module("arcpy")
    if use_arcpy:
        import arcpy
        arcpy.env.overwriteOutput = True
        arcpy.CheckOutExtension("Spatial")
        print(f"[引擎: ArcPy] 共匹配到 {len(tifs)} 期分类栅格: {[y for y, _ in tifs]}")
    elif has_module("rasterio"):
        print(f"[引擎: Rasterio 纯开源模式] 共匹配到 {len(tifs)} 期分类栅格: {[y for y, _ in tifs]}")
    else:
        raise ImportError("当前环境既无 arcpy 也未安装 rasterio。")

    try:
        for (y1, p1), (y2, p2) in zip(tifs[:-1], tifs[1:]):
            print(f"\n>>> 正在分块计算转移矩阵: {y1} -> {y2} (瓦片大小: {TILE_SIZE}x{TILE_SIZE}) <<<")
            if use_arcpy:
                run_pair_arcpy(p1, p2, MASK_SHP_PATH, y1, y2, OUT_CSV_DIR)
            else:
                run_pair_rasterio(p1, p2, MASK_SHP_PATH, y1, y2, OUT_CSV_DIR)
    finally:
        if use_arcpy:
            import arcpy
            arcpy.CheckInExtension("Spatial")

    print(f"\n全部相邻期转移矩阵计算完毕！输出目录: {OUT_CSV_DIR}")


if __name__ == "__main__":
    main()
