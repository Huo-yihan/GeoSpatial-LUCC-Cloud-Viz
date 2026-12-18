<div align="center">

# 📊 GeoSpatial-LUCC-Cloud-Viz

**🌐 Language / 语言切换**: **简体中文** | [**English Version (`README_EN.md`)**](./README_EN.md)

**零内存溢出的大尺度土地利用转移矩阵、600 DPI 期刊热力图/桑基图/位序规模图与 GEE 云端遥感一键导出工具箱**

[![Python](https://img.shields.io/badge/Python-3.9%2B-1e3a5f?logo=python&logoColor=white)](https://www.python.org/)
[![No ArcGIS Needed](https://img.shields.io/badge/10%2F11_Scripts-100%25_Pure_Open_Source_(No_ArcGIS)-0f766e)]()
[![Visualization](https://img.shields.io/badge/Plots-600_DPI_Seaborn_%7C_Interactive_Plotly_%7C_Zipf_OLS-0284c7)]()
[![Google Earth Engine](https://img.shields.io/badge/Cloud-GEE_JS_%26_Zero--Click_Python_API-d97706?logo=googleearth&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

[为什么需要这个库](#-为什么需要这个库) •
[零基础 3 分钟快速上手](#-零基础-3-分钟快速上手免安装-arcgis) •
[按出图与数据需求找脚本](#-场景速查字典想画什么图导什么数据) •
[11 个脚本全集与实例](#-11-个脚本实战指南场景--用法--输出) •
[常见问题 FAQ](#-新手常见问题与避坑指南-faq)

</div>

---

## 💡 为什么需要这个库？

在土地利用变化（LUCC）、城市与区域经济、生态修复评估以及气候经济学论文中，研究者经常卡在三个痛点上：
1. **30 米大图算转移矩阵直接内存溢出崩溃**：全国或大流域一张 30m 土地利用栅格有数十亿像元，常规 Python 或 GIS 工具直接读入内存瞬间卡死报错 `MemoryError`；
2. **期刊图表调格式耗时极长**：转移矩阵对角线（未变化像元）数值太大，普通热力图画出来除了对角线全是白茫茫一片；手动拼 5 年连续演变桑基图或带三分位渐近箭头的城市位序-规模图（Zipf's Law）更是繁琐；
3. **GEE 网页端手点几百次 `RUN` 点到手酸**：在 Google Earth Engine 导出 35 年逐年或 420 个月气候数据时，网页右侧 `Tasks` 面板必须人工一个个点 `RUN` 再点确认。

**`GeoSpatial-LUCC-Cloud-Viz` 将这三大场景封装成了“改顶部几行参数即可出图/导出”的标准化工具箱**：
- **纯开源零门槛（11 个脚本中 10 个完全不需要安装 ArcGIS）**：采用 `2048×2048` 瓦片流式分块算法（兼容 `Rasterio` 与 `ArcPy` 双引擎），普通 16G 内存笔记本也能轻松跑完大尺度 30m 转移矩阵与 30 年变化频次图；
- **开箱即得 600 DPI 顶刊级中英双语图表**：内置武大 **CLCD**、中科院 **CNLUCC** 与 **GLC_FCS30D** 地类字典，支持 `PLOT_LANG = "ZH"` / `"EN"` 一键切换中文核心期刊与英文 SCI 期刊图表标注；热力图自带 **95% 分位数抗极值拉伸**，让非对角线真实流转细节清晰浮现；
- **GEE Python 免点击全自动云端提交**：同时提供网页 `.js` 版与本地 `.py` 自动提交版——支持直接填 `[西经, 南纬, 东经, 北纬]` 经纬度框，3 秒钟自动向 Google Drive 提交完几十年气候或 30m 土地覆被导出任务。

---

## 🚀 零基础 3 分钟快速上手（免安装 ArcGIS）

### 第一步：一行命令配好开源 Python 环境

如果你电脑上没有 ArcGIS（或者只想跑本库的可视化出图、分块转移矩阵和 GEE 云端导出），打开 Anaconda Prompt / 终端执行以下两行命令即可装齐所有依赖：

```bash
conda create -n lucc_viz python=3.10 numpy pandas scipy matplotlib seaborn plotly openpyxl rasterio geopandas earthengine-api -c conda-forge -y
conda activate lucc_viz
```
*(注：若你电脑已装有 ArcGIS Pro，也可以直接在 `ArcGIS -> Python Command Prompt` 中额外运行一行 `pip install plotly seaborn earthengine-api` 即可通吃全部功能！)*

### 第二步：按标准摆放数据目录

解压仓库后，在根目录建立 `data/input` 放入你的栅格、表格或压缩包（`.gitignore` 已自动保护 `data/` 防止大文件误上传 GitHub）：

```text
GeoSpatial-LUCC-Cloud-Viz/
├── data/
│   ├── input/                         👈 放入你的多期土地利用 .tif、城市指标 .xlsx 或原始 .zip/.rar 包
│   └── output/                        👈 脚本自动创建，转移矩阵 CSV、600 DPI 热力图、交互桑基图都在这里！
├── 01_lucc_transition_and_plotting/   # 转移矩阵、变化频次、600 DPI 热力图、桑基/冲积图、位序规模图 (6 个脚本)
├── 02_gee_cloud_exporters/            # GEE TerraClimate 气候 & 30m 年度影像集导出 (JS + Python 共 4 个脚本)
└── 03_archive_batch_utilities/        # 多批次 .zip / .rar / .tar.gz 扁平化防覆盖解压合并 (1 个脚本)
```

### 第三步：修改脚本顶部的 `【用户参数配置区】`，回车出图！

本库所有脚本均已彻底剥离硬编码，打开任意脚本，**只改最顶部的配置常量**：
```python
# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
TIF_DIR        = r"./data/input/clcd_1990_2022"        # 1. 放入各年份土地利用 .tif 的文件夹
MASK_SHP_PATH  = r"./data/input/yellow_river.shp"      # 2. 研究区裁剪边界 (不裁剪整幅算就填 None)
OUT_CSV_DIR    = r"./data/output/transition_matrices"  # 3. 转移矩阵 CSV 输出文件夹
# ====================================================================================
```
紧接着运行桑基图脚本，直接读取上面生成的 CSV 一键出图：
```bash
python 01_lucc_transition_and_plotting/lucc_tiled_pairwise_transition_csv.py
python 01_lucc_transition_and_plotting/plot_annual_sankey_plotly.py
python 01_lucc_transition_and_plotting/plot_5yr_alluvial_sankey_plotly.py
```

---

## 🧭 场景速查字典：想画什么图 / 导什么数据？

| 我的科研任务与出图需求 | 直接跑这个脚本 | 目录 | 需 ArcGIS 吗？ |
| :--- | :--- | :---: | :---: |
| 30m 土地利用栅格太大读不进内存，想**分块流式算出逐年转移矩阵 CSV** | `lucc_tiled_pairwise_transition_csv.py` | `01` | **不需要**（双引擎） |
| 想按各个省/各个国家分别算跨期转移，并批量画 **600 DPI 出版级转移热力图 + Excel 总表** | `lucc_region_transition_and_heatmap.py` | `01` | 仅裁剪需，画图免 |
| 想算 30 年间**每个像元总共变过几次地类**（输出 `0 ~ N-1` 次热点栅格图） | `lucc_change_frequency_counter.py` | `01` | **不需要**（双引擎） |
| 有转移矩阵 CSV，想剔除未变化对角线，画**两期之间纯粹流转的蓝红渐变桑基图** | `plot_annual_sankey_plotly.py` | `01` | **不需要** |
| 想把连续 5 年（如 `2015→2016→...→2020`）串成一张**多级连续演变冲积桑基图** | `plot_5yr_alluvial_sankey_plotly.py` | `01` | **不需要** |
| 有城市 GDP / 人口 / 夜光 Excel 表，想画**位序-规模双对数拟合 + 头/中/尾部渐近虚线图** | `plot_rank_size_log_asymptote.py` | `01` | **不需要** |
| 想在 **GEE 网页端**一键导出全球任意区域 1958–至今的降水/气温/蒸散/干旱指数 `.tif` | `gee_terraclimate_batch_export.js` | `02` | **不需要** |
| 不想在 GEE 网页手点几百次 RUN，想用 **Python 3 秒全自动后台提交气候导出任务** | `gee_terraclimate_batch_export.py` | `02` | **不需要** |
| 想把 GEE 上任意 30m 土地利用/耕地/水体 `ImageCollection` 逐年按波段导出到云盘 | `gee_cropland_mrainland_annual_export.js` / `.py` | `02` | **不需要** |
| 下载了几十个嵌套多层子目录的 `.zip` / `.rar` / `.tar.gz` 数据包，想**防覆盖扁平化合并到一个文件夹** | `batch_unrar_auto_rename_merge.py` | `03` | **不需要** |

---

## 📖 11 个脚本实战指南（场景 + 用法 + 输出）

### 🎨 模块 01：土地利用转移矩阵与学术可视化 (`01_lucc_transition_and_plotting/`)

#### `01-1` `lucc_tiled_pairwise_transition_csv.py` — 零内存溢出！大尺度分类栅格分块转移矩阵计算器
- **🎯 应用场景举例**：你有黄河流域或全国 1990–2022 年逐年 30m CLCD 土地利用栅格（文件名里带 4 位年份即可，如 `CLCD_1990.tif`），想算出相邻每两年的像元转移交叉表，供后续画桑基图或核算退耕还林规模。
- **🛠️ 怎么修改使用**：设置 `TIF_DIR`、可选掩膜 `MASK_SHP_PATH`（不裁剪填 `None`）与输出目录 `OUT_CSV_DIR`。若想让输出的 CSV 行列直接显示中文或英文地类名，可在 `CLASS_LABELS = {1: "耕地", 2: "森林", ...}` 中填入字典（留空 `{}` 则保持数字编码）。自动识别 `ArcPy` 或纯开源 `Rasterio` 运行。
- **📄 输出结果**：在输出目录生成标准方阵 `Transition_1990_to_1991.csv` ... `Transition_2021_to_2022.csv`。

#### `01-2` `lucc_region_transition_and_heatmap.py` — 多区域转移提取 + 600 DPI 抗极值热力图 + Excel 总表
- **🎯 应用场景举例**：做跨国（如中亚五国）或跨省比较时，需要分别提取每个省在 `1990-2000`、`2000-2010`、`2010-2020` 三个十年的土地转移表，并为每个省生成一张色彩层次分明、可直接插进论文的 **600 DPI 热力图**（采用 95% 分位数色彩上限拉伸，避免对角线超大数字把其他格子全压成浅色）以及一份汇总所有省份的 Excel 工作簿。
- **🛠️ 怎么修改使用**：
  - `CLASS_SCHEME` 直接选内置预设：`"CLCD"`（武大 9 类）、`"CNLUCC_L1"`（中科院 6 大类）、`"GLC_FCS30D"`（全球精细分类）或 `"CUSTOM"`；
  - `PLOT_LANG = "ZH"` 输出中文标题坐标轴；改成 `"EN"` 一键切换英文 SCI 期刊标签（如 `From Class` / `To Class` / `Cropland`）；
  - 若已有 CSV 只想重新调配色画图，把 `RUN_STAGE` 设为 `"PLOT_ONLY"` 即可脱离 ArcGIS 纯 Python 秒出图。
- **📄 输出结果**：每分区每时段一张 `Heatmap_<区域>_<Y1>_<Y2>.png`（600 DPI）+ 全区域汇总表 `Region_LUCC_Transition_Summary.xlsx`。

#### `01-3` `lucc_change_frequency_counter.py` — 长时序像元级土地变化频次热点计数器（双引擎）
- **🎯 应用场景举例**：审稿人问：“过去 30 年里，研究区哪些地方一直在反复经历开垦-撂荒-再开垦的高频扰动，哪些地方一直保持稳定？” 本脚本逐年比对每个像素，输出一张每个像素在 30 年间**总共变过几次（`0` 到 `N-1` 次）**的热点分布栅格图。
- **🛠️ 怎么修改使用**：设置 `INPUT_TIF_FOLDER` 与 `OUTPUT_TOTAL_COUNT_TIF`。若想顺便把每两年之间“变了=1、没变=0”的逐期二值变化图也存下来，将 `SAVE_PAIRWISE_BINARY_LAYERS = True` 即可。无 ArcGIS 时自动调用 `Rasterio` 完成计算。
- **📄 输出结果**：`Total_Change_Count.tif` 累计频次栅格（+ 可选的 `Change_Y1_Y2.tif` 序列）。

#### `01-4` `plot_annual_sankey_plotly.py` — 纯粹地类流转交互式桑基图（自动剔除未变化对角线）
- **🎯 应用场景举例**：直接读取 `01-1` 生成的 `Transition_YYYY_to_YYYY.csv`，自动剔除占 95% 以上未发生改变的对角线像元，把真正发生转换的“耕地→建设用地”、“草地→林地”按流量大小用**浅蓝→深红渐变流带**高亮展示。
- **🛠️ 怎么修改使用**：填好 `CSV_INPUT_DIR` 与 `HTML_OUT_DIR`。若你的栅格是 30m 分辨率（单像元面积为 $0.03 \times 0.03 = 0.0009\text{ km}^2$），设置 `PIXEL_AREA_KM2 = 0.0009`，鼠标悬停与流带数值就会直接换算成真实的**平方公里（$\text{km}^2$）**！
- **📄 输出结果**：浏览器双击即开的交互式 `YYYY_YYYY_sankey.html`（右上角自带相机按钮可一键下载高清 PNG）。

#### `01-5` `plot_5yr_alluvial_sankey_plotly.py` — 连续多年（5年/N年规划期）多级冲积轨迹桑基图
- **🎯 应用场景举例**：按国家“五年规划”周期（如 `2000→2001→2002→2003→2004→2005` 或 `2015→...→2020`），在一张图上画出连续 6 列节点、5 层年度流带的多级冲积图（Alluvial Diagram），每种地类拥有专属生态标准色且随年份推进颜色由浅入深。
- **🛠️ 怎么修改使用**：设置起始年份列表 `START_YEARS = [2000, 2005, 2010, 2015]` 与跨度 `WINDOW_SPAN_YEARS = 5`（想画 3 年或 10 年跨度直接改这个数字即可）。
- **📄 输出结果**：每个周期一张多级轨迹图 `2015_2020_alluvial.html`。

#### `01-6` `plot_rank_size_log_asymptote.py` — 出版级位序-规模双对数拟合与头/中/尾部渐近标注图
- **🎯 应用场景举例**：区域经济学与城市地理学经典实证图——给定一张包含各城市 `GDP`（或人口、夜间灯光总量、企业数量、网络关注度）和所属区域（如 `上游 / 中游 / 下游` 或 `东 / 中 / 西部`）的 Excel/CSV 表，自动排序取双对数 $\log_{10}(\text{Rank})$ 与 $\log_{10}(\text{Size})$，拟合 Zipf 幂律斜率与 $R^2$，并在顶部自动绘制**头部 / 中部 / 尾部（Head / Middle / Tail）三分位垂直虚线与双向水平箭头**。
- **🛠️ 怎么修改使用**：填入表格路径 `INPUT_TABLE_PATH`、规模数值列名 `VALUE_COLUMN = "GDP"`、分组列名 `GROUP_COLUMN = "Region"`（不分组只画全样本总图则填 `None`），`PLOT_LANG` 选 `"ZH"` 或 `"EN"`。脚本会自动锁定各分组子图纵轴上限一致，方便在论文里并排拼成 `(a) (b) (c) (d)` 组图！
- **📄 输出结果**：600 DPI 期刊三线风 PNG 图片（`rank_size_total.png` 及各区域子图）。

---

### ☁️ 模块 02：Google Earth Engine 云端遥感提取 (`02_gee_cloud_exporters/`)

#### `02-1` & `02-2` `gee_terraclimate_batch_export.js` / `.py` — 全球气候因子 TerraClimate 云端批量导出（双版）
- **🎯 应用场景举例**：需要研究区 1985–2023 年逐年（或逐月）的**降水量 (`pr`)、最高/最低气温 (`tmmx`/`tmmn`)、潜在/实际蒸散发 (`pet`/`aet`)、水分亏缺 (`def`)、下行短波辐射 (`srad`)、饱和水汽压差 (`vpd`) 或帕尔默干旱指数 (`pdsi`)**。
- **🛠️ 怎么修改使用**：
  - **用 `.js` 网页版**：复制代码贴进 [GEE Code Editor](https://code.earthengine.google.com/)，修改顶部的 `TARGET_VAR` 和 `START_YEAR`/`END_YEAR` 点击 `Run`；
  - **用 `.py` 免点击自动版（强烈推荐）**：首次运行在终端执行一次 `earthengine authenticate` 登录授权；然后在脚本顶部填好 `GEE_PROJECT_ID`，甚至无需往 GEE 传矢量——直接在 `BBOX_WGS84 = [73.5, 18.0, 135.1, 53.6]` 填入经纬度范围，运行 `python gee_terraclimate_batch_export.py`，几秒钟内几十个导出任务全部自动在云端排队开跑！
  - **物理量纲零出错**：内置官方缩放字典，且 `ANNUAL_REDUCER = "auto"` 会自动对降水/蒸散按年求和（`sum`），对气温/辐射/干旱指数按年求均值（`mean`）。
- **📄 输出结果**：直接保存在你的 Google Drive 指定文件夹下的标准物理单位 GeoTIFF 序列。

#### `02-3` & `02-4` `gee_cropland_mrainland_annual_export.js` / `.py` — GEE 任意年度影像集逐年分波段 30m 导出模板
- **🎯 应用场景举例**：你在 GEE 上找到了别人共享的 30m 逐年耕地/土地利用/水体 `ImageCollection`（或者你自己合成的年度分类集合），想把 1990–2020 年每年裁剪并按波段导出为独立的 30m `.tif`（如果研究区很大 GEE 自动分成了多块 Tile，下载后直接用核心库 `Repo 1` 的 `02-6 multiband_tiles_merge_by_bandname.py` 一键无缝拼合，再喂给本库 `01` 算转移矩阵！）。
- **🛠️ 怎么修改使用**：填写 `COLLECTION_ID`、研究区 `ROI_ASSET_ID`（Python 版同样支持 `BBOX_WGS84` 免上传矢量）；按集合的时间属性选择 `FILTER_MODE = "PROPERTY"`（如 `time == 2020`）或 `"DATE"`（标准日期过滤）。
- **📄 输出结果**：Google Drive 中的 `<FILE_PREFIX>_<YYYY>_<band>.tif` 年度高分辨率栅格。

---

### 🗂️ 模块 03：多源压缩包批处理辅助 (`03_archive_batch_utilities/`)

#### `03-1` `batch_unrar_auto_rename_merge.py` — 多批次 `.zip / .rar / .tar.gz` 扁平化防覆盖解压合并器
- **🎯 应用场景举例**：从地理空间数据云或网盘下载了 80 个分幅遥感压缩包（`.zip`、`.rar` 或 `.tar.gz`），每个压缩包点开里面还套着三层文件夹，而且每个包里都有一个同名的 `README.txt` 或同名数据文件。手工一个个右键解压不仅点到手软，还会因为同名文件互相覆盖导致数据静默丢失。
- **🛠️ 怎么修改使用**：把所有压缩包丢进 `INPUT_ARCHIVE_DIR`，指定输出文件夹 `OUTPUT_MERGED_DIR`。若你只想把包里的 `.tif` 抽出来、扔掉其他说明杂项，只需设 `ONLY_EXTENSIONS = {".tif"}`！
- **📄 输出结果**：所有目标数据文件干干净净平铺在同一个输出目录下，重名文件自动安全重命名为 `xxx (1).tif`、`xxx (2).tif`。

---

## ❓ 新手常见问题与避坑指南 (FAQ)

<details>
<summary><b>Q1：画出来的中文热力图在 Linux / Mac 上中文显示成小方框怎么办？</b></summary>

脚本已内置 `SimHei`、`Microsoft YaHei`、`Noto Sans CJK SC` 多字体自动回退链（Windows 开箱即用无需配置）。若你在无中文字体的英文 Linux 服务器上作图，只需将脚本顶部的 `PLOT_LANG = "EN"` 切换为英文模式，即可直接输出全英文标准 SCI 期刊字体图表！
</details>

<details>
<summary><b>Q2：Plotly 生成的 <code>.html</code> 桑基图怎么放进 Word 论文投稿？</b></summary>

双击生成的 `.html` 文件会直接在 Chrome / Edge 浏览器中全屏打开：
1. 你可以在网页上用鼠标拖动任意地类节点调整上下排版位置，让流线最美观；
2. 调整满意后，点击图表右上角悬浮工具栏的 **📷 小相机图标 (`Download plot as a png`)**，即可直接保存高清静态图片插入论文。
</details>

<details>
<summary><b>Q3：解压 <code>.rar</code> 文件时报 <code>RarCannotExec</code> 错误？</b></summary>

`.zip` 与 `.tar.gz` 使用 Python 内置标准库即可直接解压；唯有 `.rar` 是商业专利格式，`rarfile` 库需要调用电脑上的 WinRAR 或 UnRAR 程序。请确保电脑已安装 WinRAR（或改用 `.zip` 格式压缩包）。
</details>

---

## 🗺️ 相关仓库生态 (Ecosystem)

- 📦 **`ArcPy-GeoSpatial-Core`（核心算子库）**：日常高频使用的空间统计面板提取（`01`）、气象遥感格式转换与积温解算（`02`）及空间距离/DID三态缓冲区/空间溢出滞后项计算（`03`）；
- 📊 **`GeoSpatial-LUCC-Cloud-Viz`（本仓库）**：大尺度土地利用分块转移矩阵、变化频次、600 DPI 热力图/桑基冲积图/位序规模图与 GEE 云端自动导出；
- 🔬 **`Thematic-Research-Pipelines`（专题论文复现库）**：沙漠光伏治沙、双底图纯沙提纯、400mm 等降水线摆动重心迁移、中亚断点回归完整科研流水线。

版本演进与底层泛化改进记录请查阅 [`CHANGELOG.md`](./CHANGELOG.md)。

---

## 📄 开源许可 (License)

本项目采用 [MIT License](./LICENSE) 开源。如果本工具箱帮你轻松画出了满意的论文配图或省去了点击几百次 GEE 的烦恼，欢迎点亮右上角 **⭐ Star** 支持！
