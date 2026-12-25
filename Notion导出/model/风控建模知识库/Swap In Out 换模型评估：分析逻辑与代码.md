# Swap In/Out 换模型评估：分析逻辑与代码

换模型时，不能只比 AUC / KS。两个模型在同一批样本上"拒谁、放谁"的差异，才是决定换模型是否划算的核心。本文说明 **Swap In/Out** 的完整分析逻辑、指标口径与可复用代码。

---

## 一、背景与目标

老模型与新模型的**拒单阈值通常不同**（例：老 ≤678，新 ≤625），因此不能直接比分数。要回答三个问题：

1. **新模型多拒了谁（Swap Out）、少拒了谁（Swap In）**？
2. **通过池（准入客群）的逾期率是否改善、改善多少？**
3. **换模型是否划算**——净坏样本变化、通过率变化、被捞回客群的风险是否可接受？

> [!note] 💡
> Swap In/Out 的本质：把老、新两个模型的**拒单决策**做一次四象限交叉，再逐象限看"样本量 + 逾期率"。

---

## 二、核心口径定义

约定：**分数越低越坏，分数 ≤ 阈值即拒单**（若你的模型是高分拒单，把 `<=` 改成 `>=` 即可）。

| 术语 | 定义 | 说明 |
| --- | --- | --- |
| 老模型拒单 | 老分 ≤ OLD_THR | OLD_THR 例：678 |
| 新模型拒单 | 新分 ≤ NEW_THR | NEW_THR 例：625 |
| **Swap Out（新增拒）** | 老通过 & 新拒单 | 被老模型放过、被新模型拒掉的人 |
| **Swap In（新捞回）** | 老拒单 & 新通过 | 被老模型拒、被新模型放进来的人 |
| 双过 | 老过 & 新过 | 两个模型都放行 |
| 双拒 | 老拒 & 新拒 | 两个模型都拒 |

---

## 三、分析逻辑（六步）

### Step 1｜有效样本筛选

老分、新分**都非空**的样本才纳入分析；任一为空无法判定决策，单独计数并剔除。

### Step 2｜打拒单标记

对每个样本生成两个布尔列：`old_reject = 老分 ≤ OLD_THR`，`new_reject = 新分 ≤ NEW_THR`。

### Step 3｜四象限交叉

按下表把样本切成 4 个**互斥且穷尽**的段（保证 `A+B+C+D = 总数`）：

|  | 新模型通过 | 新模型拒单 |
| --- | --- | --- |
| **老模型通过** | A 双过 | B **Swap Out** |
| **老模型拒单** | C **Swap In** | D 双拒 |

### Step 4｜逐段统计

每段计算：**样本数、样本占比、坏样本数、逾期率**。这是全部结论的原始输入。

### Step 5｜汇总到模型层

- **老模型拒单池 = C + D**；老模型通过池 = A + B
- **新模型拒单池 = B + D**；新模型通过池 = A + C
- 分别算拒单率、拒单逾期率、通过率、通过逾期率

### Step 6｜净影响与结论

- Swap Out 逾期率 **≫** 通过池逾期率 → 新模型"多拒的那批"确实是坏人 → **加分**
- Swap In 逾期率 **≫** 通过池逾期率 → 新模型"捞回的那批"有风险 → **减分**
- 净坏样本变化 = SwapIn 坏样本 − SwapOut 坏样本（负值=通过池变干净）

```mermaid
flowchart LR
    S["同一批样本"] --> V["两分数均非空"]
    V --> O["老模型: score <= 678"]
    V --> N["新模型: score <= 625"]
    O --> T["四象限交叉"]
    N --> T
    T --> A["A 双过"]
    T --> B["B Swap Out"]
    T --> C["C Swap In"]
    T --> D["D 双拒"]
    B --> R["净影响: 通过池逾期率变化"]
    C --> R
```

---

## 四、关键指标与公式

| 指标 | 公式 | 解读 |
| --- | --- | --- |
| 拒单率 | 拒单数 / 总数 | 额度投放强度 |
| 拒单逾期率 | 拒单区坏样本 / 拒单数 | 越大说明拒得越"准" |
| 通过逾期率 | 通过区坏样本 / 通过数 | **核心结果指标**，越低越好 |
| Swap Out 率 | SwapOut 样本 / 老模型通过池 | 老通过客群里被新模型改拒的比例 |
| Swap In 率 | SwapIn 样本 / 老模型拒单池 | 老拒客群里被新模型放行的比例 |
| 净坏样本变化 | SwapIn 坏样本 − SwapOut 坏样本 | 负值=通过池净变干净 |

---

## 五、代码

脚本：`/Volumes/macos New - Data/狮桥/工程机械/swap_in_out.py`（Jupyter 版，自动 `display`）。

```python
# -*- coding: utf-8 -*-
"""老 / 新模型 Swap In/Out 分析（Jupyter 版）"""
import pandas as pd
import numpy as np

try:
    from IPython.display import display
    HAS_IPYTHON = True
except ImportError:
    HAS_IPYTHON = False
    def display(obj):
        print(obj.data if hasattr(obj, "data") else obj)

# ============ 配置区 ============
OLD_COL = "m20240812CdUAxgbrndScore"              # 老模型分
NEW_COL = "m2025V1CdAllUAJL15m02u02_ctbexpScore"  # 新模型分
OLD_THR = 678     # 老模型拒单阈值: score <= 678 拒单
NEW_THR = 625     # 新模型拒单阈值: score <= 625 拒单
LABEL   = "ever_15"

def swap_in_out(df, old_col=OLD_COL, new_col=NEW_COL,
                old_thr=OLD_THR, new_thr=NEW_THR, label=LABEL,
                display_result=True):
    d = df.copy()

    # 有效样本: 两分数均非空
    valid = d[old_col].notna() & d[new_col].notna()
    n_drop = int((~valid).sum())
    d = d.loc[valid].copy()

    # 拒单标记
    d["old_reject"] = d[old_col] <= old_thr
    d["new_reject"] = d[new_col] <= new_thr
    d["_bad"] = d[label].fillna(0).astype(int)
    N = len(d)
    N_bad = int(d["_bad"].sum())

    def seg(mask):
        n = int(mask.sum())
        b = int(d.loc[mask, "_bad"].sum()) if n else 0
        return n, b, (b / n if n else np.nan)

    # 1. 总览
    overview = pd.DataFrame({
        "指标": ["参与分析样本量", "总坏样本数", "总逾期率", "因分数缺失剔除行数"],
        "值":   [N, N_bad, N_bad / N if N else np.nan, n_drop],
    })

    # 2. 老/新模型整体对比
    def model_stats(rej_mask):
        rn, rb, rr = seg(rej_mask)
        pn, pb, pr = seg(~rej_mask)
        return {"拒单数": rn, "拒单率": rn / N if N else np.nan, "拒单逾期率": rr,
                "通过数": pn, "通过率": pn / N if N else np.nan, "通过逾期率": pr}

    cmp_tbl = pd.DataFrame({
        "老模型": model_stats(d["old_reject"]),
        "新模型": model_stats(d["new_reject"]),
    }).T

    # 3. 四分段交叉表
    segs = {
        "A 双过 (老过&新过)":     (~d["old_reject"]) & (~d["new_reject"]),
        "B Swap Out (老过&新拒)": (~d["old_reject"]) & (d["new_reject"]),
        "C Swap In  (老拒&新过)": (d["old_reject"]) & (~d["new_reject"]),
        "D 双拒 (老拒&新拒)":     (d["old_reject"]) & (d["new_reject"]),
    }
    rows = []
    for name, m in segs.items():
        n, b, rate = seg(m)
        rows.append({"分段": name, "样本数": n, "样本占比": n / N if N else np.nan,
                     "坏样本数": b, "逾期率": rate})
    seg_tbl = pd.DataFrame(rows).set_index("分段")

    # 4. Swap 汇总
    old_rej_n  = seg_tbl.loc["C Swap In  (老拒&新过)", "样本数"] + seg_tbl.loc["D 双拒 (老拒&新拒)", "样本数"]
    old_pass_n = seg_tbl.loc["A 双过 (老过&新过)", "样本数"] + seg_tbl.loc["B Swap Out (老过&新拒)", "样本数"]

    def swap_row(key, denom):
        r = seg_tbl.loc[key]
        n = int(r["样本数"])
        return {"样本数": n, "占总数": n / N if N else np.nan,
                "坏样本数": int(r["坏样本数"]), "逾期率": r["逾期率"],
                "相对率": (n / denom) if denom else np.nan}

    swap_tbl = pd.DataFrame({
        "Swap Out (老过→新拒)": swap_row("B Swap Out (老过&新拒)", old_pass_n),
        "Swap In  (老拒→新过)": swap_row("C Swap In  (老拒&新过)", old_rej_n),
    }).T
    swap_tbl.index.name = "Swap类型"
    swap_tbl["相对率口径"] = ["SwapOut / 老通过池", "SwapIn / 老拒单池"]

    # 5. 通过池净影响
    net_impact = pd.DataFrame({
        "指标": ["老模型通过池逾期率", "新模型通过池逾期率", "通过池逾期率变化",
                 "SwapIn 坏样本", "SwapOut 坏样本"],
        "值":   [cmp_tbl.loc["老模型", "通过逾期率"], cmp_tbl.loc["新模型", "通过逾期率"],
                 cmp_tbl.loc["新模型", "通过逾期率"] - cmp_tbl.loc["老模型", "通过逾期率"],
                 int(seg_tbl.loc["C Swap In  (老拒&新过)", "坏样本数"]),
                 int(seg_tbl.loc["B Swap Out (老过&新拒)", "坏样本数"])],
    })

    tables = {"总览": overview, "模型对比": cmp_tbl, "分段交叉表": seg_tbl,
              "Swap汇总": swap_tbl, "通过池净影响": net_impact, "明细": d}

    def _show(df, fmt=None):
        try:
            display(df.style.format(fmt) if fmt else df)
        except Exception:
            display(df)

    if display_result:
        _show(overview.set_index("指标").T)
        _show(cmp_tbl, {"拒单数": "{:,.0f}", "通过数": "{:,.0f}", "拒单率": "{:.2%}",
                        "通过率": "{:.2%}", "拒单逾期率": "{:.2%}", "通过逾期率": "{:.2%}"})
        _show(seg_tbl, {"样本数": "{:,.0f}", "坏样本数": "{:,.0f}",
                        "样本占比": "{:.2%}", "逾期率": "{:.2%}"})
        _show(swap_tbl, {"样本数": "{:,.0f}", "坏样本数": "{:,.0f}", "占总数": "{:.2%}",
                         "逾期率": "{:.2%}", "相对率": "{:.2%}"})
        _show(net_impact.set_index("指标").T)

    return tables

# ============ Jupyter 运行 ============
# DF = sample_new          # 或 pd.read_excel("sample_new.xlsx")
# tables = swap_in_out(DF)
```

---

## 六、实测结果（工程机械 · 样本 3867）

样本量 3867，总坏样本 672，总逾期率 17.38%。

### 模型对比

|  | 老模型 | 新模型 |
| --- | --- | --- |
| 拒单率 | 12.80% (495) | 14.27% (552) |
| 拒单逾期率 | 41.82% | **44.38%** |
| 通过率 | 87.20% (3372) | 85.73% (3315) |
| 通过逾期率 | 13.79% | **12.88%** |

### 四象限交叉

| 分段 | 样本数 | 占比 | 坏样本 | 逾期率 |
| --- | --- | --- | --- | --- |
| A 双过 | 3156 | 81.61% | 386 | 12.23% |
| B Swap Out | 216 | 5.59% | 79 | 36.57% |
| C Swap In | 159 | 4.11% | 41 | 25.79% |
| D 双拒 | 336 | 8.69% | 166 | 49.40% |

### 结论

- **新模型拒单区更"脏"**：拒单逾期率 41.8% → 44.4%，切点更准。
- **Swap Out = 216 人**（占老通过池 6.41%），逾期率 **36.57%**，远高于通过池 13.79% → 新模型正确多挡了这批高风险。
- **Swap In = 159 人**（占老拒单池 32.12%），逾期率 **25.79%** → 低于老拒单池 41.82%，但仍高于通过池 13.79%，属**净风险增加**。
- **净影响**：SwapOut 挡掉 79 个坏样本，SwapIn 放进 41 个 → 通过池净减 **38 个坏样本**；通过池逾期率 13.79% → 12.88%（**−0.91pp**）。

---

## 七、注意事项与坑

- **阈值不等价**：新模型拒单率 14.27% > 老模型 12.80%，多拒了 57 人。通过逾期率下降既来自"模型更准"也来自"拒得更多"。严格对比应再跑一版**同拒单率对齐**（调新模型阈值使其拒单率 = 12.80%）。
- **Swap In 客群要单独评估**：被捞回的 159 人逾期率 25.79%，是新增风险敞口，建议看是否命中其他反欺诈/授信规则。
- **样本口径**：Swap 分析应尽量用**新模型的样本外（OOT）样本**，同一样本上评估会高估新模型表现。
- **高分拒单模型**：若你的模型高分拒单，把 `<=` 改为 `>=`，Swap In/Out 定义随之镜像。
- **缺失处理**：分数为空的样本会被剔除并计数，不要把其当成通过或拒单。

---

**相关文件**

- 代码：`工程机械/swap_in_out.py`
- 数据：`工程机械/sample_new`（老分 `m20240812CdUAxgbrndScore`，新分 `m2025V1CdAllUAJL15m02u02_ctbexpScore`）