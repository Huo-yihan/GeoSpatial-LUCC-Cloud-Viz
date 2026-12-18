#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : plot_rank_size_log_asymptote.py
Category      : 01_lucc_transition_and_plotting (土地利用转移矩阵与学术可视化)
Universality  : ★★★ 100% 通用级 (已完成规模指标列、分组列、自适应纵轴上限与中英双语标注泛化)
Summary       : 城市与经济地理学经典“位序-规模法则（Rank-Size Rule / Zipf's Law）”双对数 OLS 回归拟合
                及头部/中部/尾部三分位渐近虚线双向箭头出版级绘图工具（无上右边框期刊三线风，300/600 DPI）。
                【泛化改进】已将原绑定的 `网络关注度（万次）`、`区域` 及固定 `y_max=3.0` 全部升级为顶部可配置参数
                `VALUE_COLUMN`、`GROUP_COLUMN` 与自适应纵轴范围（亦支持跨子图统一固定纵轴上限以便并排对比），
                通用于城市人口、夜间灯光总量、GDP、企业规模、碳排放或网络关注度等任意位序-规模检验。
Dependencies  : 纯开源 Python 3.x (pandas, numpy, scipy, matplotlib, openpyxl) —— 无需安装 ArcGIS
Input         : 包含规模数值列（及可选区域分组列）的 Excel (.xlsx) 或 CSV (.csv) 表格
Output        : 全样本及各分组子样本的位序-规模双对数回归拟合图 (.png)
================================================================================
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress

# ==================== 【用户参数配置区】（修改此处即可适配任意位序-规模指标） ====================
INPUT_TABLE_PATH = r"./data/input/city_scale_data.xlsx"     # 输入数据表路径 (自动兼容 .xlsx, .xls, .csv)
OUTPUT_FIG_DIR   = r"./data/output/rank_size_plots"         # 图片输出目录

VALUE_COLUMN     = "GDP"                                    # 规模指标列名 (如 "GDP", "Population", "NightLight"；须 > 0)
GROUP_COLUMN     = "Region"                                 # 可选分组出图列名 (如 "Region" 自动为每个组单独出一张子图；若无需分组设为 None)
TARGET_GROUPS    = None                                     # None: 自动遍历 GROUP_COLUMN 全部类别；或指定列表如 ["东部", "中部", "西部"]

PLOT_LANG        = "ZH"                                     # 图表语言: "ZH" (头部/中部/尾部) 或 "EN" (Head / Middle / Tail)
CUSTOM_X_LABEL   = None                                     # 自定义横轴标题 (None 则自动生成 "log10(Rank)" / "位序对数 log10(Rank)")
CUSTOM_Y_LABEL   = None                                     # 自定义纵轴标题 (None 则自动根据 VALUE_COLUMN 生成)
FIXED_Y_MAX      = None                                     # None: 根据全表数据自动推算统一纵轴上限；或填固定值(如 4.5)锁定多子图完全同轴
EXPORT_DPI       = 600                                      # 导出图片分辨率 (DPI)
# ================================================================================================


def load_input_table(path_str: str) -> pd.DataFrame:
    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"未找到输入数据表: {path_str}")
    if p.suffix.lower() == ".csv":
        try:
            return pd.read_csv(p, encoding="utf-8")
        except UnicodeDecodeError:
            return pd.read_csv(p, encoding="gb18030")
    return pd.read_excel(p)


def divide_tertiles(n: int) -> tuple:
    return int(np.ceil(n / 3.0)), int(np.ceil(2.0 * n / 3.0))


def plot_rank_size_subset(data: pd.DataFrame, val_col: str, file_tag: str, out_dir: Path, unified_ymax: float):
    is_en = (PLOT_LANG.upper() == "EN")
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"] if is_en else ["SimHei", "Microsoft YaHei", "Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["mathtext.fontset"] = "cm"

    sub = data[data[val_col] > 0].sort_values(by=val_col, ascending=False).reset_index(drop=True)
    if len(sub) < 4:
        print(f"  [跳过] {file_tag}: 有效正值样本数不足 4 个 (当前 {len(sub)} 个)")
        return

    sub["_rank"] = sub.index + 1
    log_rank = np.log10(sub["_rank"].values.astype(np.float64))
    log_val  = np.log10(sub[val_col].values.astype(np.float64))

    slope, intercept, r_value, p_value, _ = linregress(log_rank, log_val)
    fit_line = slope * log_rank + intercept

    head_end, mid_end = divide_tertiles(len(sub))
    head_mask = sub["_rank"].values <= head_end
    mid_mask  = (sub["_rank"].values > head_end) & (sub["_rank"].values <= mid_end)

    fig, ax = plt.subplots(figsize=(5.4, 4.2))
    ax.scatter(log_rank, log_val, color="#0f172a", s=22, alpha=0.88, zorder=5)
    ax.plot(log_rank, fit_line, color="#0f172a", linestyle="--", linewidth=1.25, zorder=4)

    head_div_x = float(log_rank[head_mask][-1]) if np.any(head_mask) else 0.0
    mid_div_x  = float(log_rank[mid_mask][-1]) if np.any(mid_mask) else 0.0

    y_min = float(min(log_val.min(), fit_line.min()))
    y_span = max(unified_ymax - y_min, 0.5)
    horiz_y = unified_ymax - 0.06 * y_span
    text_y  = horiz_y + 0.02 * y_span

    for div_x in (head_div_x, mid_div_x):
        if div_x > 0:
            div_y = slope * div_x + intercept
            ax.plot([div_x, div_x], [div_y, horiz_y], color="#334155", linestyle=":", linewidth=0.9)

    tier_labels = ("Head", "Middle", "Tail") if is_en else ("头部", "中部", "尾部")
    segments = [
        (float(log_rank.min()), head_div_x, tier_labels[0]),
        (head_div_x, mid_div_x, tier_labels[1]),
        (mid_div_x, float(log_rank.max()), tier_labels[2]),
    ]
    for x0, x1, lbl in segments:
        if x1 > x0:
            ax.annotate(
                "", xy=(x0, horiz_y), xytext=(x1, horiz_y),
                arrowprops=dict(arrowstyle="<->", color="#1e293b", lw=0.9, ls=":"),
            )
            ax.text((x0 + x1) / 2.0, text_y, lbl, ha="center", va="bottom", fontsize=10)

    sign_chr = "+" if intercept >= 0 else "-"
    eq_text = (
        f"$\\log_{{10}}(Y) = {slope:.4f}\\,\\log_{{10}}(R) {sign_chr} {abs(intercept):.3f}$\n"
        f"$R^2 = {r_value**2:.4f},\\; N = {len(sub)}$"
    )
    ax.text(
        0.05, 0.07, eq_text, transform=ax.transAxes, fontsize=9.8,
        ha="left", va="bottom",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#e2e8f0", alpha=0.9),
    )

    x_lbl = CUSTOM_X_LABEL or ("Rank (log10)" if is_en else "位序对数 $\\log_{10}(\\mathrm{Rank})$")
    y_lbl = CUSTOM_Y_LABEL or (f"{val_col} (log10)" if is_en else f"{val_col}对数 $\\log_{{10}}(\\mathrm{{Size}})$")
    ax.set_xlabel(x_lbl, fontsize=11)
    ax.set_ylabel(y_lbl, fontsize=11)
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(y_min - 0.08 * y_span, unified_ymax + 0.06 * y_span)

    out_file = out_dir / f"{file_tag}.png"
    fig.savefig(out_file, dpi=EXPORT_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [已保存] {out_file} (Zipf 斜率 q = {abs(slope):.4f}, R² = {r_value**2:.4f})")


def main():
    out_dir = Path(OUTPUT_FIG_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_input_table(INPUT_TABLE_PATH)
    if VALUE_COLUMN not in df.columns:
        raise KeyError(f"在数据表中未找到规模指标列 '{VALUE_COLUMN}'，可用列名: {list(df.columns)}")

    df[VALUE_COLUMN] = pd.to_numeric(df[VALUE_COLUMN], errors="coerce")
    df = df.dropna(subset=[VALUE_COLUMN])
    df = df[df[VALUE_COLUMN] > 0].copy()

    # 计算全局自适应统一纵轴上限，保证各分组子图纵坐标尺度可直接并排对比
    global_log_max = float(np.log10(df[VALUE_COLUMN].max()))
    global_log_min = float(np.log10(df[VALUE_COLUMN].min()))
    auto_ymax = global_log_max + max(0.22 * (global_log_max - global_log_min), 0.35)
    unified_ymax = float(FIXED_Y_MAX) if FIXED_Y_MAX is not None else auto_ymax

    if GROUP_COLUMN and GROUP_COLUMN in df.columns:
        groups = TARGET_GROUPS if TARGET_GROUPS else list(df[GROUP_COLUMN].dropna().unique())
        for grp in groups:
            sub = df[df[GROUP_COLUMN] == grp]
            safe_grp = re.sub(r"[^A-Za-z0-9_\u4e00-\u9fa5-]", "_", str(grp))
            plot_rank_size_subset(sub, VALUE_COLUMN, f"rank_size_{safe_grp}", out_dir, unified_ymax)

    plot_rank_size_subset(df, VALUE_COLUMN, "rank_size_total", out_dir, unified_ymax)
    print("\n位序-规模双对数回归出图全部完成！")


if __name__ == "__main__":
    main()
