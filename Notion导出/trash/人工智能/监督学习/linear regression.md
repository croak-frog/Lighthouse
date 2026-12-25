# linear regression

由误差项的正态分布出发，通过MLE推导出损失函数机器导数。

# 中心极限定理

中心极限定理（Central Limit Theorem, CLT）是概率论和统计学中的一个重要定理。它描述了在一定条件下，大量独立同分布的随机变量之和趋向于正态分布的特性。中心极限定理为许多统计方法和理论提供了基础。

中心极限定理可以表述为：

设 $X_1, X_2, \ldots, X_n$ 是 n 个独立同分布的随机变量，每个随机变量的数学期望为 $\mu$，方差为 $\sigma^2$。则当 n 趋向于无穷大时，这些随机变量的标准化和：

$Z_n = \frac{ \sum_{i=1}^{n} X_i - n\mu }{ \sigma \sqrt{n} }$

将趋于标准正态分布，即 $Z_n \xrightarrow{d} N(0,1)$。

直观上，这意味着无论原始变量 $X_i$ 的分布是什么，只要这些变量的数量足够多，它们的和（经过适当标准化后）就会近似服从正态分布。

中心极限定理有以下几个重要应用：

1. **抽样分布**：中心极限定理解释了为什么许多统计量的抽样分布可以用正态分布来近似。
2. **假设检验和置信区间**：在许多统计检验和置信区间估计中，假设数据服从正态分布是很常见的做法，这个假设部分基于中心极限定理。
3. **随机过程**：在随机过程和时间序列分析中，中心极限定理提供了理论基础。

中心极限定理在实际应用中极其重要，因为它允许我们在处理非正态分布数据时使用正态分布的理论和工具。

# linear regression 推导

这个公式是 **线性回归** 中最小二乘法求解模型参数 $\theta$ 的标准闭式解。推导过程如下：

### 1. 线性回归模型

假设我们有一个线性模型：

$y = X \theta + \epsilon$

其中：

- y  是 $n \times 1$ 的观测值向量；
- X  是 $n \times p$ 的特征矩阵，包含 n 个样本和 p 个特征；
- $\theta$  是 $p \times 1$ 的回归系数向量；
- $\epsilon$  是 $n \times 1$ 的误差项向量。

我们要通过最小化误差来估计参数 $\theta$。

### 2. 目标：最小化残差平方和（RSS）

最小二乘法的目标是找到一个参数 $\theta$，使得预测值 $X\theta$ 与观测值 $y$ 之间的误差平方和最小。目标函数可以表示为：

$\text{RSS}(\theta) = \sum_{i=1}^n (y_i - X_i \theta)^2$

这个可以用矩阵形式表示为：

$\text{RSS}(\theta) = (y - X\theta)^T (y - X\theta)$

### 3. 展开目标函数

展开上面的目标函数：

$\text{RSS}(\theta) = (y^T - \theta^T X^T)(y - X\theta)$

展开后得到：

$\text{RSS}(\theta) = y^T y - y^T X \theta - \theta^T X^T y + \theta^T X^T X \theta$

由于 $y^T X \theta$ 和 $\theta^T X^T y$ 是标量（它们是相同的值），可以合并为 $2y^T X \theta$：

$\text{RSS}(\theta) = y^T y - 2y^T X \theta + \theta^T X^T X \theta$

### 4. 对 $\theta$ 求导

为了最小化残差平方和 $\text{RSS}(\theta$)，我们需要对 $\theta$ 求导，并令其等于 0。对 $\theta$ 求导得到：

$\frac{\partial \text{RSS}(\theta)}{\partial \theta} = -2X^T y + 2X^T X \theta$

令导数等于 0：

$-2X^T y + 2X^T X \theta = 0$

### 5. 解出 $\theta$

移项并简化得到：

$X^T X \theta = X^T y$

两边同时乘以 $(X^T X)^{-1}$（假设 $X^T X$ 是可逆的），得到：

$\theta = (X^T X)^{-1} X^T y$

这就是线性回归的参数估计的闭式解公式。

### 公式总结

推导得出的公式为：

$\theta = (X^T X)^{-1} X^T y$

这个公式是最小二乘法在多变量线性回归中的标准解，用于求解回归系数 $\theta$。

[[Notion导出/trash/人工智能/监督学习/linear regression/梯度下降|梯度下降]]

[[Notion导出/trash/人工智能/监督学习/linear regression/归一化|归一化]]

[[Notion导出/trash/人工智能/监督学习/linear regression/正则化|正则化]]

[[Notion导出/trash/人工智能/监督学习/linear regression/面试题|面试题]]