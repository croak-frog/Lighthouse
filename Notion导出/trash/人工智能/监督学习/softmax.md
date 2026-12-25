# softmax

多项式分布（Multinomial Distribution）是概率论中的一种离散概率分布，它是二项分布的扩展，适用于多类（多项）实验。多项式分布描述的是在进行 n 次独立试验时，每次试验有 k 个可能的结果，并且每种结果的概率是已知的。

### 定义

假设每次试验有 $k$ 个可能的结果，结果 $i$ 出现的概率为 $p_i$，其中 $i = 1, 2, \ldots, k$ 且 $\sum_{i=1}^{k} p_i = 1$。进行 $n$ 次独立试验，定义随机变量 $X_i$ 表示第 $i$ 种结果出现的次数，则随机向量 $(X_1, X_2, \ldots, X_k)$ 服从参数为 $n$ 和 $(p_1, p_2, \ldots, p_k)$ 的多项式分布，记作：

$(X_1, X_2, \ldots, X_k) \sim \text{Multinomial}(n, p_1, p_2, \ldots, p_k)$

### 概率质量函数 (PMF)

多项式分布的概率质量函数表示为：

$P(X_1 = x_1, X_2 = x_2, \ldots, X_k = x_k) = \frac{n!}{x_1! x_2! \cdots x_k!} p_1^{x_1} p_2^{x_2} \cdots p_k^{x_k}$

其中，$x_i$ 是第 i 种结果出现的次数，且满足 $x_1 + x_2 + \cdots + x_k = n$。

### 特性

1. **期望**：每个随机变量 $X_i$ 的期望为：
    
    $E[X_i] = np_i$
    
2. **方差**：每个随机变量 $X_i$ 的方差为：
    
    $\text{Var}(X_i) = np_i(1 - p_i)$
    
3. **协方差**：不同随机变量 $X_i$ 和 $X_j$ 的协方差为：
    
    $\text{Cov}(X_i, X_j) = -np_i p_j \quad (i \neq j)$
    

### 示例

假设有一个袋子中有三种颜色的球：红色、蓝色和绿色，三种颜色的球出现的概率分别为 $p_1 = 0.2，p_2 = 0.5，p_3 = 0.3$。我们从袋子中随机抽取10个球，记红色球的个数为 $X_1$，蓝色球的个数为 $X_2$，绿色球的个数为 $X_3$，则 $(X_1, X_2, X_3)$ 服从参数为 $n = 10$ 和 $(p_1, p_2, p_3) = (0.2, 0.5, 0.3)$ 的多项式分布。

如果我们想知道抽取结果为4个红色球、3个蓝色球和3个绿色球的概率，可以计算：

$P(X_1 = 4, X_2 = 3, X_3 = 3) = \frac{10!}{4! 3! 3!} (0.2)^4 (0.5)^3 (0.3)^3$

通过以上公式和特性，多项式分布可以用来解决各种多类分类问题和实验。

$softmax回归公式是由多项式分类推导而得，注意i为样本，j为特征数量$

Softmax回归（也称为多项逻辑回归）是用于多分类任务的广义线性模型。它通过Softmax函数将线性模型的输出转换为概率分布。推导Softmax回归的公式涉及多项式分布和最大似然估计。

### 1. 多项式分布

假设我们有一个包含  K  类的多分类问题，对于每个样本  $\mathbf{x}^{(i)}$ ，其标签  $y^{(i)}$  是从  $K$  个类别中选出一个，因此  $y^{(i)}$  是一个从  $\{1, 2, \ldots, K\}$  中选出的离散值。多项式分布的概率质量函数为：

$P(y^{(i)} = k) = \pi_k$

其中  $\pi_k$  是类别  $k$  的概率，满足：

$\sum_{k=1}^K \pi_k = 1$

### 2. $Softmax$函数

$Softmax$函数将线性模型的输出转换为概率分布。给定特征向量  $\mathbf{x}$  和参数  $\mathbf{W}$  和  $\mathbf{b}$ ，模型的线性输出为：

$\mathbf{z} = \mathbf{W}^T \mathbf{x} + \mathbf{b}$

其中  $\mathbf{W}$  是一个  $d \times K$  的矩阵（ $d$  是特征的数量， $K$  是类别的数量）， $\mathbf{b}$  是一个  $K$  维向量。

$Softmax$函数将  $\mathbf{z}$  转换为概率分布：

$\pi_k = P(y = k | \mathbf{x}) = \frac{\exp(z_k)}{\sum_{j=1}^K \exp(z_j)}$

即：

$\pi_k = \frac{\exp(\mathbf{w}k^T \mathbf{x} + b_k)}{\sum{j=1}^K \exp(\mathbf{w}_j^T \mathbf{x} + b_j)}$

### 3. 最大似然估计

为了推导$Softmax$回归的参数，我们使用最大似然估计。给定训练数据集  $\{(\mathbf{x}^{(i)}, y^{(i)})\}_{i=1}^m$ ，其中  $m$  是样本数量，似然函数为：

$L(\mathbf{W}, \mathbf{b}) = \prod_{i=1}^m P(y^{(i)} | \mathbf{x}^{(i)}; \mathbf{W}, \mathbf{b})$

由于类别  $y^{(i)}$  是从多项式分布中选出的，我们可以写成：

$L(\mathbf{W}, \mathbf{b}) = \prod_{i=1}^m \prod_{k=1}^K \pi_k^{\mathbb{I}(y^{(i)} = k)}$

其中  $\mathbb{I}(\cdot)$  是指示函数，当  $y^{(i)} = k$  时为$1$，否则为$0$。

对数似然函数为：

$\ell(\mathbf{W}, \mathbf{b}) = \log L(\mathbf{W}, \mathbf{b}) = \sum_{i=1}^m \sum_{k=1}^K \mathbb{I}(y^{(i)} = k) \log \pi_k$

代入  $\pi_k$  的表达式：

$\ell(\mathbf{W}, \mathbf{b}) = \sum_{i=1}^m \sum_{k=1}^K \mathbb{I}(y^{(i)} = k) \log \left( \frac{\exp(\mathbf{w}k^T \mathbf{x}^{(i)} + b_k)}{\sum{j=1}^K \exp(\mathbf{w}_j^T \mathbf{x}^{(i)} + b_j)} \right)$

### 4. 求解参数

为了最大化对数似然函数，通常使用梯度下降法或其他优化算法。首先我们需要计算对数似然函数关于参数  $\mathbf{W}$  和  $\mathbf{b}$  的梯度。

对 $\mathbf{w}_k$ 的梯度：

$\frac{\partial \ell}{\partial \mathbf{w}k} = \sum_{i=1}^m \left[ \mathbb{1}(y^{(i)} = k) - \pi_k \right] \mathbf{x}^{(i)}$

对 $b_k$ 的梯度：

$\frac{\partial \ell}{\partial b_k} = \sum_{i=1}^m \left[ \mathbb{1}(y^{(i)} = k) - \pi_k \right]$

通过这些梯度，我们可以使用梯度下降或其他优化方法来更新参数  $\mathbf{W}$  和  $\mathbf{b}$ ，使得对数似然函数最大化，从而得到最优的分类模型。

### 总结

Softmax回归的公式由多项式分布推导而来，使用Softmax函数将线性模型的输出转换为概率分布。通过最大化对数似然函数，计算参数的梯度并使用优化算法来更新参数，从而得到最优模型。最终的Softmax回归模型用于多分类问题，每个类别的概率由Softmax函数给出。

[[Notion导出/trash/人工智能/监督学习/softmax/面试题|面试题]]