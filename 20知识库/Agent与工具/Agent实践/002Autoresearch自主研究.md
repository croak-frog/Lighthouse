---
title: "autoresearch：让 AI agent 自主做 LLM 预训练研究"
date: 2026-12-25
tags:
  - autoresearch
  - Agent实践
  - 自主研究
  - LLM预训练
source: https://github.com/karpathy/autoresearch
author: Andrej Karpathy
status: 已审定稿(2026-12-25,自审通过)
---

# autoresearch：让 AI agent 自主做 LLM 预训练研究

> [!abstract] 一句话结论
> Karpathy 开源的自主预训练研究实验：把一个小而真实的 LLM 训练设置交给 coding agent，让它在**固定 5 分钟的预算**里循环「改 train.py → 训练 → 看 val_bpb → 留优汰劣」；人类改的是 `program.md`，不是 Python 训练代码。

![[20知识库/Agent与工具/Agent实践/attachments/autoresearch-progress.png|600]]

> 来源：GitHub [karpathy/autoresearch](https://github.com/karpathy/autoresearch)（MIT，README 自署 2026-03）；采集于 2026-12-25，trafilatura 覆盖「完整」。
> 行号引用如 (L14) 指 [[原始素材/20261225GitHub-karpathy-autoresearch-AGitHub/source|采集原文 source.md]]；`program.md`、`train.py`、`prepare.py` 的事实来自 [[原始素材/20261225GitHub-karpathy-autoresearch-AGitHub/源文件/program.md|源文件存档]]。

## 基本信息

| 项 | 内容 |
|---|---|
| 作者 | Andrej Karpathy（karpathy） |
| 仓库 | https://github.com/karpathy/autoresearch |
| 许可 | MIT (L55) |
| 发布时间 | README 自署 2026-03 (L13) |
| 核心指标 | `val_bpb`（validation bits per byte）：越低越好，且与词表大小无关 (L19) |
| 硬件要求 | 单张 NVIDIA GPU（在 H100 上测试）、Python 3.10+、[uv](https://docs.astral.sh/uv/) (L21) |
| 仓库规模 | 关键文件只有三个：`prepare.py` / `train.py` / `program.md` (L15–L18) |

## 它在解决什么

- **想法**：给 AI agent 一个小但真实的 LLM 训练环境，让它整晚自主实验——改代码、训练 5 分钟、判断是否变好、保留或丢弃，然后重复；早上醒来看到实验日志和一个（希望）更好的模型 (L14)。
- **和普通「让 AI 写代码」的区别**：研究者不再直接改 Python 文件，而是编写 `program.md`——它提供上下文，并定义这个「自主研究组织」怎么运转；仓库默认的 `program.md` 是刻意留的极简基线 (L14)。
- README 称 `program.md` 本质是一个超轻量的 skill (L33)。
- 训练代码是从 nanochat 精简出来的**单 GPU 实现** (L14)。
- README 开头有一段科幻式的玩笑：说未来的研究都属于「天空中的自主 AI agent 集群」 (L13)——它给项目定了个有趣的调子，不是技术声明。

## 三个关键文件

| 文件 | 作用 | 谁改 |
|---|---|---|
| `prepare.py` | 固定常量、一次性数据准备（下载训练数据、训练 BPE tokenizer）、运行时工具（dataloader、evaluation） | 不许改 (L16) |
| `train.py` | 完整 GPT 模型、优化器（Muon + AdamW）、训练循环；架构、超参、优化器、batch size 全都可以动 | agent 唯一改的文件 (L17) |
| `program.md` | 单个 agent 的基线指令 | 人改 (L18) |

`pyproject.toml` 管依赖 (L37)。[program.md](https://github.com/karpathy/autoresearch/blob/master/program.md) 还定下几条硬约束：禁改 `prepare.py` 和评估 harness、不能装新依赖；显存是软约束；**同等效果下，更简单的代码更优**——「为 0.001 的 val_bpb 收益加 20 行 hack」多半不值，而「删代码还变好」一定要留。

## 一次实验怎么转

- `program.md` 让 agent 先开分支 `autoresearch/<tag>`，读完三个文件；**第一次运行必须是未改代码的 baseline**。
- 每轮循环：改 `train.py` → `git commit` → 跑 `uv run train.py > run.log 2>&1` → grep 出 `val_bpb` / `peak_vram_mb` → 把结果写进 `results.tsv`（不提交该文件）→ **val_bpb 下降就保留这次 commit，否则 `git reset`**。
- 崩了就读 `run.log` 末尾的 traceback；超过 10 分钟还没结束就当失败并回滚。
- `results.tsv` 五列：`commit`、`val_bpb`、`memory_gb`、`status`（keep/discard/crash）、`description`。
- 指令里有一句大写：**NEVER STOP**——开跑后不要停下来问人要不要继续，直到被手动中止。
- 5 分钟固定预算 → README 估计约 **12 次/小时**、睡觉期间约 **100 次**实验 (L39)。同一平台上的实验可直接比较；不同平台之间**不可比**（README 自己承认的缺点，L39）。
- 设计取向很小：**One GPU, one file, one metric** (L40)。

## 训练里到底在训练什么

- 默认 `TIME_BUDGET = 300` 秒、`MAX_SEQ_LEN = 2048`、`VOCAB_SIZE = 8192`；数据来自 `karpathy/climbmix-400b-shuffle`，验证集固定用最后一片 shard（`prepare.py`）。
- `train.py` 里是一个从 nanochat 精简的 GPT：RoPE、QK RMSNorm、ReLU² MLP、门控 value embedding、`SSSL` 交替滑窗注意力、FlashAttention 3，bf16 混合精度。
- 优化器 `MuonAdamW`：矩阵参数走 **Muon**，embedding / lm_head / scalar 走 **AdamW**（`train.py` 的 `setup_optimizer`）。
- 默认 `DEPTH = 8`、`TOTAL_BATCH_SIZE = 2**19`（约 524K tokens/步）、`DEVICE_BATCH_SIZE = 128`；主要超参直接写在文件顶部，没有 CLI 参数。
- 训练结束打印：`val_bpb`、`training_seconds`、`total_seconds`、`peak_vram_mb`、`mfu_percent`、`total_tokens_M`、`num_steps`、`num_params_M`、`depth`。`program.md` 的示例输出：`val_bpb 0.997900`、`peak_vram_mb 45060.2`、`num_params_M 50.3`、`depth 8`。
- [analysis.ipynb](https://github.com/karpathy/autoresearch/blob/master/analysis.ipynb) 读 `results.tsv`，画 val_bpb 随实验变化的曲线，并统计 keep 率、最佳实验、总提升。

## 上手

**要求**：一张 NVIDIA GPU（测试于 H100）、Python 3.10+、uv (L21)。

```bash
uv sync
uv run prepare.py   # 数据 + 分词器，约 2 分钟
uv run train.py     # 手动跑一轮基线，约 5 分钟
```

跑通后，在这个目录启动 Claude、Codex 或其它 coding agent，交给它类似这样一句话 (L31–L32)：

> Hi have a look at program.md and let's kick off a new experiment! let's do the setup first.

**Mac / 小显存**：原版只支持单张 NVIDIA GPU (L41)；README 列了 [autoresearch-macos](https://github.com/miolini/autoresearch-macos)、[autoresearch-mlx](https://github.com/trevin-creator/autoresearch-mlx)、[Windows RTX](https://github.com/jsegov/autoresearch-win-rtx)、[AMD](https://github.com/andyluo7/autoresearch) 四个社区分支 (L51–L54)。它还给了小机器调参建议：换 TinyStories 数据、词表从 8192 降小、`MAX_SEQ_LEN` 降到 256、`EVAL_TOKENS` 降小、`DEPTH` 降到 4、`WINDOW_PATTERN` 用 `"L"`、`TOTAL_BATCH_SIZE` 降到 `2**14` 左右 (L43–L49)。

## 我的启发 / 存疑

- **最有趣的是「闭环」**：agent 不只写代码，还负责提交、训练、读指标、决定保留或回滚；git 历史就是被保留的改进谱系，`results.tsv` 是完整实验账本（整理者判断）。
- **人换了一个更高的杠杆**：从写模型代码变成设计「研究组织代码」`program.md` (L14)；这个文件本身也值得反复迭代。
- **边界**：只支持 NVIDIA 单卡；固定 5 分钟，所以结果只在同一硬件上可比 (L39、L41)；只优化 `val_bpb` 一个指标，自动搜索也可能过拟合验证集（整理者判断）。
- **权限风险**：README 建议「disable all permissions」让 agent 在这里直接跑 (L31)，且 `program.md` 要求它永不停；等于把改文件和持续执行训练的自由交给它——应放在隔离环境里跑并盯算力账单。
- **不能直接训练传统风控模型**：它的任务是文本上的 LLM 预训练、指标是 `val_bpb`，没有风险标签、AUC/KS、时间外验证或 PSI。可迁移的是「固定预算 + 留优汰劣 + 实验日志」这套循环；若真要给风控用，需要另搭数据切分与评估护栏（整理者判断）。

## 相关篇

- [[20知识库/Agent与工具/Agent实践/001AI-Agent架构全书|Agent实践 001 · AI Agent 架构全书]] — Agent 的模式全景（ReAct/工具/上下文/多 Agent）。
- [[20知识库/Agent与工具/Harness工程/003Harness-Engineering学习档案|003 · Harness Engineering 学习档案]] — 「人类掌舵，智能体执行」的语境。
- [[20知识库/Agent与工具/Harness工程/001Claude-Code工作流|001 · Claude Code 之父的工作流]] — 另一种人机协作工作流，可与自主研究闭环对照。
- [[20知识库/Agent与工具/Agent实践/素材库|Agent 实践 · 素材库]] — 本篇素材行。

## 来源

- [README](https://github.com/karpathy/autoresearch/blob/master/README.md) · [program.md](https://github.com/karpathy/autoresearch/blob/master/program.md) · [train.py](https://github.com/karpathy/autoresearch/blob/master/train.py) · [prepare.py](https://github.com/karpathy/autoresearch/blob/master/prepare.py) · [analysis.ipynb](https://github.com/karpathy/autoresearch/blob/master/analysis.ipynb)
- 采集原文：[[原始素材/20261225GitHub-karpathy-autoresearch-AGitHub/source|source.md]]；源文件存档：`原始素材/20261225GitHub-karpathy-autoresearch-AGitHub/源文件/`
