# GBDT 经验参数详解与训练流程

> 整理日期：2026-12-10
> 

> 适用配置：`params_adjust: exp` 档经验参数（强正则保守版）
> 

> 算法：XGBoost 2.0.3 / CatBoost 1.2.2 / LightGBM 4.3.0
> 

---

## 目录（大纲）

1. 什么是经验调参（exp）
2. 读懂参数前的五个基础公式
3. XGBoost 参数逐项详解
4. CatBoost 参数逐项详解
5. LightGBM 参数逐项详解
6. 三家横向对比与异同点详细分析
7. 完整训练流程（参数全标注版）
8. 真实训练配置详解（run_lgb 全参数）
9. 数值演示
10. 参数 → 流程位置对照总表
11. 常见问题 FAQ
12. 设计哲学与使用注意

---

## 1. 什么是经验调参（exp）

| 方式 | 含义 | 特点 |
| --- | --- | --- |
| **exp 经验参数** | 直接使用人工沉淀的「历史项目验证过、普遍稳健」的超参数，搜索空间为零 | 秒级出结果、可复现，是基线 |
| bayesian 贝叶斯优化 | 在给定搜索空间（`params_sel`）内用 BO 搜索最优组合 | 精度高、耗时长 |
| grid 网格搜索 | 逐组合遍历（仅 LR 等小空间场景） | 空间大时爆炸 |
| ada 自适应 | 训后按过拟合/欠拟合诊断规则自动微调 | 折中方案 |

**exp 的三个本质特征：**

1. 搜索空间为零——把「调参」变成「直接给一组保守但可靠的值」；
2. **树的棵数不写死**——由早停（`early_stopping_rounds`）自动确定，是训练的「产出」而非「输入」；
3. 带长尾小数的值（0.054、0.926、0.691 等）基本都是历史贝叶斯优化最优点的固化——「经验」不是拍脑袋，是历代项目调参结果的地层。

在新版 risk-modeling 流水线中，exp 对应 `params_adjust: exp`，与 `model_type_list` 做笛卡尔积（旧框架 `selection_method: ['xgbexp','ctbexp','lgbexp']` 的等价写法）。部署模型名后缀沿用「算法×调参」规则（如 `xgbexp / ctbexp / lgbexp`），标签与算法一一配对、不可交叉使用。

---

## 2. 读懂参数前的五个基础公式

三个框架（xgb / ctb / lgb）本质都是同一个梯度提升机制，所有参数都是围绕这套机制的旋钮。

### 2.1 加法模型（boosting 的骨架）

```
F_m(x) = F_{m-1}(x) + η · f_m(x)
```

- `F`：log-odds 账本（不是概率空间直接加，加完统一过 sigmoid）
- `f_m`：第 m 棵树（作为函数：样本 x 落到的叶子所存的 w）
- `η`：学习率，每棵树的意见打折后累加

最终预测：`p = sigmoid(F_0 + η · Σ f_m(x))`

### 2.2 一阶 / 二阶梯度（每轮重算的移动靶）

**每棵树拟合“损失对当前模型输出的一阶梯度”定方向，XGBoost 系再用二阶梯度（Hessian）定步长** 

对二分类交叉熵 `L = −[y·log p + (1−y)·log(1−p)]`，链式法则中 `p(1−p)` 正好约掉：

```
g_i = p_i − y_i          ← 一阶：方向与幅度（「欠账清单」）
h_i = p_i(1−p_i) ≤ 0.25  ← 二阶：曲率（「梯度可信度」）
```

- g 负数 = 风险被低估（该加分）；正数 = 高估（该减分）；接近 0 = 已还清
- h ≈ 0.25×等效样本量（概率居中时取上界）——这是 `min_child_weight` 的原料

### 2.3 叶子值（牛顿步的解析解）

树结构定下后，目标函数按叶子可分解，对每个叶子的 w 求导令零：

```
w* = −G / (H + λ)      （G/H = 叶内一阶/二阶梯度之和）
```

之后经 `reg_alpha`（弱叶子归零）、`max_delta_step`（±限位）修剪。叶子值 ≈ 「这批人集体欠的账，按证据量分摊后每人该补的力度」。

### 2.4 分裂增益（选切点的标尺）

```
Gain = ½[ G_L²/(H_L+λ) + G_R²/(H_R+λ) − (G_L+G_R)²/(H_L+H_R+λ) ] − γ
```

三项 = 左孩子说不清程度 + 右孩子说不清程度 − 分之前说不清程度，再减 γ 的「分裂税」。**Gain > 0 且过资格赛才允许分裂。**

### 2.5 早停（树数的产出机制）

每轮在验证集算 `eval_metric`（AUC），**连续 `early_stopping_rounds` 轮无提升即停**，记最优轮数 `best_iteration`。典型曲线：升 → 平 → 降（降 = 开始背训练集噪声）。

---

## 3. XGBoost 参数逐项详解

```python
'xgboost': {
    "booster": "gbtree",             # 基学习器：树（备选 gblinear=正则线性 / dart=带Dropout）
    "objective": "binary:logistic",  # 损失：二分类交叉熵，输出概率（下游转分数的前提）
    "nthread": 16,                   # 并行线程数（快；注意多线程浮点求和顺序不定，非比特级可复现）
    "verbosity": 0,                  # 静默日志
    "eval_metric": "auc",            # 早停与选优的裁判（不参与梯度计算）
    "eta": 0.03,                     # 学习率：每棵树贡献 ×0.03 再累加
    "gamma": 5,                      # 分裂最小增益：Gain ≤ 5 的分裂直接不发生（强预剪枝）
    "max_depth": 3,                  # 交互阶数上限（是上限不是目标；γ/H 约束下常长不满）
    "min_child_weight": 100,         # 孩子节点最小 Hessian 和（≈400 等效样本）
    "max_delta_step": 5,             # 叶子输出硬限位 |w| ≤ 5（不平衡保险丝）
    "subsample": 0.7,                # 行采样：每棵树独立抽 70% 样本
    "colsample_bytree": 0.5,         # 列采样：每棵树建树前抽 50% 特征（树内共用）
    "reg_lambda": 20,                # L2 正则：w*=−G/(H+λ) 的分母垫底 + 压分裂增益
    "reg_alpha": 1,                  # L1 正则：把弱叶子输出推到恰好 0（事后稀疏化）
    "seed": 88,                      # 固定随机种子（抽签序列可复现）
}
```

### 逐项原理与作用

**booster: gbtree** —— 原理：基学习器三选一，树是分段常数函数，自动捕捉非线性与交互。作用：风控特征非线性强，gbtree 是唯一合理选项（gblinear 等价逻辑回归；dart 带随机性不利复现）。

**objective: binary:logistic** —— 原理：交叉熵，内部输出 log-odds 过 sigmoid 得概率。作用：决定「训练什么」——下游转分数、AUC/KS/PSI 全依赖概率输出，不能用排序目标替代。

**eval_metric: auc** —— 原理：不参与梯度，只负责每轮评估。作用：树加到「排序能力不再提升」为止；KS 与 AUC 同源，对风控通用。

**nthread: 16** —— 提速；代价是多线程浮点累加顺序不定 → 两次训练可能有极微小差异（种子仍固定）。要严格比特级可复现时需知道这个取舍。

**eta: 0.03（学习率）** —— 原理：shrinkage，每棵树输出乘 η 再累加，梯度下降的步长。η 与树数是耦合旋钮：η 小 → 需要的树多（交给早停平衡）。作用：0.03 配合强正则是「小步长 + 弱树 + 多轮」的稳态配方。

**gamma: 5（分裂最小增益）** —— 原理：预剪枝阈值，在 `Gain` 公式末尾收税；且 λ=20 已压低了 Gain 基数，γ=5 是在压低后基数上再设门槛——双重保守。作用：只有「目标函数改善巨大」的分裂才被允许，大多数噪声分裂被掐死。

**max_depth: 3** —— 原理：深度 = 交互阶数上限（深度 3 允许两阶交互）。作用：**深度是上限不是目标**——γ=5 + min_child_weight=100 下树常长不满；放开深度是为了让真正强的交互进来，进不来的全靠约束挡住。

**min_child_weight: 100** —— 原理：孩子的 Hessian 和下限。由 `h = p(1−p) ≤ 0.25` 反推：H=100 ≈ 叶子至少 400 个等效样本（概率越极端 h 越小，需要更多样本）。双重起效：H 还在 `w*=−G/(H+λ)` 的分母里。作用：凭几十个样本形成的「噪声叶子」彻底不允许存在。

**max_delta_step: 5** —— 原理：给每片叶子的输出加 `|w| ≤ 5`（log-odds 尺度，5 对应概率 0.0067~0.9933），且分裂增益按截断后的 w 计算。作用：极端不平衡下 Hessian 趋零 → 牛顿步 `−G/(H+λ)` 爆炸 → 单棵树把样本概率一步打到 0/1 并震荡。它是**硬限位**（与 λ 的软阻尼、η 的全局调速互补）：正常叶子永不触发，只在水深火热时兜底。官方建议 1~10，5 取中段；在 λ=20 + H≥100 的配置下几乎不会触发，属「免费保险」。

**subsample: 0.7（行采样）** —— 原理：随机梯度思想，各树在不同子样本上学习，误差不相关 → 方差下降。作用：抗过拟合 + 提速；<0.5 欠拟合，>0.95 等于没开。

**colsample_bytree: 0.5（列采样）** —— 原理：建每棵树前抽一半特征（树内所有节点共用同一子集；另有 bylevel/bynode 粒度，本配置未用）。作用：树模型对强共线特征会「随机站队」，列采样稀释共线、强迫树间看不同特征组合。0.7 行 × 0.5 列 = 单棵树信息量只剩 35%，抗过拟合主力之一。

**reg_lambda: 20（L2 正则）** —— 本配置最核心的加正则动作：直接改叶子输出公式 `w* = −G/(H+λ)`，每个叶子的输出被系统性压缩（G 不大时 w 接近 0）；同时 λ 出现在 Gain 分母里天然抑制分裂。库默认 1 → 20，等于把所有叶子的「发言权」整体调小。

**reg_alpha: 1（L1 正则）** —— 在 λ 基础上再把小权重叶子的输出直接推到**恰好 0**：即使树长出了叶子，弱叶子也不说话，等价「事后稀疏化剪枝」。

**seed: 88** —— 固定的是**整个抽签序列**：第 1 棵、第 2 棵……每棵树抽到的子集按顺序消耗随机数流。重跑时分毫不差 = 可复现的准确含义是「确定的差异，而非相同的重复」。

---

## 4. CatBoost 参数逐项详解

```python
'catboost': {
    "bootstrap_type": "Bernoulli",   # 采样机制：每个样本独立以 subsample 概率入选
    "loss_function": "Logloss",      # 二分类交叉熵
    "boosting_type": "Ordered",      # 有序提升：对每个样本用「没见过它」的模型算梯度（无偏）
    "thread_count": 16,              # 并行线程（Ordered 本身慢，是必要补偿）
    "eval_metric": "AUC",            # 早停与选优依据
    "random_seed": 88,               # 固定种子
    "learning_rate": 0.03,           # 学习率：三家里与 xgb 并列最保守
    "max_depth": 5,                  # 对称树深度：5 个判断 → 32 叶查找表
    "subsample": 0.7,                # 行采样（仅 Bernoulli/MVS/Poisson 下生效）
    "rsm": 0.5,                      # 列采样（= colsample_bylevel，每层重抽）
    "l2_leaf_reg": 20,               # 叶子值 L2 正则（库默认 3 → 20，大幅加严）
    "min_data_in_leaf": 100,         # 叶子最小样本数（库默认 1 → 100）
}
```

### 逐项原理与作用

**bootstrap_type: Bernoulli** —— 原理：CatBoost 自助采样四选一（Bayesian 指数赋权 / Bernoulli 硬币抽样 / MVS 最小方差 / Poisson 有放回），**`subsample` 只在 Bernoulli/MVS/Poisson 下生效**。作用：选 Bernoulli 就是为了配合 subsample=0.7 做行采样。

**loss_function: Logloss / eval_metric: AUC** —— 与 xgb 同义：交叉熵训练 + AUC 早停。

**boosting_type: Ordered（这套配置的灵魂）** —— 原理：普通（Plain）boosting 中，算样本梯度用的模型「见过这个样本」（既是裁判又是运动员），梯度系统性偏乐观（目标泄露），样本越少越严重。Ordered 借鉴在线学习：给每个样本算残差时用「训练序列中没见过它」的模型，保证梯度无偏。作用：小样本下偏差显著更低、跨期更稳；代价是训练慢、内存高（维护一组增量模型）。风控单期样本不大、对稳定性敏感，宁可慢也用 Ordered。

**thread_count: 16** —— Ordered 本身慢，16 线程是必要的速度补偿（同样有浮点非确定性代价）。

**learning_rate: 0.03** —— 与 Ordered（每棵树信息更干净）+ 强采样组合，走「慢而稳」路线。

**max_depth: 5** —— 对称树（oblivious）：同层所有节点用同一个分裂条件，整棵树 = 5 个判断 → 32 叶查找表，自由参数只有 32 个，**正则化是结构性的**。放开到 5 是为了表达力，被 `min_data_in_leaf: 100` 和 `l2_leaf_reg: 20` 压住——允许长，不允许随便长。三家防过拟合路线不同：xgb 靠砍深度，ctb 靠机制本身。

**subsample: 0.7** —— Bernoulli 行采样。CatBoost 防过拟合主力是 Ordered + 对称树，行采样是辅助。

**rsm: 0.5** —— Random Subspace Method，等价 colsample_bytree。注意粒度：源码中 `rsm` 是 `colsample_bylevel` 的同义词 → **每层重抽**，同一棵树不同层看到的特征子集都不一样。

**l2_leaf_reg: 20（L2 叶正则）** —— CatBoost 版 reg_lambda：叶子值（log-odds 增量）的 L2 惩罚，库默认 3 → 20，把每个叶子的发言权整体压小。在 Ordered 的无偏梯度之上再叠叶重收缩。

**min_data_in_leaf: 100** —— 叶子内训练样本少于 100 的分裂不搜索（文档原话：不去搜索不满足该权重的分裂）。对称树已有结构正则，这里再加容量下限——防止「整层分裂只为切开几十个样本」。

**random_seed: 88** —— 同前。

---

## 5. LightGBM 参数逐项详解

```python
'lightgbm': {
    "boosting_type": "gbdt",         # 经典梯度提升（备选 goss/dart 均带随机性，dart 早停失效）
    "objective": "binary",           # 二分类交叉熵
    "nthread": 16,                   # 并行线程
    "metric": "auc",                 # 早停与选优依据
    "seed": 88,                      # 固定种子
    "learning_rate": 0.02,           # 学习率：三家里最小（小树×小步长×多棵数）
    "num_leaves": 15,                # 叶子数：leaf-wise 生长的复杂度主控（≈满深度4）
    "max_depth": 4,                  # 深度上限：与 num_leaves 双闸门
    "min_child_samples": 200,        # 叶子最小样本数（直接数人头，库默认 20 → 200）
    "min_child_weight": 100,         # 叶子最小 Hessian 和（≈400 等效样本，与上条双保险）
    "subsample": 0.7,                # 行采样比例（bagging_fraction 别名）
    "bagging_freq": 1,               # 每 1 轮重抽一次（必须 >0 行采样才生效）
    "colsample_bytree": 0.5,         # 列采样（feature_fraction 别名，每棵树抽一次）
    "reg_alpha": 5,                  # L1 正则（原配置完全没有，直接拉到 5）
    "reg_lambda": 20,                # L2 正则（同上，leaf-wise 树的标准强正则姿势）
    "verbose": -1,                   # 静默日志
}
```

### 逐项原理与作用

理解这份参数的钥匙：**LightGBM 是 leaf-wise 生长**——每轮全局挑增益最大的叶子继续分裂（xgboost 传统是 level-wise 逐层长满），所以复杂度主控旋钮是 `num_leaves` 而非树深。

**boosting_type: gbdt** —— 备选 `goss`（单边梯度采样，加速）和 `dart`（Dropout 式弃树）都引入随机性，且 dart 下早停失效——复现与评审麻烦，经验参数选最稳的 gbdt。

**objective: binary / metric: auc** —— 同前，交叉熵 + AUC 早停。

**learning_rate: 0.02** —— 三家里最小（旧版 0.133 → 0.02，降近 7 倍）：彻底推翻「leaf-wise 大叶快长」，改走「小树 × 小步长 × 多棵数」的稳态路线，树数全由早停决定。

**num_leaves: 15（主控容量）** —— leaf-wise 下复杂度的主旋钮。15 叶 ≈ 满深度 4 的信息量（31 → 15 容量约减半），单棵表达力砍掉，靠集成与早停补。

**max_depth: 4（深度上限）** —— 给 leaf-wise 再上一道保险：无论增益多大不超过 4 层（4 阶交互）。num_leaves 管「总共多大」，max_depth 管「最深多深」，双闸门。

**min_child_samples: 200（人头门槛）** —— 叶子内样本 <200 不再分裂，最直观的防噪声叶子手段，库默认 20 → 200 十倍加严。

**min_child_weight: 100（Hessian 门槛）** —— 与 xgb 同义，H=100 ≈ 约 400 等效样本。与 min_child_samples=200 **双保险、先到先停**：概率居中（p≈0.5）时 Hessian 约束（≈400）先卡住；概率极端时 Hessian 约束卡得更早。

**subsample: 0.7 + bagging_freq: 1** —— 必须_freq>0 行采样才生效；freq=1 = 每轮重抽（旧配置 freq=9 是「9 棵树共用一次抽样」的折中），随机性最足、树间独立性最强，与「小步长多棵数」配套。

**colsample_bytree: 0.5** —— 每棵树抽一半特征（lgb 的 feature_fraction 别名）。

**reg_alpha: 5 / reg_lambda: 20（L1/L2 叶正则）** —— 与 xgb 同机理：λ=20 把 `w* = −G/(H+λ)` 的叶子输出整体压小，α=5 把弱叶子直接推到 0。lgb 原配置完全没有这两项（库默认 0）——leaf-wise 树最容易在末端长出激进叶子，用叶重正则压住它是 lgb 生态的标准强正则姿势。

**verbose: -1 / seed: 88** —— 静默 + 确定性。

---

## 6. 三家横向对比与异同点详细分析

### 6.1 核心共同点：同一套数学地基的三种实现

三家本质是**同一篇公式的三种工程实现**——这也是为什么任何一家的经验参数都能在另外两家找到对应旋钮：

1. **同一个加法模型**：`F_m = F_{m−1} + η·f_m`——串行接力、log-odds 累加、sigmoid 输出概率；
2. **同一个拟合目标**：损失的一阶梯度定方向（g = p−y）+ 二阶梯度定步长（h = p(1−p)）——三个库内部计算完全同构；
3. **同一个叶子值公式**：牛顿步 `w* = −G/(H+λ)`——catboost 的 `l2_leaf_reg` 就是 λ，lightgbm 的 `reg_lambda` 也是 λ，名字不同、地位相同；
4. **同一套防过拟合组件**：行/列采样、叶子约束、树容量上限、学习率收缩、早停——只是名字与默认值不同；
5. **同一个先验起点**：F₀ 自动从训练标签估计（xgb 2.0+ 自动 base_score / lgb `boost_from_average` / ctb `auto_calc_bias`）；
6. **同一个预测流程**：每个样本穿全部树、逐树查表取 w、乘 η 累加、过 sigmoid。

> **推论：三家的差异不在"数学"，而在"每轮梯度怎么算、树怎么长、正则怎么织"这些工程与统计选择上。** 所以换库 = 换旋钮名字，不换世界观。
> 

### 6.2 差异总览表（本配置视角）

| 概念 | XGBoost | CatBoost | LightGBM |
| --- | --- | --- | --- |
| 学习率 | eta=0.03 | learning_rate=0.03 | learning_rate=0.02 |
| 单棵树容量 | max_depth=3 | max_depth=5（对称树，结构正则） | num_leaves=15 + max_depth=4 |
| 叶子约束 | min_child_weight=100 | min_data_in_leaf=100 | min_child_samples=200 + min_child_weight=100 |
| 剪枝 | gamma=5 | —（对称树天然剪枝） | —（靠叶子约束） |
| 行采样 | subsample=0.7（每棵树抽） | subsample=0.7（Bernoulli，每棵树抽） | subsample=0.7 + bagging_freq=1（每轮重抽） |
| 列采样 | colsample_bytree=0.5（每棵树抽） | rsm=0.5（= colsample_bylevel，每层抽） | colsample_bytree=0.5（每棵树抽） |
| 叶重正则 | reg_lambda=20 + reg_alpha=1 | l2_leaf_reg=20（无 L1） | reg_lambda=20 + reg_alpha=5 |
| 不平衡/稳定 | max_delta_step=5 | Ordered boosting | — |
| 生长方式 | level-wise 逐层 | 对称树（整层共享一个条件） | leaf-wise 挑最肥叶子 |
| 类别特征 | 不原生支持，需自行编码 | Ordered Target Statistics（招牌能力） | 原生类别直方图 |
| F₀（先验） | base_score 自动估计（2.0+） | auto_calc_bias 自动 | boost_from_average 自动 |

三家的 F₀ 默认都从训练标签自动计算：**F₀ = ln(坏样本数/好样本数) = logit(坏样本率)**（注意：坏样本率 = 坏样本数/总样本数，几率 = 坏样本数/好样本数，F₀ 是对几率取 ln）。

### 6.3 逐维度差异详解

#### ① 树的生长策略——结构哲学的分水岭

|  | XGBoost | LightGBM | CatBoost |
| --- | --- | --- | --- |
| 策略 | level-wise 逐层长满 | leaf-wise 挑全局最大增益叶子继续分 | 对称树（oblivious）：同层所有节点共享一个分裂条件 |
| 优点 | 均衡、易并行、实现直观 | 增益大的地方先长深，计算效率高 | 自由参数最少（深度 d → 2^d 个叶子值），**结构即正则**，同层可并行、预测可位运算加速 |
| 缺点 | 层内低增益节点浪费算力 | 容易长偏，必须 num_leaves/max_depth 双闸门 | 表达力受限（同层只能一个条件），精细模式弱于 leaf-wise |
| 复杂度主控 | max_depth | num_leaves（深度做保险） | max_depth |

本质：**同是"贪心+增益"，三家的贪心范围不同**——xgb 在层内贪、lgb 在全树贪、ctb 整层只做一次贪。

#### ② 梯度估计的偏差处理——三家最深的哲学差异

- **XGB / LGB**：常规 boosting——第 m 轮的梯度由「见过全部样本」的当前模型计算，存在**自影响导致的系统性乐观**（记忆把残差冲淡），样本越少越明显；
- **CatBoost Ordered**：随机排列 + 翻倍前缀检查点，每个样本的梯度永远出自「没见过它」的模型 → **训练信号自带样本外属性**，小样本抗过拟合显著更好；
- **兜底思路不同**：XGB/LGB 是"信号有偏、验收无偏"——靠 test/OOT 早停与评审关卡在事后拦截乐观；CatBoost 是"信号本身就无偏"——从源头消除。代价：Ordered 慢数倍、内存高。
- 选用逻辑：小样本（单期几千~几万）Ordered 的无偏收益 > 速度成本；大样本自影响被稀释，Plain 即可。

#### ③ 类别特征处理——实用差异最大的一项

- **XGBoost**：不原生支持，需自行编码（one-hot / 手工 target encoding——后者若不严格按折交叉计算，容易引入**目标编码泄露**）；
- **LightGBM**：原生支持类别特征（类别直方图上找最优切分组合），内部有平滑防泄露（cat_smooth），高基数类别需注意过拟合；
- **CatBoost**：招牌能力——**Ordered Target Statistics**：目标编码统计量用「没见过该样本的前缀」计算，与 Ordered boosting 同源同纪律，泄露防护最彻底；
- **风控场景**：本配置特征以数值/分箱 WOE 为主，此维度差异不大；若含渠道、学历、车型等高基数类别列，CatBoost 优势凸显。

#### ④ 分裂点搜索

- **XGBoost**：预排序精确搜索 + 直方图近似（hist，主流默认）；
- **LightGBM**：直方图原生 + GOSS 单边梯度采样 + EFB 互斥特征捆绑——大数据高维最快；
- **CatBoost**：对称树 + ordered statistics，切分方式与排序统计绑定；
- **共同点**：候选切点都来自分桶边界，「每个特征 × 每个分桶边界算增益、增量累加 G/H」的骨架一致——直方图把 O(n×特征) 的节点搜索压到 O(桶数×特征)。

#### ⑤ 正则化体系：显式派 vs 约束派 vs 结构派

- **XGBoost（显式派）**：正则写成公式——γ 分裂税、λ/α 叶重正则、min_child_weight、max_delta_step，全部从二阶泰勒目标函数推导，语义最清晰；
- **LightGBM（约束派）**：正则写成约束——叶子数上限、min_child_samples 人头门槛、λ/α 同样可用；leaf-wise 生长末端激进，更需要叶重正则压住；
- **CatBoost（结构派）**：正则织进结构——对称树本身就是强正则、Ordered 的无偏信号也是一种"信息正则"、外加 l2_leaf_reg 与 min_data_in_leaf；
- **口碑**：CatBoost 以「默认参数即可用」著称，XGB/LGB 更依赖调参经验。
- 一句话：**XGB 把正则写成公式，LGB 把正则写成约束，CTB 把正则织进结构。**

#### ⑥ 缺失值与工程细节

- **XGB / LGB**：分裂时自动学习「缺失样本往哪边走」的默认方向（sparsity-aware），对风控高缺失特征友好；
- **CatBoost**：数值特征缺失按 `nan_mode` 处理（默认当最小值，可改 Max/Forbidden），行为与前两家不同，高缺失列建议先分箱或显式缺失组；
- 通用提醒：高缺失特征的行为应在 EDA/穿越校验阶段单独审视，三家都建议显式「缺失组」而非依赖库的隐式处理。

#### ⑦ 速度与并行

- **LightGBM**：直方图 + GOSS + EFB 三件套，大数据高维场景最快；
- **XGBoost**：hist 模式接近 LGB，生态与工具链最全；
- **CatBoost**：CPU 上 Ordered 因前缀串行依赖难并行而最慢，GPU 有专门优化；
- **共同点**：多线程浮点求和顺序不定 → 严格比特级复现需单线程（`nthread=1`），这是「提速 16 线程 vs 严格复现」取舍的根源。

### 6.4 选型速查（风控视角）

| 场景 | 首选 | 理由 |
| --- | --- | --- |
| 单期样本几千~几万、追求跨期稳定 | **CatBoost (Ordered)** | 无偏梯度信号，小样本抗过拟合最强 |
| 大数据 / 高维特征 / 追求速度 | **LightGBM** | 直方图 + GOSS + EFB 三件套 |
| 工具链成熟度、灵活定制 | **XGBoost** | 参数体系完整、社区生态最广 |
| 高基数类别特征多（渠道/学历/车型等） | CatBoost / LightGBM | 原生目标编码与类别直方图 |

### 6.5 本配置为什么三家都跑

`model_type_list: [xgboost, lightgbm, catboost]` + `params_adjust: exp`：三家在**同一份宽表、同一套评审阈值**下各出一版模型，评审关卡（test KS / OOT KS / AUC gap / PSI）选最优——**不押注任何一家的哲学，用统一验收标准让数据投票**。部署模型名后缀（xgbexp / lgbexp / ctbexp）记录这版模型来自哪家，跨期复盘时可直接对比三家在同一客群上的退化速度。

## 7. 完整训练流程（参数全标注版）

### 7.1 阶段 0：开训准备

```
1. 数据切分：train / test（早停监控）/ OOT（跨期验证，不参与训练）
   本配置特例：test_set=[] 且 use_oot_for_earlystop=True → 无 test 集，早停直接监控 OOT（详见 §8.2）
2. 装载参数：EXP_PARAMS
3. ★ 计算 F₀ = ln(坏样本数/好样本数)     ← 只能用训练集标签（用 test/OOT 即泄露）
   例：坏率 2% → F₀ = ln(2/98) ≈ −3.89
4. 初始化账本：所有样本预测 = F₀
```

### 7.2 每轮迭代（m = 1, 2, 3, … 直到早停）

**① 打分**　`p_i = sigmoid(F_{m−1}(x_i))`（第 1 轮 = sigmoid(F₀)，全员 0.02）

**② 求梯度**　`g_i = p_i − y_i`，`h_i = p_i(1−p_i)` —— 在全部样本上、用新模型重算

> 由 `objective` 决定形式；`eval_metric` 不参与此步。**梯度是移动靶：被上一棵树纠正的样本欠账变小，下一棵树面对的是新账本——这是树间接力的信号本身**
> 

**③ 采样**（每棵树独立抽签，seed=88 固定序列）

> - `subsample=0.7`：抽 70% 样本（xgb/lgb 每棵树独立抽；lgb 由 `bagging_freq=1` 控制每轮重抽；ctb 由 `bootstrap_type=Bernoulli` 使其生效）
> 

> - `colsample_bytree=0.5`：抽 50% 特征（xgb/lgb 每棵树抽一次树内共用；ctb `rsm=0.5` 每层重抽）
> 

> - `nthread/thread_count=16`：并行算直方图
> 

**④ 长树**（每个节点递归执行，贪心、无回溯）

```
a. 枚举候选切点：特征 × 分桶边界（直方图增量累加 G/H，搜索量 ≈ 特征数 × 桶数）
b. 每个候选切点算 G_L, H_L, G_R, H_R
c. 资格赛（在「选最大」之前过滤，不合格直接淘汰）：
     H_L、H_R ≥ min_child_weight(100)              ← 叶子必须够「重」（≈400 等效样本）
     孩子样本数 ≥ min_data_in_leaf(100/ctb)、min_child_samples(200/lgb)
     容量未达上限：max_depth(3/5/4)、num_leaves(15)
d. 给合格者算增益：
     Gain = ½[G_L²/(H_L+λ) + G_R²/(H_R+λ) − G²/(H+λ)] − γ
            └─ reg_lambda(20) 在分母压增益 ─┘        gamma(5) 收分裂税
e. 取合格者中 Gain 最大的一对分裂；对左右孩子各自回到 a（孩子用自己局部的 G/H）
f. 节点无法分裂时封叶，叶子值：
     w* = −G/(H+λ)                                ← reg_lambda(20)/l2_leaf_reg(20) 压幅
     w* = clip(w*, ±max_delta_step(5))            ← 硬限位保险丝
     （reg_alpha=1/5 额外把弱叶子推到 0）
     同一叶子里所有样本拿同一个 w（树是分段常数函数）
```

**⑤ 并入**　`F_m = F_{m−1} + η·f_m`

> `eta/learning_rate (0.03/0.03/0.02)`：整棵树所有叶子统一打折——叶子存的 w=1.61，实际记账 0.048。η 挂在累加环节而非叶子里：调 η 不用重算叶子值
> 

**⑥ 监控与终止**

> 在验证集算 `eval_metric=auc`；连续 `EARLY_STOP=100` 轮无提升 → 停，模型自动回退到 best_iteration。**树的棵数在这里产出**
> 

> 监控集是谁：有 test 用 test；**本配置 test_set=[] 且 `use_oot_for_earlystop=True` → 直接监控 OOT**（源码证据与两种模式对照见 §8.2）
> 

### 7.3 收尾

```
7. 早停回调已把模型回退到 best_iteration（LightGBM predict 默认按最优轮输出），本配置无复训步骤；
   addoot=True 时才会额外用调好的参数合并 train+OOT 重训一个补充模型（本配置 False，见 §8.3）
8. 特征重要性（gain/split）→ p_to_score → test/OOT 的 AUC、KS、PSI → 评审关卡
9. 预测打分：F(x) = F₀ + η·Σf_m(x) → sigmoid → p → 分数
   - 每个样本穿过全部 M 棵树（预测没有「没出现过」的说法，每棵树必落唯一叶子）
   - 缺失值按训练时学到的默认方向走
   - 「参与训练」只决定你有没有帮着定叶子值；预测面前人人平等（OOT/线上新客同理）
```

---

## 8. 真实训练配置详解（run_lgb 全参数）

> 本章对应实际投入使用的训练入口 `run_lgb`（modeling_train_simple 框架），参数含义以框架源码为准（[main.py](http://main.py) / lightgbm_[train.py](http://train.py)，已在本地核对）。前文 §3-§5 已逐项注释三家经验参数，本章补齐「配置里出现、前文没讲」的部分，并修正两处此前按通用假设写的口径：**早停监控集 = OOT（不是 test）；耐心 = 100 轮（不是 30）**。
> 

### 8.1 配置全景（逐项注释）

```python
NUM_BOOST_ROUND, EARLY_STOP = 2000, 100   # 树数硬上限 2000；早停耐心 100 轮

EXP_PARAMS = {...}    # 三家经验参数，逐项注释见 §3-§5

PARAMS_SEL = {        # 贝叶斯调参的搜索空间：selection_method 含 lgbbo/ctbbo/xgbbo 时才生效
    'xgboost': ['max_depth', 'gamma', 'min_child_weight', 'eta',   # exp 模式下传入但不使用
                'reg_lambda', 'subsample', 'colsample_bytree'],
    'catboost': ['learning_rate', 'max_depth', 'rsm', 'l2_leaf_reg',
                 'min_data_in_leaf', 'subsample'],
    'lightgbm': ['learning_rate', 'num_leaves', 'min_child_samples',
                 'reg_alpha', 'reg_lambda', 'colsample_bytree']}
```

`run_lgb` 的 params 三段：

```python
'base_conf': {
    'model_version': MODEL_VERSION,   # 模型版本名，拼进模型名与输出目录
    'result_path': RESULT_ROOT,       # 输出根目录
    'model_label': model_label,       # 标签版本标记，拼进模型名（区分 ever_15/ever_30 各自的产物）
},
'data_conf': {
    'data': data,                     # 建模宽表；sample_set 列标记 train/oot 归属
    'var_dict': var_dict,             # 特征字典（变量中文名/所属模块），重要性报告据此翻译
    'feat_sel': list(feat_sel),       # 入模特征列清单（上游筛选产出）
    'train_set': ['train'],           # sample_set=train 的行参与拟合
    'test_set': [],                   # ★ 本配置无 test 集 → 不存在「test 监控/复训」环节
    'oot_set': ['oot'],               # sample_set=oot 的行 = 跨期验证集（本配置兼任早停监控集）
    'time_col': 'month',              # 效果报告的时间维度（decile/PSI 按月分 bin）
    'sample_set_name': 'sample_set',  # 标记 train/oot 归属的列名
    'label': label,                   # 标签列名（三套标签各跑一版时逐个覆盖此值）
},
'train_conf': {
    'exp_params': EXP_PARAMS,             # 经验参数（§3-§5）
    'train_method': ['lightgbm'],         # 算法
    'selection_method': ['lgbexp'],       # lgbexp=经验参数档（lgbbo=贝叶斯档）
    'use_oot_for_earlystop': True,        # ★ True：早停监控集 = OOT（False：5 折 CV 定树数，见 §8.2）
    'addoot': False,                      # True 会额外产出「并入 OOT 重训」的补充模型（见 §8.3）
    'params_sel': PARAMS_SEL,             # 贝叶斯搜索空间（exp 模式不生效）
    'bo_params': {'niter': 4, 'init_points': 20, 'use_prams_num': 3},
                                          # 仅 lgbbo 生效：niter=BO 迭代数；init_points=随机初始点数；
                                          # use_prams_num=取 BO 试验榜前 3 组参数逐一训练、按 OOT AUC 择优
    'imp_zero_ratio_thre': 0.05,          # 零重要性特征占比阈值：>5% 则全部剔除并重训，递归至达标（见 §8.3）
    'njobs': 16,                          # 训练线程数（严格比特级复现需单线程，见 §6.3⑦）
    'early_stopping_rounds': 100,         # 早停耐心：监控指标连续 100 轮无提升则停
    'num_boost_round': 2000,              # 树数硬上限：早停不触发时训满 2000 棵为止
},
'verify_conf': {
    'group_list': [['sample_set']],       # 验证报告分组维度（可嵌套，如 ['sample_set','业务线']）
    'score_cut_num': 10,                  # 分数十分位（p_to_score 后按 10 组出坏账率表）
},
```

### 8.2 早停机制详解：监控集是谁（源码证据）

**调用链**（`use_oot_for_earlystop=True` 时）：

```
train_model_drop_imp_zero(x_train, y_train, x_oot, y_oot, params, ...)
    → train_model(xtrain, ytrain, x_val=OOT, y_val=OOT, ...)
        → watchlist = [(dtrain, 'train'), (dval_oot, 'val')]   ← OOT 就是早停监控集
        → lgb.train(..., callbacks=[lgb.early_stopping(stopping_rounds=100)])
```

三个源码事实（lightgbm_[train.py](http://train.py) + LightGBM 4.3.0 [callback.py](http://callback.py)，已核对）：

1. **早停只盯 OOT**：回调对每个 valid 逐项检查，训练集条目被显式跳过（`_is_train_set → continue`）；`metric='auc'` 只注册 AUC 一个指标 → 唯一被监控的就是 **OOT 的 AUC**；
2. **停止条件**：OOT AUC 连续 100 轮无提升 → 抛 EarlyStopException，`best_iteration` = OOT AUC 峰值轮，LightGBM 的 predict 默认按最优轮输出；若一直提升则训满 2000 棵上限；
3. **本配置无复训步骤**：早停返回的模型就是最优轮状态，`model_final` 直接保存——前文「合并 test 复训」是 test 非空时的通用写法，本配置不适用。

**use_oot_for_earlystop 两种模式对照**：

| 对比项 | True（本配置：早停监控 OOT） | False（5 折 CV 定树数） |
| --- | --- | --- |
| 树数怎么定 | OOT AUC 早停（耐心 100，上限 2000） | 先在 train 上做 5 折 CV 定最优轮数，再按固定轮数重训 |
| 早停是否生效 | 生效，唯一监控集 = OOT | 不生效（x_val 为空时框架不挂早停回调，watchlist 只剩 train） |
| 训练数据 | 仅 train | 仅 train |
| 适用场景 | OOT 是最近月份、最接近「未来」，直接按跨期最优停树 | 想让树数与 OOT 完全无关（严格隔离）时 |

**OOT 早停的收益与代价（诚实口径）**：

- 收益：test 留空 → 全部非 OOT 标签样本都进了训练；OOT（最近月份）是最接近「未来」的代理——直接按「跨期最优」选树数，正中月度迭代模型的目标；
- 代价：**OOT 参与了「树数」这一模型选择决策 → 不再是完全 untouched 的 holdout**，报告里的 OOT 指标带轻微选择乐观（patience=100 较长、选择压力温和，偏差通常很小，但口径上要心里有数）；
- 严格做法：需要完全无偏的跨期评估时，另留最后一个月做纯验证（不参与早停）；月度迭代场景下，上线后的真实监控本身就是持续纠偏。

### 8.3 训练配套机制

- **imp_zero_ratio_thre=0.05（零重要性变量递归剔除）**：训完先算 split 重要性；若重要性为 0 的特征占比 > 5%，把它们**全部剔除并整棵重训**，循环直到占比 ≤ 5%——保证最终模型里「充数」特征不超过 5%；
- **addoot（并入 OOT 的补充模型）**：True 时用调好的参数把 train+OOT 合并**再训一个模型**（无早停、固定轮数 = 早停得到的 best_iteration），与主模型并存输出（`*_addoot.pkl`）——框架 docstring 原话：「用于样本比较少，且 OOT 占比较大的情况」；主模型仍以不含 OOT 的版本为准，addoot 版本只作对比参考；本配置 False；
- **bo_params**：贝叶斯模式专用——`niter=4` 次 BO 迭代、`init_points=20` 个随机初始点、`use_prams_num=3` 取 BO 试验榜前 3 组参数**逐一完整训练**、按 OOT AUC 择优（lgbexp 模式下 `all_params` 为空，此分支自动跳过）；
- **njobs=16**：训练线程数。

### 8.4 数据与验证配置

- **train_set / test_set / oot_set**：`sample_set` 列的三个取值；本配置 test 为空，数据只有 train（拟合）与 oot（早停+验证）两块；
- **time_col='month'**：效果报告的时间维度（十分位表、PSI 按月分 bin）；
- **sample_set_name**：样本归属列名；
- **feat_sel**：入模特征列清单；
- **var_dict**：变量字典——重要性报告把 var_code 翻译成中文变量名与所属模块；
- **label**：标签列名（ever_15 / ever_30 / ever_15_6pd 三套标签逐个覆盖各跑一版）；
- **group_list=`[['sample_set']]`**：验证报告的分组维度（十分位表按 train/oot 分组；嵌套写法可再按业务线细分）；
- **score_cut_num=10**：分数十分位组数。

### 8.5 经验调参的确定性边界：什么定死了，什么交给数据

exp 模式的全部答案分四类：**写死的**（EXP_PARAMS 显式 + 上游固定）、**上限式半确定的**（写死了但实际值由数据裁剪）、**交给数据的**（训练中自动决定）、**库默认补齐的**（字典没写、用各家默认值）。

**① 写死的（训练开始前就确定，重跑不变）**

| 类别 | 内容 |
| --- | --- |
| 三家全部结构/正则/采样/步长参数 | §3-§5 逐项：容量、资格赛门槛、叶重正则、限位、采样率、学习率、seed=88 |
| 树数上限与耐心 | num_boost_round=2000、early_stopping_rounds=100（train_conf 层） |
| 早停监控集与指标 | use_oot_for_earlystop=True → OOT；eval_metric=AUC |
| 零重要性剔除阈值 | imp_zero_ratio_thre=0.05（剔除后递归重训的规则也是死的） |
| 上游固化的输入 | 特征清单 feat_sel、标签定义（三套标签各跑一版）、train/oot 样本划分 |
| 确定性环境 | seed=88（抽签序列）、单/多线程选择 |

**② 上限式半确定（写了值，实际值被数据/早停裁剪）**

| 参数 | 写死的值 | 实际值由谁定 |
| --- | --- | --- |
| num_boost_round | 2000 | 早停：OOT AUC 峰值轮 best_iteration（通常远小于 2000） |
| max_depth (3/5)、num_leaves (15) | 容量上限 | 资格赛（γ=5/H≥100/人头）可能提前封叶——实际深度/叶子数 ≤ 上限 |
| min_child_weight / min_data_in_leaf / min_child_samples | 门槛 | 哪些分裂过关由数据分布决定 |
| colsample_bytree=0.5 | 抽一半 | 具体抽到哪些特征由 seed 序列定 |
| feat_sel | 特征清单 | 其中零重要性特征会被 §8.3 递归剔除 |

**③ 交给数据的（训练中自动决定，重跑因 seed 而复现、换数据则变）**

| 量 | 由什么决定 |
| --- | --- |
| 树的棵数（最重要的留白） | OOT AUC 早停：best_iteration |
| 每棵树的结构（切哪个特征、切在哪） | 抽中样本的 (G,H) 贪心搜索 + 资格赛 |
| 每片叶子的 w* | −G/(H+λ)，叶内样本的梯度统计 |
| F₀ 的数值 | 规则固定 ln(坏/好)，数值随训练集标签分布变 |
| 被剔除的零重要性特征名单 | 数据决定哪些特征重要性为 0 |
| 预测时每个样本落哪个叶子 | 特征值 + 树结构 + 缺失默认方向 |

**④ 库默认补齐的（EXP_PARAMS 没写、按各家默认生效）**

| 未写参数 | XGBoost 2.0.3 | LightGBM 4.3.0 | CatBoost 1.2.2 |
| --- | --- | --- | --- |
| 先验/初始分 | base_score 自动估计（=logit(坏率)） | boost_from_average=True | auto_calc_bias 自动 |
| 分桶数 | max_bin=256 (hist) | max_bin=255 | border_count=254 |
| 生长策略 | grow_policy=depthwise | leaf-wise（gbdt 内建） | SymmetricTree |
| 不平衡重加权 | scale_pos_weight=1 | —（无 class weight） | auto_class_weights=None |
| 叶估计 | — | — | leaf_estimation_method=Newton（Logloss 默认） |
| 其他 | colsample_bylevel/bynode=1 | min_gain_to_split=0、zero_as_missing=False | one_hot_max_size=2（未传类别特征，不生效） |
| 迭代与选优 | early_stopping=100、监视最后一个 eval 集（=OOT） | early_stopping 回调 100、num_boost_round=2000 | early_stopping_rounds=100 + use_best_model=True |
| 排列（ctb 专属） | — | — | 每轮随机排列由 seed 定，数量由框架内部按样本量决定 |

**两条共同留白值得记住**：① 三家都没设不平衡重加权（scale_pos_weight/auto_class_weights）——不平衡靠 F₀ 先验 + 采样 + 正则兜底，概率校准依赖训练集坏率；② CatBoost 的排列顺序由 seed 定但属于内部行为，换版本/换样本量排列会变，跨版本复现需同库版本。

> exp 与 bayesian 的边界就在这里：exp 模式把「不确定」压缩到只剩树数与数据驱动量；bayesian 档（selection_method 加 bo）才把 PARAMS_SEL 列出的超参重新变回「不确定」——搜索空间即不确定性清单。
> 

### 8.6 贝叶斯调参详解（bo 档全流程与三个坑）

**原理直觉**：调参是黑盒优化——目标函数「一组超参 → 训一个模型 → 验证集 AUC」不可导、单次评估极贵。贝叶斯优化（本框架用 bayes_opt 库，GP+UCB）的循环：

1. 用已观测的 (参数→得分) 点拟合**高斯过程代理面**（预测均值 + 不确定度带）；
2. **采集函数**挑下一个试点：优先「预测得分高」（利用）或「不确定度大」（探索）的区域；
3. 评估 → 新点加入观测 → 代理面更准 → 重复。

比网格省在：不把试验浪费在明显差的区域（7 维连续空间网格 5^7=7.8 万次不可行）；比随机省在：学到响应面形状后向有希望的区域集中。

#### 原理详解：GP 代理面与采集函数（本库实现已核对）

**形式化**：找 `x* = argmax f(x), x∈D⊆R^d`——f 就是「一组超参 → 完整训练 → 验证集 AUC」，不可导、有噪声、单次评估 = 一次完整训练。贝叶斯优化 = **代理面 + 采集函数**两个循环嵌套：外层真训练（贵、每次一个点），内层代理面拟合与采集函数寻优（便宜、可无限次）。

**① GP 代理面（本库实测：sklearn GPRegressor + Matérn(nu=2.5) 核）**

- 把已观测的 (参数→得分) 点视为一个多元高斯分布的实现，**核函数编码平滑假设**：「参数相近的点，得分相关」——Matérn(2.5) 是比 RBF 更宽松的平滑假设（允许轻度非平滑，适合调参目标）；
- 对任意新点 x*，GP 给出两个量：μ(x*)**（响应面的预测得分）与** σ(x*)**（预测不确定度）；
- σ 就是「探索」的来源：观测点稀疏的区域 σ 大——代理面自己知道「这里我不确定」；
- 每次真训练后代理面重新拟合 → 不确定度带收窄 → 下一轮建议更准。

**② 采集函数：把「下一个试点在哪」变成单目标决策**

| 采集函数 | 公式 | 探索/利用倾向 | 本库状态 |
| --- | --- | --- | --- |
| UCB（上置信界） | μ + κ·σ | κ 大偏探索、κ 小偏利用 | **默认**：κ=2.576（≈正态 95% 分位）；支持 kappa_decay（κ 随迭代衰减：先探索后利用） |
| EI（期望改进） | E[max(0, f(x) − f_best − ξ)] | 直接算「平均能改进多少」，对目标噪声更稳 | 可通过 acq 参数切换 |
| PI（改进概率） | P(f(x) > f_best) | 最激进利用，最易陷局部 | 可切换，不推荐 |

本框架 `maximize(init_points=20, n_iter=4)` **未传 acq/kappa → 走默认 UCB(kappa=2.576, xi=0, 无 decay)**，全程探索/利用比例固定。

**③ 为什么样本效率高**：核平滑假设下，每个新观测同时约束「自己 + 参数空间里相邻的一片区域」——n 次评估后响应面整体被认识 n 次；网格/随机不学习响应面，评估之间零信息传递。这就是「24 次试验敢搜 7 维空间」的底气（虽然仍偏稀，见 §8.6 贝叶斯浓度）。

**④ BO 的失效边界（什么时候别用）**

- **维度高（>15-20 维）**：GP 拟合与采集函数寻优都退化，样本需求指数上升——所以 PARAMS_SEL 要克制（只选最重要的 5-8 维）；
- **目标噪声大**：风控 AUC 本身带早停随机性（同参数两次训练 AUC 可能差 ±0.002），核平滑假设被噪声污染——早停 patience 放长、固定 seed 都是降噪手段；
- **条件空间**：参数互相依赖（如「选了 dart 就没有早停」）时，GP 的独立平滑假设不适用——TPE 类（Hyperopt/Optuna）更合适；
- **单次评估便宜**（秒级）：直接网格/随机更简单，不值得上 BO。

**⑤ 替代实现对照（为什么本框架选 GP 版）**

| 实现 | 代理面 | 适合 | 不适合 |
| --- | --- | --- | --- |
| bayes_opt（本框架） | GP + Matérn | 低维（≤10）连续空间、目标平滑 | 高维、条件空间 |
| Hyperopt | TPE（分层树） | 高维、条件空间 | 连续强平滑目标上效率略低 |
| Optuna | TPE/CMA-ES + 剪枝 | 深度学习大训练（中间剪枝） | 需要引入 SDK 改造 |
| SMAC | 随机森林 | 混合空间 | 生态偏学术 |

**⑥ 调「调参器本身」的旋钮**：`maximize(...)` 透传 kappa/xi/kappa_decay 与 gp_params（GP 噪声项 alpha、n_restarts_optimizer 重启数）——本框架全走默认；判断 BO 是否收敛看 trials 的 target 曲线是否进入平台（bys_params_all.xlsx 直接画）。

**框架全流程**（三家 bo 函数同构）：

```
搜索空间 params_space（按 PARAMS_SEL 过滤维度）
    → maximize(init_points=20, n_iter=4)
        前 20 次：空间内均匀随机（探索基线）
        后 4 次：GP 代理面 + 采集函数引导
    → 每次试验 = 完整训练（早停）→ 返回目标 AUC
    → 24 组按目标排序（存 bys_params_all.xlsx）
    → use_prams_num=3：前 3 组逐一重训（含零重要性递归剔除）
    → 按 OOT AUC 择优出 model_final
```

目标函数两种模式（与早停口径联动）：**有 test**（x_val 非空）走 no_cv 模式——每次试验 train 拟合、test 早停，目标 = test AUC；**无 test**（本配置 test_set=[]，若跑 bo）走 cv 模式——每次试验跑 5 折分层 CV（seed=88），目标 = CV AUC 均值（无偏但每次试验成本 ×5）。

**三家搜索空间与 PARAMS_SEL 的对齐情况（源码核对）**：

| 库 | 框架搜索空间（区间） | 本配置 PARAMS_SEL | 对齐情况 |
| --- | --- | --- | --- |
| xgboost | eta(0.01-0.5)、gamma(0.001-10)、max_depth(2-10)、min_child_weight(0-20)、max_delta_step(0-10)、subsample(0.4-1)、colsample_bytree(0.4-1)、lambda(0-3)、alpha(0-3)、scale_pos_weight(1-5) | 7 维 | ✗ 'reg_lambda' 在空间里叫 'lambda' → KeyError |
| catboost | learning_rate(0.01-0.5)、max_depth(2-6)、subsample(0.4-1)、rsm(0.4-1)、l2_leaf_reg(1-10)、scale_pos_weight(0.5-5) | 6 维 | ✗ 'min_data_in_leaf' 不在空间 → KeyError |
| lightgbm | learning_rate(0.01-0.5)、max_depth(2-10)、num_leaves(5-90)、subsample(0.4-1)、colsample_bytree(0.4-1)、reg_alpha(0.01-3)、reg_lambda(0.01-3) | 6 维 | ✗ 'min_child_samples' 不在空间 → KeyError |

→ 三个 PARAMS_SEL 都存在与框架空间的键名/维度不一致，**直接切 bo 档会 KeyError**——启用 bo 前需先对齐（改 PARAMS_SEL 键名或补空间维度）。

#### 搜索空间逐维度解读（区间含义 + 经验值落点）

视角：把 exp 经验值放到 bo 搜索区间里对照——能直接看出两档的口径差异（**部分 exp 值在空间之外**）。

**XGBoost 空间（10 维，PARAMS_SEL 选 7 维）**：

| 维度 | 搜索区间 | 端点含义 | 经验值落点 |
| --- | --- | --- | --- |
| eta（学习率） | (0.01, 0.5) | 下限≈极慢极稳；上限≈快速收敛的常见上限 | exp 0.03，区间内偏下（保守侧） |
| gamma（分裂税） | (0.001, 10) | 下限≈不剪枝；上限≈极强剪枝 | exp 5，区间上半段（强剪枝侧） |
| max_depth（深度） | (2, 10) | 下限=轻交互；上限=10 阶交互的实用顶 | exp 3，区间下段 |
| min_child_weight | (0, 20) | 下限=不限叶子证据量 | ⚠️ exp 100 在空间外 → bo 搜不到 exp 的强度 |
| max_delta_step（限位） | (0, 10) | 下限=不限位；上限=10 | exp 5，区间中点 |
| subsample（行采样） | (0.4, 1.0) | 下限=激进采样；上限=不采样 | exp 0.7，区间中位 |
| colsample_bytree（列采样） | (0.4, 1.0) | 同上（列方向） | exp 0.5，中位偏下 |
| lambda（L2） | (0, 3) | 下限=无 L2 | ⚠️ exp 20 在空间外 → bo 档正则强度封顶远低于 exp |
| alpha（L1） | (0, 3) | 下限=无 L1 | exp 1，区间下段 |
| scale_pos_weight | (1, 5) | 1=不加权；5=按不平衡比放大正类权重 | exp 未设（库默认 1=下端点）——不平衡重加权也在搜索之列 |

**LightGBM 空间（7 维）**：

| 维度 | 搜索区间 | 端点含义 | 经验值落点 |
| --- | --- | --- | --- |
| learning_rate | (0.01, 0.5) | 同 eta 逻辑 | exp 0.02，贴近下限（最保守侧） |
| max_depth | (2, 10) | leaf-wise 下 depth 只是保险闸 | exp 4，区间下段 |
| num_leaves | (5, 90) | leaf-wise 主控容量；代码强制 num_leaves ≤ 2^depth−1 | exp 15，区间下段 |
| subsample | (0.4, 1.0) | ⚠️ 需 bagging_freq>0 才生效——bo 档 base_params 没设 bagging_freq → 该维度实际无效，白占试验预算 | exp 0.7（exp 档有 bagging_freq=1，生效） |
| colsample_bytree | (0.4, 1.0) | 列采样（无需 freq，独立生效） | exp 0.5，中位偏下 |
| reg_alpha | (0.01, 3) | L1 | ⚠️ exp 5 在空间外 |
| reg_lambda | (0.01, 3) | L2 | ⚠️ exp 20 在空间外 |

⚠️ LGB 特有坑：`subsample` 需要 `bagging_freq>0` 才生效，而 bo 档 `base_params` 里**没有 bagging_freq**（LightGBM 默认 0=禁用 bagging）→ bo 试验里该维度**实际无效**，白白占用试验预算；exp 档有 `bagging_freq=1` 所以生效。

**CatBoost 空间（6 维）**：

| 维度 | 搜索区间 | 端点含义 | 经验值落点 |
| --- | --- | --- | --- |
| learning_rate | (0.01, 0.5) | 同上 | exp 0.03，区间下段 |
| max_depth | (2, 6) | 对称树每 +1 叶子翻倍，2-6 为实用段 | exp 5，区间上段 |
| subsample | (0.4, 1.0) | Bernoulli 行采样（bo 档 base_params 已设 Bernoulli ✓） | exp 0.7，中位 |
| rsm | (0.4, 1.0) | 列采样（每层重抽） | exp 0.5，中下 |
| l2_leaf_reg | (1, 10) | L2 | ⚠️ exp 20 在空间外 |
| scale_pos_weight | (0.5, 5) | 不平衡重加权（0.5-5 倍正类权重） | exp 未设（默认 None→1） |

（bo 档 base_params 已设 `bootstrap_type='Bernoulli'` ✓ subsample 生效；`boosting_type` 被注释 → 走库默认 Ordered ✓）

**空间与经验值的三个错位（重要结论）**：

1. **正则强度错位**：三家 L1/L2 空间上限（xgb λ/α≤3、lgb α/λ≤3、ctb l2≤10）全部低于 exp 值（xgb λ=20、lgb α=5/λ=20、ctb l2=20）→ bo 搜出的正则强度**系统性弱于 exp 档**；
2. **叶子证据量错位**：xgb min_child_weight 空间上限 20 vs exp 100 → bo 档的叶子证据门槛远低于 exp；
3. **结论**：exp→bo 不是「从经验值出发精修」，而是「在另一套更松的空间里重新搜」——口径差异要心里有数；想让 bo 档达到 exp 的正则强度，必须先扩空间上限。

#### bo_params 三键与 bayes_opt 库机制

| 键 | 本配置值 | 机制与语义 |
| --- | --- | --- |
| init_points | 20 | **随机探索阶段**：在搜索空间内均匀采样 20 组做真训练，为 GP 代理面提供初始观测；7 维空间 20 个点偏稀，只够画出粗略响应面 |
| niter | 4 | **GP 引导阶段**：每步用全部观测拟合 GP（Matérn 核）→ 采集函数 UCB = μ + κ·σ（κ=2.576，≈正态 95% 分位；κ 越大越偏探索）→ 取采集函数最大值的点做下一次真训练 |
| use_prams_num | 3 | BO 结束后取排行榜**前 3 组**，各自「完整重训」（含零重要性递归剔除 + OOT 早停），按 **OOT AUC** 择优出 model_final——BO 目标（test/CV AUC）与最终选择（OOT AUC）分离 |

配套机制：`random_state=88` → GP 初始采样与代理面可复现；每次试验 = 完整训练（早停）+ AUC 计算，目标返回值就是该试验的适配度得分。

**组合语义**：init_points=20 ≫ niter=4 → 本配置的「贝叶斯浓度」= 4/24——**主体是随机探索 + 少量 GP 精修**；要发挥 BO 的真正优势（响应面学习），引导步数通常需要 50+。

#### PARAMS_SEL 的双重过滤机制

PARAMS_SEL 在 bo 函数里做了**两次过滤**，键必须同时存在于两个上游字典，缺一即 KeyError（§8.6 对齐表格里列的三处不一致就发生在这里）：

1. **维度开关**：`params_space = {k: space[k] for k in params_sel}` → 决定 BO 搜哪些维度（没列出的维度不进搜索）；
2. **参数开关**：`paramt = {k: paramt[k] for k in params_sel}` → 决定哪些参数进训练字典（没列出的参数回 base_params 最小集 + 库默认，**不是 exp_params**）。

未被选中参数的去向示例（lgb）：`bagging_freq` 不在 PARAMS_SEL → 回库默认 0（bagging 关闭）；`min_child_samples` 列入了 PARAMS_SEL 但 space 里没有 → KeyError。**exp_params 在 bo 函数里完全不出现**——两档的参数体系是断开的。

**三个容易踩的坑**：

1. **bo 档不吃 EXP_PARAMS**：试验基准是 base_params 最小集（objective/seed/eval_metric…），未列入 PARAMS_SEL 的参数回**库默认**而不是经验值（如 xgb 的 reg_lambda 不选 → 默认 1，不是 exp 的 20；min_child_weight 不选 → 默认 1，不是 100）——「经验参数 + 贝叶斯精修」并不是自动组合；
2. **试验目标 ≠ 最终择优**：BO 目标是 test AUC（或 CV AUC），前 3 组的最终胜者按 OOT AUC 产生——且 use_oot_for_earlystop=True 时 OOT 还兼任每组试验的早停集；
3. **「贝叶斯浓度」低**：init_points=20 随机 + n_iter=4 引导 → 7 维空间 24 个点很稀，GP 引导只占 1/6——更接近「随机搜索 + 少量精修」；要真正的 BO 效果通常需 50+ 引导步。

**成本核算**：每次试验 = 完整训练（最多 2000 棵）→ bo 档一轮 ≈ 24× exp 时长；无 test 时 CV 目标再 ×5（24×5=120 次训练）+ 前 3 组重训 ≈ 27×。

**exp 与 bo 对照（收束）**：

|  | exp | bo |
| --- | --- | --- |
| 确定的 | 全部 EXP_PARAMS + 机制参数 | 仅 base_params + 未选维度 |
| 不确定的 | 树数（早停定） | PARAMS_SEL 各维度 + 树数 |
| 成本 | 1× | ≈24×（无 test 时更高） |
| 可复现 | seed 定 | seed 定（GP 内部随机性同 seed 可复现） |
| 适用 | 月度基线迭代 | 季度大版本精修 / 新客群冷启动 |

## 9. 数值演示

### 9.1 第一轮的梯度（F₀ 的直接作用）

坏率 2% → F₀=−3.89 → p₀=0.02，第一棵树面对的账本：

| 客户 | y | g = p₀−y | h = p₀(1−p₀) | 解读 |
| --- | --- | --- | --- | --- |
| 坏客户 | 1 | −0.98 | 0.0196 | 严重低估，欠 0.98 |
| 好客户 | 0 | +0.02 | 0.0196 | 只比平均好一点 |

关键性质：所有样本 p 都等于先验时，全体梯度之和恰好为 0（`Σg = n·p₀ − Σy = 0`）——**F₀ 定在总账平衡的位置，树只学局部结构性偏离，不从 50% 的荒谬起点浪费轮次**。

### 9.2 叶子值计算（从 0.3 走向 0.8）

某叶子 200 人（160 坏 / 40 好，真实坏率 80%），当前模型预测 p≈0.3（起点）：

```
G = 160×(0.3−1) + 40×(0.3−0) = −112 + 12 = −100     （欠账：风险被低估）
H = 200×0.3×0.7 = 42                                 （证据充足）

λ=20（本配置）：w* = 100/(42+20) ≈ +1.61             （不触发 ±5 截断）
λ=1 （通用默认）：w* = 100/43 ≈ +2.33
实际记账（η=0.03）：1.61 × 0.03 = +0.048 log-odds/棵
→ logit(0.3)=−0.847，−0.847+0.048=−0.799 → p ≈ 0.310
```

**终点校验**：这个叶子的理想预测是真实坏率 0.8，从 0.3 到 0.8 的精确 log-odds 差距：

```
Δw = logit(0.8) − logit(0.3) = 1.386 − (−0.847) ≈ 2.23
```

- λ=1 的牛顿步 2.33 ≈ 精确差距（微小过冲来自 H 在 p=0.3 处取值）；
- λ=20 压到 1.61（只走完差距的 ~72%，留给正则与后续树）；
- η=0.03 后每棵树只走 0.048 → **约 46 棵树走完这段路**；
- 越接近 0.8，G 越接近 0、叶子值自动变小——**自动减速、不过冲**。若 p 已是 0.8：G=0、w*=0，叶子无话可说（0.8 是均衡点，0.3 是起点）。

## 10. 参数 → 流程位置对照总表

| 参数（值） | 生效环节 | 一句话作用 |
| --- | --- | --- |
| objective / loss_function | ② | 决定梯度的数学形式（logloss → g=p−y） |
| eval_metric / metric (auc) | ⑥ | 早停与选优的裁判，不参与训练梯度 |
| subsample (0.7) | ③ | 每棵树只看 70% 样本，树间去相关 |
| colsample_bytree / rsm (0.5) | ③ | 每棵树（ctb 每层）只看 50% 特征，抗共线 |
| bagging_freq (1) | ③ | lgb 行采样的开关与频率（每轮重抽） |
| bootstrap_type (Bernoulli) | ③ | ctb 采样方式，使 subsample 生效 |
| **min_child_weight (100)** | ④c | 资格赛：孩子 Hessian ≥100（≈400 等效样本） |
| min_data_in_leaf (100) / min_child_samples (200) | ④c | 资格赛：叶子人头下限 |
| max_depth (3/5/4)、num_leaves (15) | ④c | 容量上限（深度 / leaf-wise 叶子数） |
| **gamma (5)** | ④d | 分裂税：Gain ≤5 的分裂不发生 |
| **reg_lambda (20) / l2_leaf_reg (20)** | ④d、④f | 分母垫底：同时压分裂增益和叶子值 |
| reg_alpha (1/5) | ④f | L1：弱叶子输出归零 |
| **max_delta_step (5)** | ④f | 叶子输出硬限位 ±5（不平衡保险丝） |
| **eta / learning_rate (0.03/0.03/0.02)** | ⑤ | 每棵树整体步长 |
| early_stopping_rounds (100) | ⑥ | 早停耐心：OOT AUC 连续 100 轮不提升则停（§8.2） |
| use_oot_for_earlystop (True) | ⑥ | 早停监控集开关：True=OOT 直停 / False=5 折 CV 定树数 |
| seed (88) / nthread (16) | 全程 | 可复现（前者定抽签序列；后者注意浮点非确定性） |
| booster / boosting_type | ④ | 基学习器与生长方式（gbtree / Ordered / gbdt） |

## 11. 常见问题 FAQ

**Q1：xgbexp / ctbexp / lgbexp 有什么区别？**

不是三种调参算法，是同一个「经验参数」方式作用在三个算法上——前缀=算法，后缀=调参方式。`train_xgboost()` 只认 `['xgbexp', 'xgbbo']`，交叉使用会被直接跳过。每个合法标签产出独立模型（如 `t1_xgbexp`）。新版流水线把两个维度拆开做笛卡尔积：`model_type_list × params_adjust`。

**Q2：同一叶子内每个样本的叶子值一样吗？**

完全一样——树是分段常数函数，叶子内部不再区分。同叶子的好坏样本被同样对待，更细的区分靠下一棵树在新梯度上完成——这正是串行 boosting 存在的意义。

**Q3：第一棵树和第二棵树的样本/特征集一样吗？**

不一样——行和列都是每棵树独立重抽的（lgb 由 bagging_freq 控制；ctb 的 rsm 每层重抽）。两次 70% 行抽样期望重叠 49%，两次 50% 列抽样期望重叠 25%——大部分重叠、小部分互补。seed 固定的是抽签序列而非抽样结果。

**Q4：最佳增益切点的孩子 H < min_child_weight 时还会分裂吗？**

不会——而且这种切点根本不会被选出来：资格检查发生在扫描候选的同时（不合格直接淘汰），「最佳」是合格者中的最佳。H 的单调性保证提前过滤安全：孩子的 H 只会比父亲小，出局即永久出局。若所有候选都不合格 → 节点封叶；极端情况下整棵树只有一片叶子。

**Q5：max_delta_step 到底防什么？**

防极端不平衡下 Hessian 趋零导致的牛顿步爆炸（w*=−G/(H+λ) 分母趋零）。它是三层步长控制里的「硬限位」：λ 软阻尼（按比例缩）、max_delta_step 硬封顶（绝对上限）、η 全局调速。实际生效步长 ≤ η×5=0.15 log-odds/树。本配置 λ=20 + H≥100 下它几乎不会触发，属免费保险。

**Q6：一个样本「没出现在某棵树里」会怎样？**

预测时不存在这个概念——每个样本必穿全部 M 棵树、每棵树必落唯一叶子。「出现」只对训练有意义：参与训练的树，你的梯度参与了叶子值聚合（账被部分还掉）；没参与的树按别人学的规律给你打分——这正是泛化（OOT/线上打分全员都是「没参与」）。

**Q7：F₀ 是什么、怎么算？**

账本起点 = 零知识最优常数预测的解析解：`F₀ = ln(坏样本数/好样本数)`。三家库默认自动从训练标签计算（xgb 2.0+ base_score 自动估计 / lgb boost_from_average / ctb auto_calc_bias）。作用：让每棵树只学「相对平均的偏离」、总账开局平衡、概率锚定真实坏率。**过采样会把 F₀ 抬高 → 概率系统性偏高（排序不变、校准漂移）→ 转分数/定阈值前需校准。**

**Q8：树为什么长不满 max_depth？**

资格赛太严：γ=5（收益关）+ H≥100（重量关）+ 人头关层层过滤，深层节点样本越切越少，很快全军覆没——大量节点是「被封叶」而非「到顶封叶」。这是预剪枝（事前准入）而非事后修剪。

**Q9：早停监控哪个样本集？直接盯 OOT 有没有问题？**

本配置 `test_set=[]` 且 `use_oot_for_earlystop=True` → 早停直接监控 **OOT 的 AUC**（回调显式排除训练集，详见 §8.2）。收益：全部非 OOT 样本进训练、直接按跨期最优选树数；代价：OOT 参与了树数选择，指标带轻微选择乐观（patience=100 压力温和，偏差通常很小）。需要完全无偏时，另留最后一个月做纯验证。

---

## 12. 设计哲学与使用注意

**四条设计哲学：**

1. **容量放开 + 三道墙压住**——给树一点表达力（xgb depth 3 / ctb depth 5 / lgb 15 叶），用叶子容量下限（H≥100、人头 ≥100/200）+ 叶重收缩（λ=20、α）+ 半数采样（0.7×0.5）把模型压在泛化一侧——适合样本量不大、噪声偏高、追求跨期稳定的场景；
2. **行/列双采样标配**——降方差、抗共线，让每棵树只看一部分数据与特征；
3. **确定性优先**——固定 seed + 早停；nthread=16 换速度，接受浮点非确定性（要比特级复现时改单线程）；
4. **树数不写死**——由早停产出，树多但每棵贡献小，总效果由 AUC 自动封顶。

**使用注意：**

- 训练时间会比旧版经验参数明显变长（学习率小、树数多），效果由早停兜底；
- min_child_weight=100 对小样本数据过严时，可能出现树长不起来（整棵树只剩一个叶子）——评审关卡的 KS/AUC 会立刻暴露；
- 过采样场景记得做概率校准再转分数；
- 这组参数是基线：评审发现过拟合/欠拟合时，再上 `bayesian`/`ada` 去精修。

---

*附：本文档与《建模框架搭建指南》互为配套——那边讲「框架怎么组织与扩展」，这边讲「参数与流程的原理」。*