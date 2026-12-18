#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Script Name   : batch_unrar_auto_rename_merge.py
Category      : 03_archive_batch_utilities (多源遥感压缩包扁平化批处理工具)
Universality  : ★★★ 100% 通用级 (同时支持 .zip / .rar / .tar.gz 多格式压缩包防重名扁平化汇聚)
Summary       : 多批次遥感/气象数据压缩包（支持 `.zip`、`.rar`、`.tar.gz`、`.tgz`）一键扁平化提取合并工具。
                从气象局、地理空间数据云或网盘分批下载的数据常嵌套了多层繁琐的子文件夹，且不同压缩包内
                可能存在同名文件（如 `metadata.txt` 或同名分块）。本脚本自动剥离内部冗余目录层级，将所有
                目标数据文件统一汇聚至同一文件夹；若遇到跨包重名文件，自动追加 ` (1)`, ` (2)` 编号防止静默覆盖丢失。
Dependencies  : Python 3.x 标准库 (`zipfile`, `tarfile`)；若解压 `.rar` 需 `pip install rarfile` 且系统装有 WinRAR/UnRAR
Input         : 存放多个 .zip / .rar / .tar.gz 压缩包的文件夹
Output        : 扁平化汇聚且零重名覆盖的目标数据文件夹
================================================================================
"""

import os
import zipfile
import tarfile
from pathlib import Path

# ==================== 【用户参数配置区】（修改此处即可直接复用） ====================
INPUT_ARCHIVE_DIR  = r"./data/input/raw_archives"       # 存放 .zip / .rar / .tar.gz 压缩包的目录
OUTPUT_MERGED_DIR  = r"./data/output/extracted_merged"  # 扁平化合并输出的目标目录

RECURSIVE_SCAN     = True                               # True: 递归查找子文件夹内的所有压缩包
ONLY_EXTENSIONS    = None                               # None: 提取包内所有文件；或设集合如 {".tif", ".shp", ".shx", ".dbf", ".prj"} 仅提取指定后缀
PREFIX_WITH_ARCHIVE = False                             # True: 在文件名前加上压缩包名防重名; False: 仅在发生重名时自动追加 " (1)", " (2)"
# ====================================================================================


def resolve_unique_name(orig_name: str, archive_stem: str, existing_set: set) -> str:
    base_name = f"{archive_stem}_{orig_name}" if PREFIX_WITH_ARCHIVE else orig_name
    new_name = base_name
    counter = 1
    stem = Path(base_name).stem
    suffix = Path(base_name).suffix
    while new_name in existing_set:
        new_name = f"{stem} ({counter}){suffix}"
        counter += 1
    existing_set.add(new_name)
    return new_name


def should_keep_file(filename: str) -> bool:
    if not ONLY_EXTENSIONS:
        return True
    ext_low = Path(filename).suffix.lower()
    return ext_low in {e.lower() for e in ONLY_EXTENSIONS}


def extract_all_archives(input_dir: str, output_dir: str):
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    existing_files = {f.name for f in out_path.iterdir() if f.is_file()}
    walker = in_path.rglob("*") if RECURSIVE_SCAN else in_path.glob("*")
    archives = sorted([
        p for p in walker
        if p.is_file() and (
            p.name.lower().endswith((".zip", ".rar", ".tar.gz", ".tgz", ".tar"))
        )
    ])

    print(f"共扫描到 {len(archives)} 个压缩包，开始扁平化防覆盖提取...")
    extracted_total = 0

    for arc in archives:
        low_name = arc.name.lower()
        arc_stem = arc.stem.replace(".tar", "")
        print(f"  正在解压: {arc.name}")

        try:
            if low_name.endswith(".zip"):
                with zipfile.ZipFile(arc, "r") as zf:
                    for info in zf.infolist():
                        if info.is_dir():
                            continue
                        orig_name = Path(info.filename).name
                        if not orig_name or not should_keep_file(orig_name):
                            continue
                        final_name = resolve_unique_name(orig_name, arc_stem, existing_files)
                        with open(out_path / final_name, "wb") as fout:
                            fout.write(zf.read(info))
                        extracted_total += 1

            elif low_name.endswith((".tar.gz", ".tgz", ".tar")):
                with tarfile.open(arc, "r:*") as tf:
                    for member in tf.getmembers():
                        if not member.isfile():
                            continue
                        orig_name = Path(member.name).name
                        if not orig_name or not should_keep_file(orig_name):
                            continue
                        f_stream = tf.extractfile(member)
                        if f_stream is None:
                            continue
                        final_name = resolve_unique_name(orig_name, arc_stem, existing_files)
                        with open(out_path / final_name, "wb") as fout:
                            fout.write(f_stream.read())
                        extracted_total += 1

            elif low_name.endswith(".rar"):
                import rarfile
                with rarfile.RarFile(arc) as rf:
                    for info in rf.infolist():
                        if info.is_dir():
                            continue
                        orig_name = Path(info.filename).name
                        if not orig_name or not should_keep_file(orig_name):
                            continue
                        final_name = resolve_unique_name(orig_name, arc_stem, existing_files)
                        with open(out_path / final_name, "wb") as fout:
                            fout.write(rf.read(info))
                        extracted_total += 1

        except Exception as e:
            print(f"  [警告] 解压 {arc.name} 失败，已跳过: {e}")

    print(f"\n全部压缩包处理完成！共安全汇聚 {extracted_total:,} 个文件至: {output_dir}")


if __name__ == "__main__":
    extract_all_archives(INPUT_ARCHIVE_DIR, OUTPUT_MERGED_DIR)
