# 评测基线（results）

> 用途：记录每次**题库版本固定时**的实测成绩，作为横向对比的基准线。
> 铁律：**只与同 `task_hash` 的成绩比较**。题库任何一处题面/数据改动都会改变 hash，跨 hash 的数字不可比。
> 原始数据一律留在 `.temp/bench-*/`（`result.json` + `report.md`），本文件只做索引。

## 当前题库

- **task_hash**：`2cf08f63ee3f`（2026-12-10，H4 题面重排 + H2 补 `query=None` 用例 + H3 写死 `base_url` 口径与清洗顺序）
- 结构：core 21 项（速度 3 / Code 5 / Agent 3 / 准确率 10）+ hard 20 题（多语言代码 9 / 爬虫 4 / 长 Agent 4 / 难题 3）
- 计分：hard 一题全用例通过才算 1 道，总分 = 通过题数 / 20，不加权

## 基线成绩（hash `2cf08f63ee3f`）

| 评测日 | 模型 | 端点 / 硬件 | core | hard | 速度 | 预算 / 超时 |
|---|---|---|---|---|---|---|
| 2026-12-10 | `primax/deepseek-v4-flash` | 云端网关 `primax-api` | **100%**（Code 11/11 · Agent 3/3 · 准确率 10/10） | **20/20**（用例 30/30，0 错误 / 0 截断） | 151.2 tok/s · TTFT 2.05s · prefill 1330 tok/s · 短回复端到端 1.40s | max_tokens 8192 / 600s |
| 2026-12-10 | `gemma-4-e4b-uncensored-hauhaucs-aggressive`<br>Q4_K_M（7.5B dense） | LM Studio 本地 · MacBook Air M4 24G · ctx 16384 | 86%（Code 8/11 · Agent 3/3 · 准确率 10/10） | 15/20（用例 21/30，0 错误 / 0 截断） | 29.4 tok/s · TTFT 0.40s · prefill 489 tok/s · 短回复端到端 2.32s | max_tokens 8192 / 1800s |
| 2026-12-10 | `openai/gpt-oss-20b`<br>MXFP4-Q8（MLX，20.9B MoE / 3.6B 激活） | LM Studio 本地 · MacBook Air M4 24G · ctx 8192 | 95%（Code 10/11 · Agent 2/3 · 准确率 10/10） | 15/20（用例 24/30，0 错误 / 0 截断） | 58.6 tok/s · TTFT 2.47s · prefill 239.5 tok/s · 短回复端到端 1.20s | max_tokens 8192 / 1800s |

**结论**：`deepseek-v4-flash` 是全维度满分的天花板参照；`gemma-4-e4b` Q4 在 15/20，失分集中在「严格规格输出」（Java 泛型签名、URL 规范化、正则提取）与两处低级语法错误（Python 里写 `null`、`from typing import dict`），单轮数学与多轮 Agent 全部通过；`gpt-oss-20b` 同为 15/20 但速度是 gemma 的 2 倍（58.6 vs 29.4 tok/s），失分在「实现细节漏掉」（不 urljoin、正则返回空、Integer 缓存边界判错、json_schema 漏字段），core 95% 高于 gemma 的 86%。

复现：

```bash
export BENCH_API_KEY=***
python3 lm_model_bench.py --suite all \
  --model primax/deepseek-v4-flash \
  --base-url https://primax-api.jiquer.com/Api/v1/OpenAi/chat/completions \
  --max-tokens-override 8192 --timeout 600 \
  --machine "云端网关 primax-api" --out .temp/bench-ds-new-all
```

## 历史成绩（跨 hash 不可比，仅作趋势参考）

| 评测日 | 模型 | 端点 / 硬件 | core | hard | 速度 | 题库 hash | 备注 |
|---|---|---|---|---|---|---|---|
| 2026-12-09 | `inkling-2-mini` UD-Q2_K_XL（24B MoE / 1.8B 激活） | LM Studio 本地 · MacBook Air M4 24G | 100%（11/11 · 3/3 · 10/10） | 17/20（用例 25/28） | 5.5 tok/s · TTFT 0.91s · 短回复端到端 12.17s | `22a39778d279` | H1、D1 各超时 30 分钟零输出（记为 ERROR）；实测时 CPU 82°C、P 核降频至 58% |
| 2026-11-19 | `primax/deepseek-v4-flash` | 云端网关 | — | 18/20（用例 26/28） | — | `c4c1deaebbd9` | A4 答案被输出预算截断；D1 网关超时 |
| 2026-11-19 | `qwen3.8-9b-distill` | M4 本地 | — | 14/20（用例 19/30） | — | `c4c1deaebbd9` | 爬虫 1/4，弱项集中在结构化输出 |
| 2026-11-17 | `primax/deepseek-v4-flash` | 云端网关 | — | 25/28 | — | 无（旧 28 题口径） | 该口径已废弃，不可与 20 题口径换算 |
| 2026-11-17 | `qwen3.8-9b-distill` | 本地 | — | 18/28 | — | 无（旧口径） | 同上 |

## 记录新成绩时的检查清单

1. 报告头里的 `题库版本`（hash）与上表一致才可并列，否则单开一档。
2. 记下 `max_tokens` 与 `--timeout`：**同一模型换预算/超时会显著改变成绩**（本项目实测过 18/20 → 20/20 的差异完全来自这两项）。
3. 本地跑要记硬件状态：无风扇机器满载降频会压低 tok/s 30% 以上，速度对比应在冷机状态单独测。
4. 出现 `⚠️ ERROR` / `⚠️ 截断(未测到)` 时不要直接当能力失分，先看是网关超时、预算不足还是模型自己思维链退化。
