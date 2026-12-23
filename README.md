# 具体数学

**Concrete Mathematics: A Foundation for Computer Science, Second Edition**

中文译注 · Ronald L. Graham、Donald E. Knuth、Oren Patashnik · Addison-Wesley, 1994 · 第二版

> 从递推、和式、取整函数到二项式系数、生成函数、离散概率与渐近性——用具体数学的语言重新理解计算机科学中的基本工具。

## 收录范围

- **译出第 1–9 章正文和每章的全部习题**；原书附录（习题答案、Bibliography、Credits、Index 等）不译。
- 保留原书的节号、公式编号、图题与习题编号。
- 原书页边的旁批（笑话、提示、引文与补充）统一译为紧贴正文的「旁批」注释块，不放脚注、不放到章末。
- 原书插图没有编号；译本按章给出「图 N-M」编号并在题注中注明原书页码。PDF 缺失的插图按原文重绘并注明。

## 翻译与排版约定

- 数学用 LaTeX：行内 `$...$`，独立公式 `$$...$$`；带编号的公式用 `\tag{…}` 保留原书编号。
- 全部习题、小问、提示与括号条件都保留；术语译名见 [data/glossary.tsv](data/glossary.tsv)。
- 原书的 `Exercises` 保留为「习题」；原书的四类习题分组也保留。

## 进度

| 章节 | 状态 |
| --- | --- |
| 第 1 章 递推问题 | 已完成 |
| 第 2 章 和式 | 已完成 |
| 第 3 章 整数函数 | 已完成 |
| 第 4 章 数论 | 已完成 |
| 第 5 章 二项式系数 | 翻译中 |
| 第 6 章 特殊数 | 已完成 |
| 第 7 章 生成函数 | 翻译中 |
| 第 8 章 离散概率 | 已完成 |
| 第 9 章 渐近性 | 翻译中 |

## 本地预览

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_site.py
.venv/bin/mkdocs build --strict
python3 scripts/check_links.py
```

## 目录结构

```text
book.yml            章与册的注册表
c1.md … c9.md       章节源文件
images/chNN/        按章裁出的插图
data/glossary.tsv   术语总表
work/               抽取原文、页图、校对用图（不进入站点）
scripts/            抽取、裁图、构建、链接检查
docs/               MkDocs 源（首页、关于、assets）
```
