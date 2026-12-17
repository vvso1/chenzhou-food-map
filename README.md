# 郴州家乡美食地图

> 基于开源大模型与向量嵌入，构建贴合个人口味、强调性价比、保留家乡风土的郴州美食地图。
>
> 课程研究项目 · 数据仅用于课程研究 · 门店地址/价格提交前须电话或到店复核

![郴州城区美食地图](outputs/figures/map_city.png)

## 这个项目做了什么

- 采集、清洗 24 家郴州门店，覆盖北湖、苏仙、资兴、临武，保留来源、坐标、人均、口味、风土背景与核验状态。
- 用本地开源向量模型 **BAAI/bge-small-zh-v1.5** 把门店语料与用户口味映射到同一语义空间。
- 用本地开源生成模型 **Qwen2.5-0.5B-Instruct** 做自由文本画像解析与 RAG 事实问答。
- 用“向量 + BM25 + 口味标签 + 品类 + 辣度 + 预算 + 性价比 + 本地性 + 反网红 + MMR”做混合排序。
- 生成城区/区域地图、三条路线、四张文化卡、单文件交互地图。
- 做 3 个画像 × 7 种方法的对照实验，以及 14 道事实题的 LLM-only / RAG 幻觉审计。

## 快速入口

- [交互式美食地图](outputs/food_map.html)
- [项目报告（PDF）](reports/郴州家乡美食地图_项目报告.pdf)
- [项目报告（Word）](reports/郴州家乡美食地图_项目报告.docx)
- [对照实验汇总](outputs/experiment_summary.md)
- [幻觉审计报告](outputs/hallucination_report.md)
- [推荐结果示例](outputs/recommendations.md)
- [数据卡](docs/data_card.md)
- [模型卡](docs/model_card.md)
- [幻觉校验协议](docs/hallucination_protocol.md)
- [大模型长文草稿失败示例](docs/llm_failure_examples.md)

## 主要结果

| 项目 | 结果 |
|---|---|
| 门店 / 地方风味 | 24 家 / 12 种 |
| 覆盖 | 北湖 16、苏仙 3、资兴 3、临武 2 |
| 人均价格 | 7—86 元，均值 54.5 元 |
| 对照实验 | 3 画像 × 7 方法；P2 混合+MMR nDCG@5=0.848 |
| 幻觉审计 | LLM-only 正确率 0%；RAG 85.7%；RAG 错误/幻觉 7.1% |
| 人工核验 | 公开页面核对已完成；电话/到店核验状态见 `data/verification_log.csv` |

**一个诚实的结论**：在这个小样本、作者标注的场景里，BM25 是强基线；混合排序在“鲜汤微辣”画像上明显胜出，但在“鲜辣鱼粉”画像上略低于 BM25。语义检索不是万能钥匙，结构化约束、数据来源和人工核验同样重要。

## 数据

- `data/shops_raw.csv`：抓取字段 + 人工标注的口味/风土/本地性/反网红评分。
- `data/shops_clean.csv`：清洗后的主数据，含 `search_document`。
- `data/shops.jsonl`：JSONL 版本。
- `data/base_fetched.json`：高德/携程公开页面抓取结果。
- `data/verification_log.csv`：人工核验清单（当前 `manual_verified=FALSE`）。
- `data/specialties.csv`：12 种郴州地方风味。
- `data/routes.json`：三条美食路线。
- `data/profiles.json`：三类预设口味画像。
- `data/relevance_labels.csv`：3 画像 × 24 门店的作者标注（0/1/2）。
- `data/cleaning_report.json`：清洗统计。

> 数据只保留公开商家信息，不采集评论者姓名、头像、个人主页；不重新分发评论原文和门店照片。高德/携程等第三方 POI 数据的使用受来源平台条款约束。

## 模型

| 模型 | 用途 | 规模 | 备注 |
|---|---|---|---|
| BAAI/bge-small-zh-v1.5 | 门店语料与查询的 512 维向量 | 约 100 MB | CPU 可跑 |
| Qwen2.5-0.5B-Instruct | 自由文本画像解析、RAG 事实问答 | 约 1 GB | CPU 可跑，速度较慢 |

模型文件不进入版本库。下载方式见 `scripts/download_models.py` 或下方“复现”。

## 目录结构

```
chenzhou_food_map/
├── data/                 数据、标签、路线、核验清单
├── src/                  数据管道、嵌入、推荐、评估、幻觉审计、地图
├── scripts/              抓取、标注、模型下载、一键运行
├── outputs/              推荐结果、实验、幻觉报告、地图、文化卡
├── reports/              项目报告 DOCX/PDF
├── docs/                 数据卡、模型卡、实验报告、隐私与许可
├── tests/                最小测试
├── README.md
├── requirements.txt
├── LICENSE
├── DATA_LICENSE.md
└── CITATION.cff
```

## 复现

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_models.py
python scripts/fetch_base.py
python scripts/annotate_dataset.py
python -m src.data_pipeline
python -m src.embedding
python -m src.recommend
python -m src.evaluate
python -m src.hallucination_eval
python -m src.map_builder
python -m src.web_map
python report/build_report.py
```

只跑推荐：

```bash
python -m src.cli --profile P1
python -m src.cli --text "我是郴州人，爱吃鲜辣鱼粉、血鸭和炭火烧烤，预算50元"
```

离线运行时设置：

```bash
# PowerShell
$env:HF_HUB_OFFLINE="1"
$env:TRANSFORMERS_OFFLINE="1"
```

模型下载后，`src/embedding.py` 和 `src/llm.py` 优先使用 `models/` 下的本地快照；如果不存在，再访问镜像/本地缓存。BGE 的官方下载入口是 Hugging Face，Qwen 可从 ModelScope 或镜像站获取。

## 对照实验与幻觉审计

- 方法：随机、低价、评分、BM25、BGE、混合、混合+MMR。
- 指标：nDCG@5、高相关命中率@5、Hit@3、平均人均、平均本地性、平均网红风险、品类多样性。
- 标签：作者按画像逐条编码，**不是独立专家/大规模用户实验**；这限制了结论的外推。
- 幻觉审计：14 个事实问题，LLM-only vs RAG；RAG 上下文包含问题对应门店 + 检索到的相关门店。
- 审计结果：LLM-only 0% 正确、92.9% 错误/幻觉；RAG 85.7% 正确、7.1% 错误/幻觉、7.1% 拒答。
- 残差错误：跨店混淆（临武血鸭被答成湘味如意里）和“资料有电话但模型答不知道”。

详细结果见 [对照实验报告](docs/experiment_report.md) 和 [幻觉审计报告](outputs/hallucination_report.md)。

## 风土与反网红

项目不把“本地”简单等同于“装修旧”或“评分低”。数据里区分 `localness`（本地食材/做法/顾客结构）和 `touristification_risk`（环境溢价/打卡属性）；排序只给这两个编辑字段小权重，避免把推荐变成“越破越正宗”的猎奇。路线和文化卡则把“为什么是这道菜、为什么是这个地方”讲清楚。

## 人工核验状态（重要）

当前 `data/verification_log.csv` 中的 `manual_verified` 仍为 `FALSE`。公开页面抓取完成了“一级核验”，但不等于电话/到店确认。提交前请：

1. 打开 `data/verification_log.csv`；
2. 逐条确认地址、营业状态、人均、电话/分店；
3. 在 `manual_verified` 填 `TRUE`，并在备注记录日期和方式；
4. 重新运行 `python -m src.data_pipeline` 和推荐/地图脚本。

没有这一步，报告中的推荐结果只能视为“基于公开信息的课程研究原型”，不构成消费建议。

## 许可与使用边界

- 代码：MIT License。
- 作者标注的数据与文档：CC BY-NC 4.0，仅课程研究使用。
- 第三方 POI 数据、地图瓦片、模型权重：遵循各自来源条款，不在本仓库重新分发。
- 门店电话仅用于核验；公开托管前请移除或改为“核验后可见”。

详见 [DATA_LICENSE.md](DATA_LICENSE.md) 与 [docs/privacy_and_license.md](docs/privacy_and_license.md)。

## 如何托管到 GitHub / Gitee

本仓库已按开源仓库结构整理。创建远程仓库后执行：

```bash
git init
git add .
git commit -m "feat: Chenzhou food map with open-source embeddings and hallucination audit"
git branch -M main
git remote add origin https://github.com/<your-account>/chenzhou-food-map.git
git push -u origin main
```

如果使用 Gitee，替换远程地址即可。当前课程环境没有远程仓库凭据，因此没有自动创建远程仓库。

## 引用

```bibtex
@misc{chenzhou_food_map_2026,
  title={基于开源大模型构建贴合个人口味、高性价比的家乡美食地图——以湖南郴州为例},
  author={Course Project},
  year={2026},
  note={课程研究项目，数据仅课程研究使用}
}
```

## 已知限制

- 24 家门店无法代表郴州全部美食；区县覆盖不均。
- 门店地址/价格未完成电话/到店核验，`manual_verified` 全部为 FALSE。
- 相关性标签由作者编码，缺少本地食客盲评和真实行为数据。
- Qwen2.5-0.5B 的长文本生成能力有限，文化卡最终由人工撰写；RAG 仍有跨店混淆。
- 地图底图使用高德瓦片，公开托管前需确认使用条款。
