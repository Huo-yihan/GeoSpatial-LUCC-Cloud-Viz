#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : plot_annual_sankey_plotly.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (纯开源 Python 免 ArcGIS，自适应任意分类标签与面积换算)
Summary       : 基于 Plotly 的跨期纯粹土地利用流转交互式桑基图（Sankey Diagram）批量生成器。
                读取 `Transition_Y1_to_Y2.csv` 转移矩阵，自动剔除对角线上未发生变化的像元，
                支持可选数字编码转地类名称映射及像元数转实际平方公里（`PIXEL_AREA_KM2`），
                按流转规模自动赋予蓝→红冷暖渐变高亮色带，输出可交互 HTML 网页图表。
Dependencies  : 纯开源 Python 3.x (pandas, plotly) —— 无需安装 ArcGIS
Input         : Transition_YYYY_to_YYYY.csv 转移矩阵所在目录
Output        : 逐期交互式桑基图 (YYYY_YYYY_sankey.html)
================================================================================
"""

import os
import re
import glob
import warnings
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

warnings.filterwarnings("ignore", category=UserWarning)
os.environ["PYTHONUTF8"] = "1"

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
CSV_INPUT_DIR   = r"./data/output/transition_matrices"   # 存放 Transition_Y1_to_Y2.csv 的文件夹
HTML_OUT_DIR    = r"./data/output/sankey_annual"         # 输出交互式 HTML 桑基图目录

# 可选：若 CSV 行列仍是数字编码 (如 "1", "2")，可在此映射为显示名称；若 CSV 已是地类名则留空 {}
CLASS_NAME_MAP  = {
    # "1": "耕地", "2": "森林", "4": "草地", "8": "建设用地"
}

# 数值单位换算：设为 None 则直接显示原始像元数；若设为单像元面积 (如 30m 栅格填 0.0009) 则自动换算为 km²
PIXEL_AREA_KM2  = None
MIN_FLOW_FILTER = 0                                      # 过滤极微小噪点流转的最小像元/面积阈值 (0 表示保留全部真实流转)
PLOT_LANG       = "ZH"                                   # 图表语言: "ZH" (中文) 或 "EN" (英文)
# ====================================================================================


def parse_year_pair(fname: str):
    m = re.search(r"Transition_(\d{4})_to_(\d{4})", Path(fname).stem, re.IGNORECASE)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def map_label(raw_val) -> str:
    s = str(raw_val).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return CLASS_NAME_MAP.get(s, CLASS_NAME_MAP.get(raw_val, s))


def sankey_one_pair(csv_path: str):
    y1, y2 = parse_year_pair(csv_path)
    if y1 is None:
        return

    df = pd.read_csv(csv_path, index_col=0)
    df.index = [map_label(idx) for idx in df.index]
    df.columns = [map_label(col) for col in df.columns]

    long = (
        df.stack()
        .rename_axis(["from_cls", "to_cls"])
        .reset_index(name="val")
    )
    long["val"] = pd.to_numeric(long["val"], errors="coerce").fillna(0.0)
    # 仅保留真正发生地类转换的非对角线流向
    long = long[(long["from_cls"] != long["to_cls"]) & (long["val"] > 0)].copy()

    if PIXEL_AREA_KM2 is not None:
        long["val"] = long["val"] * float(PIXEL_AREA_KM2)

    long = long[long["val"] > float(MIN_FLOW_FILTER)]
    if long.empty:
        print(f"  [跳过] {y1} -> {y2}: 无非对角线地类流转")
        return

    flow = (
        long.groupby(["from_cls", "to_cls"], as_index=False)["val"]
        .sum()
        .sort_values("val", ascending=False)
    )

    left_nodes  = [f"{n} ({y1})" for n in dict.fromkeys(flow["from_cls"])]
    right_nodes = [f"{n} ({y2})" for n in dict.fromkeys(flow["to_cls"])]
    all_nodes   = left_nodes + right_nodes
    node_map    = {n: i for i, n in enumerate(all_nodes)}

    vmin, vmax = float(flow["val"].min()), float(flow["val"].max())
    link_colors = []
    for v in flow["val"]:
        ratio = (v - vmin) / (vmax - vmin + 1e-9)
        r_c, g_c, b_c = int(ratio * 235), 55, int((1.0 - ratio) * 235)
        link_colors.append(f"rgba({r_c},{g_c},{b_c},0.68)")

    is_en = (PLOT_LANG.upper() == "EN")
    unit_lbl = ("Area (km²)" if is_en else "流转面积 (km²)") if PIXEL_AREA_KM2 else ("Pixels" if is_en else "流转像元数")
    val_fmt  = ",.2f" if PIXEL_AREA_KM2 else ",.0f"
    title_txt = f"{y1} → {y2} Land Cover Transition Flows" if is_en else f"{y1} → {y2} 土地利用纯粹流转桑基图"

    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=16,
            thickness=20,
            line=dict(color="#1e293b", width=0.6),
            label=all_nodes,
            color="rgba(148, 163, 184, 0.75)",
        ),
        link=dict(
            source=[node_map[f"{c} ({y1})"] for c in flow["from_cls"]],
            target=[node_map[f"{c} ({y2})"] for c in flow["to_cls"]],
            value=flow["val"],
            color=link_colors,
            hovertemplate=f"%{{source.label}} → %{{target.label}}<br />{unit_lbl}: %{{value:{val_fmt}}}<extra></extra>",
        ),
    )])

    fig.update_layout(title=title_txt, font_size=12, height=620)
    out_file = os.path.join(HTML_OUT_DIR, f"{y1}_{y2}_sankey.html")
    fig.write_html(out_file)
    print(f"  [已生成] {out_file}")


if __name__ == "__main__":
    os.makedirs(HTML_OUT_DIR, exist_ok=True)
    csv_list = sorted(glob.glob(os.path.join(CSV_INPUT_DIR, "Transition_*_to_*.csv")))
    if not csv_list:
        print(f"未在 {CSV_INPUT_DIR} 中找到任何 Transition_*_to_*.csv 文件！")
    for c_path in csv_list:
        sankey_one_pair(c_path)
    print("全部单期流转桑基图生成完毕！")
