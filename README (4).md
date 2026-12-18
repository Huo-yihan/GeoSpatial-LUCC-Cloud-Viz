# Module 03 · 多源遥感压缩包扁平化批处理 (`03_archive_batch_utilities`)

> 🌐 **Language**: **简体中文** | [**English (`README_EN.md`)**](./README_EN.md)

| 脚本文件 | 一句话解决的问题 | 支持格式与亮点 |
| :--- | :--- | :--- |
| `batch_unrar_auto_rename_merge.py` | 把几十个嵌套了多层子文件夹的遥感/气象压缩包一键剥离目录扁平化解压到同一文件夹，遇同名文件自动编号 ` (1)` 绝不覆盖丢失 | 原生支持 `.zip`、`.tar.gz`、`.tgz`、`.tar` 及 `.rar`，支持 `ONLY_EXTENSIONS` 仅抽取指定后缀（如只抽 `.tif`） |
