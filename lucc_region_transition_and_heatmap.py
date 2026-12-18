#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : lucc_region_transition_and_heatmap.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (内置 CLCD / CNLUCC / GLC 预设分类字典并支持中英双语制图)
Summary       : 分区域/跨国土地利用跨期转移提取、600 DPI 抗极值拉伸热力图绘制与多期 Excel 汇总管线。
                - 阶段 1 (EXTRACT) : 按多边形分区字段（如国家/省/流域代码）循环裁剪指定年份序列栅格，
                                     执行 `Combine` 导出各分区跨期转移明细 CSV；
                - 阶段 2 (PLOT)    : 纯 Python 读取转移 CSV，映射地类名称，采用 95% 分位数色彩拉伸
                                     （防止未变化对角线大值掩盖真实流转细节）批量输出 600 DPI 出版级
                                     Seaborn 热力图 (.png) 及全区域面板汇总表 (.xlsx)。
                【泛化改进】内置 `"CLCD"`, `"CNLUCC_L1"`, `"GLC_FCS30D"` 三套主流土地利用预设字典与
                `CUSTOM_CLASS_DICT` 自定义覆盖，并新增 `PLOT_LANG`（`"ZH"` / `"EN"`）中英文图表标签一键切换。
Dependencies  : 阶段 1 需 ArcPy (Spatial Analyst)；阶段 2 仅需纯 Python (pandas, seaborn, matplotlib, openpyxl)
Input         : 多期土地利用 TIF 文件夹 + 分区边界 Shapefile
Output        : 分区跨期转移 CSV + 600 DPI 热力图 (.png) + 全区域汇总 Excel (.xlsx)
================================================================================
"""

import os
import re
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==================== 【用户参数配置区】（修改此处即可适配任意分类体系） ====================
RUN_STAGE          = "BOTH"                                  # 可选: "BOTH" (提取+画图), "EXTRACT_ONLY", "PLOT_ONLY"

# --- [阶段 1: 分区裁剪与 Combine 转移提取] 参数 ---
RASTER_FOLDER      = r"./data/input/lucc_rasters"            # 土地利用 TIF 文件夹
RASTER_NAME_TPL    = "LandCover_{year}.tif"                  # 栅格命名模板 (`{year}` 自动替换为年份)
REGION_SHP_PATH    = r"./data/input/regions.shp"             # 分区多边形矢量 (如各省/各国/各流域)
REGION_CODE_FIELD  = "region_id"                             # 分区唯一标识/名称字段 (如 "iso_a2", "PAC", "NAME")
YEARS_TO_PROCESS   = [1990, 2000, 2010, 2020]                # 参与跨期两两比对的节点年份列表

# --- [阶段 2: 热力图绘制与 Excel 汇总] 参数 ---
TRANS_CSV_FOLDER   = r"./data/output/region_transitions"     # 阶段 1 输出 (同时也是阶段 2 读取) 的 CSV 目录
SUMMARY_EXCEL_PATH = r"./data/output/Region_LUCC_Transition_Summary.xlsx"

# 选择内置分类编码预设体系: "CLCD" (武大30m) | "CNLUCC_L1" (中科院一级6类) | "GLC_FCS30D" (中科院全球精细分类) | "CUSTOM"
CLASS_SCHEME       = "CLCD"
PLOT_LANG          = "ZH"                                    # 热力图文字语言: "ZH" (中文期刊格式) 或 "EN" (英文 SCI 期刊格式)
PLOT_DPI           = 600                                     # 导出热力图分辨率 (DPI)
COLORMAP_NAME      = "RdYlGn_r"                              # 热力图配色方案 (如 "RdYlGn_r", "YlOrRd", "Blues")
EXCLUDE_CODES      = {0, 250, 255, 65535}                    # 作图时自动剔除的背景填充值

# 当 CLASS_SCHEME = "CUSTOM" 时（或需补充额外编码时），在此填写 {栅格整数值: "地类显示名称"}
CUSTOM_CLASS_DICT  = {
    # 示例: 1: "耕地", 2: "林地", 3: "草地"
}
# ============================================================================================

PRESET_SCHEMES_ZH = {
    "CLCD": {
        1: "耕地", 2: "森林", 3: "灌木", 4: "草地", 5: "水体",
        6: "冰雪", 7: "裸地", 8: "不透水面", 9: "湿地",
    },
    "CNLUCC_L1": {
        1: "耕地", 2: "林地", 3: "草地", 4: "水域", 5: "城乡工矿居民用地", 6: "未利用土地",
    },
    "GLC_FCS30D": {
        1: "耕地", 2: "林地", 3: "灌木地", 4: "草地与稀疏植被", 5: "湿地",
        6: "人工不透水地表", 7: "裸地", 8: "水体", 9: "永久性冰雪",
        10: "雨养耕地", 11: "草本耕地", 12: "果园木本", 20: "灌溉耕地",
        51: "开阔常绿阔叶林", 52: "闭阔常绿阔叶林", 61: "开阔落叶阔叶林", 62: "闭阔落叶阔叶林",
        71: "开阔常绿针叶林", 72: "闭阔常绿针叶林", 81: "开阔落叶针叶林", 82: "闭阔落叶针叶林",
        91: "开阔混交林", 92: "闭阔混交林", 120: "灌木地", 130: "草地", 150: "稀疏植被",
        180: "湿地", 190: "不透水表面", 200: "裸地", 210: "水体", 220: "永久性冰雪",
    },
}

PRESET_SCHEMES_EN = {
    "CLCD": {
        1: "Cropland", 2: "Forest", 3: "Shrub", 4: "Grassland", 5: "Water",
        6: "Snow/Ice", 7: "Barren", 8: "Impervious", 9: "Wetland",
    },
    "CNLUCC_L1": {
        1: "Cropland", 2: "Forest", 3: "Grassland", 4: "Water Body", 5: "Built-up Land", 6: "Unused Land",
    },
    "GLC_FCS30D": {
        1: "Cropland", 2: "Forest", 3: "Shrubland", 4: "Grassland", 5: "Wetland",
        6: "Impervious", 7: "Bare Land", 8: "Water Body", 9: "Snow & Ice",
        10: "Rainfed Cropland", 20: "Irrigated Cropland", 120: "Shrubland",
        130: "Grassland", 150: "Sparse Veg", 180: "Wetland", 190: "Impervious",
        200: "Bare Land", 210: "Water Body", 220: "Snow & Ice",
    },
}


def get_active_class_dict() -> dict:
    bank = PRESET_SCHEMES_EN if PLOT_LANG.upper() == "EN" else PRESET_SCHEMES_ZH
    base = dict(bank.get(CLASS_SCHEME.upper(), {}))
    base.update(CUSTOM_CLASS_DICT)
    return base


def run_stage1_extract():
    """阶段 1：调用 ArcPy 按分区循环裁剪并导出 Combine 转移计数 CSV。"""
    import arcpy
    from arcpy.sa import ExtractByMask, Combine

    os.makedirs(TRANS_CSV_FOLDER, exist_ok=True)
    arcpy.env.overwriteOutput = True
    arcpy.env.addOutputsToMap = False

    if arcpy.CheckExtension("Spatial") == "Available":
        arcpy.CheckOutExtension("Spatial")
    else:
        raise RuntimeError("阶段 1 提取需要 ArcGIS Spatial Analyst 扩展模块许可。")

    try:
        f_objs = [f for f in arcpy.ListFields(REGION_SHP_PATH) if f.name.lower() == REGION_CODE_FIELD.lower()]
        if not f_objs:
            raise ValueError(f"在 {REGION_SHP_PATH} 中未找到分区字段: {REGION_CODE_FIELD}")
        actual_fld = f_objs[0].name
        is_str = (f_objs[0].type == "String")

        regions = sorted(list({row[0] for row in arcpy.da.SearchCursor(REGION_SHP_PATH, [actual_fld]) if row[0] is not None}))
        print(f"[Stage 1] 共识别出 {len(regions)} 个分区单元，节点年份: {YEARS_TO_PROCESS}")

        delim_fld = arcpy.AddFieldDelimiters(REGION_SHP_PATH, actual_fld)
        for reg in regions:
            safe_reg = re.sub(r"[^A-Za-z0-9_\u4e00-\u9fa5-]", "", str(reg))
            where = f"{delim_fld} = '{reg}'" if is_str else f"{delim_fld} = {reg}"
            lyr_name = f"tmp_reg_lyr_{safe_reg}"
            arcpy.management.MakeFeatureLayer(REGION_SHP_PATH, lyr_name, where)

            try:
                for i in range(len(YEARS_TO_PROCESS) - 1):
                    y1, y2 = YEARS_TO_PROCESS[i], YEARS_TO_PROCESS[i + 1]
                    r1_path = os.path.join(RASTER_FOLDER, RASTER_NAME_TPL.format(year=y1))
                    r2_path = os.path.join(RASTER_FOLDER, RASTER_NAME_TPL.format(year=y2))
                    if not (os.path.exists(r1_path) and os.path.exists(r2_path)):
                        print(f"  [缺失跳过] {r1_path} 或 {r2_path}")
                        continue

                    clip1 = ExtractByMask(r1_path, lyr_name)
                    clip2 = ExtractByMask(r2_path, lyr_name)
                    comb  = Combine([clip1, clip2])

                    out_csv_name = f"Trans_{safe_reg}_{y1}_{y2}.csv"
                    arcpy.conversion.TableToTable(comb, TRANS_CSV_FOLDER, out_csv_name)
                    print(f"  [导出成功] {out_csv_name}")
                    del clip1, clip2, comb
            except Exception as e:
                print(f"  [错误] 分区 {reg} 处理异常: {e}")
            finally:
                if arcpy.Exists(lyr_name):
                    arcpy.management.Delete(lyr_name)
    finally:
        arcpy.CheckInExtension("Spatial")


def draw_transition_heatmap(pivot_df: pd.DataFrame, reg: str, y1: str, y2: str, save_path: str):
    """绘制 95% 分位数抗极值拉伸的高分辨率转移矩阵热力图。"""
    is_en = (PLOT_LANG.upper() == "EN")
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"] if is_en else ["SimHei", "Microsoft YaHei", "Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    pivot_df = pivot_df.astype(np.int64)
    valid_vals = pivot_df.values[pivot_df.values > 0]
    vmin = int(valid_vals.min()) if len(valid_vals) > 0 else 0
    vmax = float(np.percentile(valid_vals, 95)) if len(valid_vals) > 0 else 1.0
    if vmax <= vmin:
        vmax = vmin + 1.0

    n_rows, n_cols = pivot_df.shape
    fig_w = min(20.0, max(8.5, 5.5 + n_cols * 0.85))
    fig_h = min(16.0, max(6.5, 4.5 + n_rows * 0.75))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    cbar_label = "Pixel Count" if is_en else "转移像元数量"
    sns.heatmap(
        pivot_df,
        ax=ax,
        annot=True,
        fmt="d",
        cmap=COLORMAP_NAME,
        vmin=vmin,
        vmax=vmax,
        robust=True,
        linewidths=0.8,
        linecolor="white",
        annot_kws={"size": 11 if max(n_rows, n_cols) <= 10 else 8.5, "ha": "center", "va": "center"},
        cbar_kws={"label": cbar_label, "shrink": 0.82, "pad": 0.02},
    )

    title_txt = f"{reg} Land Cover Transition Matrix ({y1}–{y2})" if is_en else f"{reg} 土地利用转移矩阵 ({y1}–{y2})"
    ax.set_title(title_txt, fontsize=15, fontweight="bold", pad=16)
    ax.set_xlabel(f"To Class ({y2})" if is_en else f"期末地类 ({y2})", fontsize=12.5, labelpad=10)
    ax.set_ylabel(f"From Class ({y1})" if is_en else f"期初地类 ({y1})", fontsize=12.5, labelpad=10)
    ax.set_xticklabels(ax.get_xticklabels(), fontsize=10, rotation=40, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), fontsize=10, rotation=0)

    plt.tight_layout(pad=1.5)
    plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def run_stage2_plot_and_excel():
    """阶段 2：读取转移明细 CSV，生成 600 DPI 热力图与多区域长表汇总 Excel。"""
    os.makedirs(os.path.dirname(os.path.abspath(SUMMARY_EXCEL_PATH)), exist_ok=True)
    class_dict = get_active_class_dict()

    all_files = sorted([
        f for f in glob.glob(os.path.join(TRANS_CSV_FOLDER, "Trans_*.csv"))
        if not os.path.basename(f).startswith("~$")
    ])
    if not all_files:
        print(f"[Stage 2] 未在 {TRANS_CSV_FOLDER} 中找到任何 Trans_*.csv 文件！")
        return

    all_data_list = []
    for file_path in all_files:
        fname = os.path.basename(file_path)
        m = re.match(r"^Trans_(.+)_(\d{4})_(\d{4})\.csv$", fname, re.IGNORECASE)
        if not m:
            continue
        reg, y1, y2 = m.group(1), m.group(2), m.group(3)

        try:
            df = pd.read_csv(file_path, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding="gb18030")

        count_cols = [c for c in df.columns if "count" in c.lower() or "计" in c]
        if not count_cols:
            continue
        count_col = count_cols[0]
        data_cols = [c for c in df.columns if c != count_col and "oid" not in c.lower() and "value" != c.lower()]
        if len(data_cols) < 2:
            continue
        col_from, col_to = data_cols[-2], data_cols[-1]

        df = df[~df[col_from].isin(EXCLUDE_CODES) & ~df[col_to].isin(EXCLUDE_CODES)].copy()
        if df.empty:
            continue

        df["From_Class"] = df[col_from].map(lambda x: class_dict.get(int(x), f"Class_{int(x)}"))
        df["To_Class"]   = df[col_to].map(lambda x: class_dict.get(int(x), f"Class_{int(x)}"))
        df["Region"]     = reg
        df["Period"]     = f"{y1}-{y2}"
        df["Count"]      = pd.to_numeric(df[count_col], errors="coerce").fillna(0).astype(np.int64)

        sub_df = df[["Region", "Period", "From_Class", "To_Class", "Count"]]
        all_data_list.append(sub_df)

        pivot_df = sub_df.pivot_table(index="From_Class", columns="To_Class", values="Count", aggfunc="sum", fill_value=0)
        # 确保行列标签集合对称对齐
        union_labels = sorted(list(set(pivot_df.index) | set(pivot_df.columns)))
        pivot_df = pivot_df.reindex(index=union_labels, columns=union_labels, fill_value=0)

        plot_out = os.path.join(TRANS_CSV_FOLDER, f"Heatmap_{reg}_{y1}_{y2}.png")
        draw_transition_heatmap(pivot_df, reg, y1, y2, plot_out)
        print(f"  [热力图已保存] {plot_out} ({PLOT_DPI} DPI)")

    if all_data_list:
        final_df = pd.concat(all_data_list, ignore_index=True)
        final_df = final_df.groupby(["Region", "Period", "From_Class", "To_Class"], as_index=False)["Count"].sum()
        final_df.to_excel(SUMMARY_EXCEL_PATH, index=False, engine="openpyxl")
        print(f"\n[汇总完成] 多期跨区域转移总表已导出至: {SUMMARY_EXCEL_PATH}")


if __name__ == "__main__":
    stage = RUN_STAGE.strip().upper()
    if stage in ("BOTH", "EXTRACT_ONLY"):
        run_stage1_extract()
    if stage in ("BOTH", "PLOT_ONLY"):
        run_stage2_plot_and_excel()
