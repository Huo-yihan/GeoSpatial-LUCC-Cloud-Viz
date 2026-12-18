#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : plot_5yr_alluvial_sankey_plotly.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (支持任意周期跨度如 5年/10年、中英文生态色系与未匹配类别自动配色)
Summary       : 多期连续逐年多级冲积桑基图（Multi-Step Alluvial Diagram，如 2000→2001→2002→2003→2004→2005）
                生成器。将连续 N 年的逐年转移矩阵串联在同一张多列轨迹图中，直观呈现地类在多年间的连续演变链条；
                内置中英文双语标准生态地类配色（未在字典中的自定义地类自动分配高辨识度色板，绝不报错），
                且节点不透明度随时间推进渐进加深。
Dependencies  : 纯开源 Python 3.x (pandas, plotly) —— 无需安装 ArcGIS
Input         : 逐年转移矩阵 Transition_YYYY_to_YYYY.csv 所在文件夹
Output        : 多级连续冲积桑基图 (YYYY_YYYY_alluvial.html)
================================================================================
"""

import os
import re
import warnings
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

warnings.filterwarnings("ignore", category=UserWarning)
os.environ["PYTHONUTF8"] = "1"

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
CSV_INPUT_DIR     = r"./data/output/transition_matrices"     # 存放逐年 Transition_Y1_to_Y2.csv 的文件夹
HTML_OUT_DIR      = r"./data/output/alluvial_multistep"      # 多级冲积图输出文件夹

START_YEARS       = [1990, 1995, 2000, 2005, 2010, 2015]     # 每个多级图的起始年份列表
WINDOW_SPAN_YEARS = 5                                        # 每张图串联的连续年数 (默认 5 年，即 start_y -> start_y+5)
INCLUDE_UNCHANGED = False                                    # False: 仅展示发生地类变化的纯粹流转; True: 包含未变化对角线流量

PIXEL_AREA_KM2    = None                                     # 设为单像元面积 (如 0.0009) 自动换算 km²；None 则显示像元数
PLOT_LANG         = "ZH"                                     # 图表语言: "ZH" 或 "EN"

# 可选：若 CSV 内为数字编码，在此映射为可读名称；除此之外内置中英生态色板会自动匹配上色
CLASS_NAME_MAP    = {}
# ====================================================================================

# 内置中英文通用生态地类标准 RGB 底色库（未命中类别自动按哈希分配调色板颜色）
ECOLOGY_RGB_BANK = {
    "耕地": (34, 139, 34), "Cropland": (34, 139, 34), "Cultivated Land": (34, 139, 34),
    "森林": (0, 100, 0), "林地": (0, 100, 0), "Forest": (0, 100, 0),
    "草地": (124, 205, 50), "Grassland": (124, 205, 50),
    "灌木": (189, 155, 105), "灌木地": (189, 155, 105), "Shrub": (189, 155, 105), "Shrubland": (189, 155, 105),
    "水体": (14, 165, 233), "水域": (14, 165, 233), "Water": (14, 165, 233), "Water Body": (14, 165, 233),
    "湿地": (30, 64, 175), "Wetland": (30, 64, 175),
    "不透水面": (220, 38, 38), "建设用地": (220, 38, 38), "Impervious": (220, 38, 38), "Artifical Surface": (220, 38, 38),
    "裸地": (217, 119, 6), "沙地": (217, 119, 6), "Barren": (217, 119, 6), "Bare Land": (217, 119, 6),
    "冰雪": (148, 163, 184), "Snow/Ice": (148, 163, 184), "Snow and Ice": (148, 163, 184),
}

FALLBACK_PALETTE = [
    (15, 118, 110), (3, 105, 161), (180, 83, 9), (126, 34, 206),
    (190, 18, 60), (67, 56, 202), (21, 128, 61), (100, 116, 139),
]


def map_label(raw_val) -> str:
    s = str(raw_val).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return CLASS_NAME_MAP.get(s, CLASS_NAME_MAP.get(raw_val, s))


def get_class_rgb(cls_name: str, idx_fallback: int) -> tuple:
    if cls_name in ECOLOGY_RGB_BANK:
        return ECOLOGY_RGB_BANK[cls_name]
    return FALLBACK_PALETTE[idx_fallback % len(FALLBACK_PALETTE)]


def load_period_flows(start_y: int, span: int):
    needed = [os.path.join(CSV_INPUT_DIR, f"Transition_{y-1}_to_{y}.csv") for y in range(start_y + 1, start_y + span + 1)]
    if not all(os.path.exists(p) for p in needed):
        return None

    res = []
    for offset, p in enumerate(needed):
        y1, y2 = start_y + offset, start_y + offset + 1
        df = pd.read_csv(p, index_col=0)
        df.index = [map_label(i) for i in df.index]
        df.columns = [map_label(c) for c in df.columns]

        long = df.stack().rename_axis(["from_cls", "to_cls"]).reset_index(name="val")
        long["val"] = pd.to_numeric(long["val"], errors="coerce").fillna(0.0)
        if not INCLUDE_UNCHANGED:
            long = long[long["from_cls"] != long["to_cls"]]
        long = long[long["val"] > 0].copy()
        if PIXEL_AREA_KM2 is not None:
            long["val"] = long["val"] * float(PIXEL_AREA_KM2)
        res.append((y1, y2, long))
    return res


def build_alluvial_one_period(period_data: list, start_y: int, span: int):
    all_nodes = []
    unique_classes = []
    for y1, y2, long_df in period_data:
        for cls in pd.concat([long_df["from_cls"], long_df["to_cls"]]).unique():
            if cls not in unique_classes:
                unique_classes.append(cls)
            all_nodes.append(f"{cls}({y1})")
            all_nodes.append(f"{cls}({y2})")

    all_nodes = list(dict.fromkeys(all_nodes))
    if not all_nodes:
        return
    node_map = {n: i for i, n in enumerate(all_nodes)}
    cls_rgb_map = {c: get_class_rgb(c, idx) for idx, c in enumerate(unique_classes)}

    node_colors = []
    for n in all_nodes:
        cls, yr_part = n.rsplit("(", 1)
        yr = int(yr_part[:-1])
        alpha = round(0.35 + 0.60 * (yr - start_y) / max(span, 1), 3)
        r, g, b = cls_rgb_map[cls]
        node_colors.append(f"rgba({r},{g},{b},{alpha})")

    source, target, value = [], [], []
    for y1, y2, long_df in period_data:
        flow = long_df.groupby(["from_cls", "to_cls"], as_index=False)["val"].sum()
        for _, row in flow.iterrows():
            source.append(node_map[f"{row['from_cls']}({y1})"])
            target.append(node_map[f"{row['to_cls']}({y2})"])
            value.append(float(row["val"]))

    if not value:
        return

    vmin, vmax = min(value), max(value)
    link_colors = []
    for v in value:
        ratio = (v - vmin) / (vmax - vmin + 1e-9)
        link_colors.append(f"rgba({int(ratio*230)},55,{int((1-ratio)*230)},0.65)")

    is_en = (PLOT_LANG.upper() == "EN")
    unit_lbl = ("Area (km²)" if is_en else "流转面积 (km²)") if PIXEL_AREA_KM2 else ("Pixels" if is_en else "像元数")
    val_fmt = ",.2f" if PIXEL_AREA_KM2 else ",.0f"
    end_y = start_y + span
    title_txt = f"{start_y} → {end_y} Multi-Year Land Cover Alluvial Trajectory" if is_en else f"{start_y} → {end_y} 连续逐年多级冲积流转图"

    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="#1e293b", width=0.5),
            label=all_nodes,
            color=node_colors,
        ),
        link=dict(
            source=source,
            target=target,
            value=value,
            color=link_colors,
            hovertemplate=f"%{{source.label}} → %{{target.label}}<br />{unit_lbl}: %{{value:{val_fmt}}}<extra></extra>",
        ),
    )])

    fig.update_layout(title=title_txt, font_size=11, height=700)
    out_file = os.path.join(HTML_OUT_DIR, f"{start_y}_{end_y}_alluvial.html")
    fig.write_html(out_file)
    print(f"  [已生成] {out_file}")


if __name__ == "__main__":
    os.makedirs(HTML_OUT_DIR, exist_ok=True)
    for sy in START_YEARS:
        pdata = load_period_flows(sy, WINDOW_SPAN_YEARS)
        if pdata:
            build_alluvial_one_period(pdata, sy, WINDOW_SPAN_YEARS)
        else:
            print(f"  [跳过] 区间 {sy}->{sy+WINDOW_SPAN_YEARS} 缺少部分连续年份的 Transition CSV")
    print("全部多级冲积桑基图生成完毕！")
