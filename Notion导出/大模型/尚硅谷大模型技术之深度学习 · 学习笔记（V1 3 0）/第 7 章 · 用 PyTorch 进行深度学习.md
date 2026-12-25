# 第 7 章 · 用 PyTorch 进行深度学习

## 7.1 激活函数

激活函数为神经网络引入**非线性**，是它能够拟合复杂函数的前提。PyTorch 已经在 `torch` 命名空间中实现了常见激活函数，直接调用即可。本节从「函数式 → 导数 → 代码 → 工程取舍」几个角度逐一梳理。

> 一个心智模型：激活函数决定了「神经元被激活的强度」。线性层负责旋转/缩放特征空间，激活函数负责把它掰弯。
> 

### 7.1.1 Sigmoid 函数

Sigmoid 把任意实数压缩到 `(0, 1)`，历史上常被用作二分类输出层与隐藏层激活。

$$
\sigma(x)=\frac{1}{1+e^{-x}}
$$

它的导数有一个非常优雅的性质——可以只用函数值本身表示：

$$
\sigma'(x)=\sigma(x)\bigl(1-\sigma(x)\bigr)
$$

![Sigmoid 函数及其导数图像](../../attachments/98c6494d-708c-4098-acd5-a97703a21dec/deep-learning-9d43d14a356f.webp)

Sigmoid 函数及其导数图像

绘制函数与导数（利用 `requires_grad` + `backward()` 自动求导）：

```python
import torch
import matplotlib.pyplot as plt

x = torch.linspace(-10, 10, 1000, requires_grad=True)
fig, ax = plt.subplots(1, 2)
fig.set_size_inches(12, 4)

ax[0].plot(x.data, torch.sigmoid(x).data, "purple")
ax[0].set_title("sigmoid(x)")
ax[0].axhline(0.5, color="gray", linewidth=1)
ax[0].axhline(1, color="gray", linewidth=1)

torch.sigmoid(x).sum().backward()   # 反向传播求梯度
ax[1].plot(x.data, x.grad, "purple")
ax[1].set_title("sigmoid'(x)")
ax[1].set_ylim(0, 0.3)             # 导数最大仅 0.25

plt.show()
```

> [!note] ⚠️
> **梯度消失的根源**：Sigmoid 的导数最大值为 0.25（在 x=0 处），输入进入饱和区（x 很大或很小）后导数趋近于 0。反向传播时梯度是逐层连乘的，多个 < 0.25 的因子相乘会迅速衰减到 0，导致深层网络「学不动」。现代隐藏层几乎不再用 Sigmoid，但输出层做二分类概率仍常用。

**优缺点速览：**

- ✅ 输出范围固定 (0,1)，天然可解释为概率，导数形式简单。
- ❌ 存在饱和区导致梯度消失；输出不以 0 为中心，收敛较慢；含指数运算，计算略贵。

### 7.1.2 Tanh 函数

Tanh 可以看作「平移缩放后的 Sigmoid」，输出范围 `(-1, 1)`，以 0 为中心。

$$
\tanh(x)=\frac{1-e^{-2x}}{1+e^{-2x}}
$$

$$
\tanh'(x)=1-\tanh^2(x)
$$

![Tanh 函数及其导数图像](../../attachments/99a6a983-e76d-462a-8d16-558745062ae1/deep-learning-f3fb6eeeb710.webp)

Tanh 函数及其导数图像

```python
x = torch.linspace(-5, 5, 1000, requires_grad=True)
fig, ax = plt.subplots(1, 2)
fig.set_size_inches(12, 4)

ax[0].plot(x.data, torch.tanh(x).data, "purple")
ax[0].set_title("tanh(x)")
ax[0].axhline(-1, color="gray", linewidth=1)
ax[0].axhline(1, color="gray", linewidth=1)

torch.tanh(x).sum().backward()
ax[1].plot(x.data, x.grad, "purple")
ax[1].set_title("tanh'(x)")
plt.show()
```

> Tanh 相比 Sigmoid 输出零中心，梯度更「好走」，但饱和区依然存在，深层网络仍然会有梯度消失。导数最大值为 1（在 x=0 处），比 Sigmoid 稍好。
> 

### 7.1.3 ReLU 函数

ReLU（Rectified Linear Unit，修正线性单元）是深度学习时代的默认选择。

$$
f(x)=\max(0, x)
$$

$$
f'(x)=\begin{cases}0, & x \le 0 \\ 1, & x > 0\end{cases}
$$

> **注意**：`x = 0` 处 ReLU 不可导，工程上默认取左侧导数（即 0）。PyTorch 内部也是这样处理的。
> 

![ReLU 函数及其导数图像](../../attachments/ed88a3ba-993d-426f-90dc-1a12417dcef1/deep-learning-d06d56d19d1d.webp)

ReLU 函数及其导数图像

```python
x = torch.linspace(-5, 5, 1000, requires_grad=True)
fig, ax = plt.subplots(1, 2)
fig.set_size_inches(12, 4)

ax[0].plot(x.data, torch.relu(x).data, "purple")
ax[0].set_title("relu(x)")

torch.relu(x).sum().backward()
ax[1].plot(x.data, x.grad, "purple")
ax[1].set_title("relu'(x)")
plt.show()
```

**为什么 ReLU 大受欢迎：**

- ✅ 正区间导数恒为 1，**不会梯度消失**，深层网络可训练。
- ✅ 计算极廉价（一次比较），比指数运算快很多。
- ✅ 带来稀疏性（负半轴输出为 0），有一定正则效果。
- ❌ 存在 **神经元死亡** 问题：若某神经元长期落在负区间，梯度恒为 0，参数再也无法更新。可用 Leaky ReLU / GELU 等变体缓解。

### 7.1.4 Softmax 函数

Softmax 把一组实数映射为**和为 1 的概率分布**，专门用于多分类输出层。

$$
f(x_i)=\frac{e^{x_i}}{\sum_{j=1}^{n} e^{x_j}}
$$

它的偏导数（当我们需要手动推导反向传播时）：

$$
\frac{\partial f(x_i)}{\partial x_j}=\begin{cases}f(x_i)\bigl(1-f(x_j)\bigr), & i=j \\ -f(x_i)f(x_j), & i \ne j\end{cases}
$$

> 实践中直接调用 `torch.softmax(x, dim=1)` 即可，无需手刻。且当 Softmax 后面接交叉熵损失时，PyTorch 的 `CrossEntropyLoss` 已经把两者合并，**不要在模型里再加一层 Softmax**（否则会重复归一化，导致训练异常）。
> 

---

## 7.2 参数初始化和正则化

### 7.2.1 全连接层的参数

神经网络中可学习的参数主要集中在**全连接层（仿射层 Affine）**。PyTorch 用 `torch.nn.Linear` 实现，内部维护 `weight`（权重）和 `bias`（偏置）两个张量。

```python
import torch.nn as nn
linear = nn.Linear(5, 2)   # 5 个输入神经元、2 个输出神经元
```

> 参数形状：`weight` 为 `(out_features, in_features)`（注意 PyTorch 行是输出）。所以这里权重 `(2, 5)`，偏置 `(2,)`，共 2×5 + 2 = 12 个参数。`nn.Linear` 默认用 He（Kaiming）均匀分布初始化权重。
> 

### 7.2.2 常数初始化

把所有参数初始化为同一个常数（0、1 或任意常数）。

```python
linear = nn.Linear(5, 2)
nn.init.zeros_(linear.weight)          # 全 0
nn.init.ones_(linear.weight)           # 全 1
nn.init.constant_(linear.weight, 10)   # 全为 10
```

> [!note] 🚫
> **为什么不能用全 0 / 全相同值初始化？** 若同一层的所有权重都相等，反向传播时每个权重会收到相同的梯度、被更新成相同的值——这就是「对称性」。神经网络原本要依靠多样化的权重去学习不同的特征，一旦对称被打破不了，多个神经元等价于一个神经元，表达能力被浪费。因此权重必须**随机**初始化，且尽量让不同层的方差保持稳定。

### 7.2.3 秩初始化（单位矩阵）

把权重初始化为单位矩阵（仅方形层有效，PyTorch 会截断/补零适配）。

```python
nn.init.eye_(linear.weight)
```

> 单位矩阵初始化的意义偏向「恒等映射」，常用于某些特殊结构（如归一化流的可逆层），普通前馈网络不常用。
> 

### 7.2.4 正态分布初始化

按指定均值、标准差生成正态分布。

```python
nn.init.normal_(linear.weight, mean=0.0, std=1.0)
```

> 标准差选多大很关键：`std` 太大容易梯度爆炸，太小容易信号逐层衰减。经验上应使 `std` 与输入维度挂钩——这就引出了后面的 Xavier / He 初始化。
> 

### 7.2.5 均匀分布初始化

在指定区间 `[a, b]` 内均匀采样。

```python
nn.init.uniform_(linear.weight, a=0, b=10)
```

### 7.2.6 Xavier 初始化（Glorot 初始化）

Xavier 初始化按 **输入数与输出数** 共同确定方差，使每一层的输出方差尽量与输入方差相近，从而缓解梯度消失/爆炸。它主要针对 **Sigmoid / Tanh** 这类「对称、易饱和」的激活函数设计。

- 正态形式：均值 0，标准差

$$
\sigma=\sqrt{\frac{2}{n_{in}+n_{out}}}
$$

- 均匀形式：区间

$$
\Bigl[-\sqrt{\frac{6}{n_{in}+n_{out}}},\ \sqrt{\frac{6}{n_{in}+n_{out}}}\Bigr]
$$

其中 $n_{in}$ 为输入数，$n_{out}$ 为输出数。

```python
nn.init.xavier_normal_(linear.weight)   # Xavier 正态
nn.init.xavier_uniform_(linear.weight)  # Xavier 均匀
```

### 7.2.7 He 初始化（Kaiming 初始化）

He 初始化只依赖 **输入数**，方差比 Xavier 大一倍，专门配合 **ReLU 及其变体**（ReLU 把一半神经元置 0，需要更大初始方差来补偿）。

- 正态形式：均值 0，标准差

$$
\sigma=\sqrt{\frac{2}{n_{in}}}
$$

- 均匀形式：区间

$$
\Bigl[-\sqrt{\frac{6}{n_{in}}},\ \sqrt{\frac{6}{n_{in}}}\Bigr]
$$

```python
nn.init.kaiming_normal_(linear.weight)  # He 正态
nn.init.kaiming_uniform_(linear.weight) # He 均匀
```

> [!note] 🧭
> **怎么选初始化？** 隐藏层用 sigmoid/tanh → Xavier；用 ReLU 家族 → He/Kaiming；Transformer 里则多用 $\sim N(0, 1/\sqrt{d})$。而 `nn.Linear` 默认已经帮你做了 He 均匀初始化，所以非特殊场景「不初始化」通常也没问题。

### 7.2.8 Dropout 随机失活

Dropout（随机失活 / 暂退法）在训练时以概率 $p$ 随机把神经元输出置 0，逼迫网络不依赖某些特定神经元，是一种强力的正则化手段。

```python
import torch
dropout = torch.nn.Dropout(p=0.5)
x = torch.randint(1, 10, (10,), dtype=torch.float32)
print("Dropout前：", x)
print("Dropout后：", dropout(x))
```

> 两个容易忽略的细节：① **训练时**生效、**推理时**自动关闭（模型 `eval()` 后会关掉）；② 训练时会按 $1/(1-p)$ 放大保留的神经元，使得期望输出与推理时一致（称为 inverted dropout，PyTorch 默认如此）。
> 

---

## 7.3 搭建神经网络

### 7.3.1 自定义模型

PyTorch 中「层」「模块」「整个模型」统一抽象为 `nn.Module`，它是所有神经网络的基类。自定义模型需继承 `nn.Module` 并实现两个方法：

- `__init__`：定义各层结构、初始化参数；
- `forward`：定义前向传播逻辑，接收输入、返回输出。反向传播由 autograd 自动完成。

下面用 PyTorch 实现下图这个网络：

![三层全连接神经网络结构](../../attachments/303930a9-713e-40f5-8072-fa60190246e5/deep-learning-cd79d0ff59b5.webp)

三层全连接神经网络结构

设计要点：第 1 个隐藏层用 **Xavier 正态初始化 + Tanh**；第 2 个隐藏层用 **He 正态初始化 + ReLU**；输出层默认初始化 + **Softmax**。

```python
import torch
import torch.nn as nn

class Model(nn.Module):
    def __init__(self):
        super(Model, self).__init__()               # 调用父类初始化
        self.linear1 = nn.Linear(3, 4)              # 隐藏层1：3→4
        nn.init.xavier_normal_(self.linear1.weight) # Xavier 初始化
        self.linear2 = nn.Linear(4, 4)              # 隐藏层2：4→4
        nn.init.kaiming_normal_(self.linear2.weight)# He 初始化
        self.out = nn.Linear(4, 2)                  # 输出层：4→2

    def forward(self, x):
        x = self.linear1(x)
        x = torch.tanh(x)          # 隐藏层1 激活
        x = self.linear2(x)
        x = torch.relu(x)          # 隐藏层2 激活
        x = self.out(x)
        x = torch.softmax(x, dim=1)# 输出层激活
        return x

model = Model()
output = model(torch.randn(10, 3))
print("输出：\n", output)

for name, param in model.named_parameters():   # 查看各层参数
    print(name, param)
print(model.state_dict())                       # 也可用 state_dict()
```

### 7.3.2 查看模型结构和参数数量

借助第三方库 `torchsummary`（`pip install torchsummary`）可以一眼看到每层输出形状与参数量：

```python
from torchsummary import summary
# input_size: 单个样本特征数；batch_size: 样本数
summary(model, input_size=(3,), batch_size=10, device="cpu")
```

> 以第 1 个隐藏层为例：每个节点有 3 个权重 + 1 个偏置 = 4 个参数，4 个节点共 16 个参数，与 summary 输出一致。看懂这张表是排查「参数爆炸」与「维度对不上」的基本功。
> 

### 7.3.3 使用 Sequential 构建模型

对于简单的「顺序堆叠」结构，`nn.Sequential` 可以省去自定义类的样板代码：

```python
model = nn.Sequential(
    nn.Linear(3, 4),
    nn.Tanh(),
    nn.Linear(4, 4),
    nn.ReLU(),
    nn.Linear(4, 2),
    nn.Softmax(dim=1),
)

def init_weights(m):
    if type(m) == nn.Linear:
        nn.init.xavier_uniform_(m.weight)
        m.bias.data.fill_(0.01)

model.apply(init_weights)   # apply 会递归遍历所有子模块
print(model(torch.randn(10, 3)))
```

> `Sequential` 简单直观，但**只能表达纯顺序结构**。一旦需要残差连接、分支、多输入多输出等灵活结构，就必须回到自定义 `nn.Module`。
> 

---

## 7.4 损失函数

损失函数衡量「预测与真实」的差距，是反向传播的源头。按任务类型划分成三类。

### 7.4.1 二分类任务：BCELoss

二元交叉熵（Binary Cross-Entropy）用于二分类，标签通常为 0/1：

$$
L=-\frac{1}{n}\sum_{i=1}^{n}\Bigl[y_i\log \hat{y}_i+(1-y_i)\log(1-\hat{y}_i)\Bigr]
$$

其中 $y_i$ 为真实标签（0 或 1），$\hat{y}_i$ 为预测为 1 的概率。

```python
import torch
import torch.nn as nn

target = torch.tensor([[1], [0], [0]], dtype=torch.float32)  # 真实值
input = torch.randn((3, 1))
prediction = torch.sigmoid(input)     # 先过 Sigmoid 得到概率
loss = nn.BCELoss()
print(loss(prediction, target))
```

> 注意：`BCELoss` 的输入必须是**已经过 Sigmoid 的概率**。如果想直接喂 logits，请用 `BCEWithLogitsLoss`（数值更稳定）。
> 

### 7.4.2 多分类任务：CrossEntropyLoss

多类交叉熵对每个样本所有类别的「真实标签 × 预测概率」加权求和：

$$
L=-\frac{1}{n}\sum_{i=1}^{n}\sum_{c=1}^{C} y_{i,c}\log \hat{y}_{i,c}
$$

其中 $C$ 为类别数，$y_{i,c}$ 表示样本 $i$ 是否属于类别 $c$（one-hot），$\hat{y}_{i,c}$ 为预测概率。

```python
import torch
import torch.nn as nn

# 真实值为类别下标
target = torch.tensor([1, 0, 3, 2, 5, 4])
input = torch.randn((6, 8))          # 6 个样本，8 个类别
loss = nn.CrossEntropyLoss()
print(loss(input, target))

# 真实值也可以是概率分布
target = torch.randn(6, 8).softmax(dim=1)
print(nn.CrossEntropyLoss()(torch.randn((6, 8)), target))
```

> [!note] 💡
> `nn.CrossEntropyLoss` 内部等价于 `LogSoftmax` + `NLLLoss`。因此**上一层的输出不需要、也不应该再做 Softmax**——否则等于归一化了两次，梯度会出错。这是新手最常见的坑之一。

### 7.4.3 回归任务：MAE / MSE / Smooth L1

**MAE（L1 Loss，平均绝对误差）**

$$
L=\frac{1}{n}\sum_{i=1}^{n}\bigl|y_i-\hat{y}_i\bigr|
$$

![L1 Loss（MAE）曲线](../../attachments/f2164db5-cc1d-4505-9e95-152493bf7a77/deep-learning-ba003e60b585.webp)

L1 Loss（MAE）曲线

> L1 对异常值鲁棒（异常带来的残差只线性增长），但在 0 点不可导。
> 

**MSE（L2 Loss，均方误差）**

$$
L=\frac{1}{n}\sum_{i=1}^{n}\bigl(y_i-\hat{y}_i\bigr)^2
$$

![L2 Loss（MSE）曲线](../../attachments/6b55178e-6958-44ca-bb30-9954777fd9a2/deep-learning-9cf596feb7b3.webp)

L2 Loss（MSE）曲线

> L2 对大误差惩罚更重（平方增长），对异常值敏感，极端情况下会梯度爆炸。
> 

**Smooth L1（平滑 L1）**

$$
\text{SmoothL1}=\begin{cases}\frac{1}{2}(y_i-\hat{y}_i)^2, & |y_i-\hat{y}_i|<1 \\ |y_i-\hat{y}_i|-\frac{1}{2}, & |y_i-\hat{y}_i|\ge 1\end{cases}
$$

![Smooth L1 Loss 曲线](../../attachments/890d9ecb-a338-4763-add3-26cae3e19f33/deep-learning-0ff6b192a0be.webp)

Smooth L1 Loss 曲线

> Smooth L1 在误差小（<1）时用 L2、平滑可导；误差大（≥1）时退化为 L1、抑制异常值，兼具两家之长。目标检测里非常常用。
> 

> [!note] 🔁
> **一个完整的训练小循环**（损失 + 反向 + 优化器 + 清梯度）——请记住这四步的顺序，几乎所有 PyTorch 训练代码都是这个骨架：`loss.backward()` → `optimizer.step()` → `optimizer.zero_grad()`。

```python
import torch
from torch import nn, optim

model = nn.Linear(5, 3)          # 用简单线性层演示
X = torch.randn(2, 5)
target = torch.zeros(2, 3)

loss = nn.MSELoss()
optimizer = optim.SGD(model.parameters(), lr=1)

loss(model(X), target).backward()   # 1) 反向传播
optimizer.step()                    # 2) 更新参数
optimizer.zero_grad()               # 3) 清空梯度
```

---

## 7.5 参数更新方法（优化器）

### 7.5.1 Momentum（动量法）

动量法把「历史梯度的加权和」也纳入更新，相当于给优化过程装上惯性，能冲过狭窄的沟谷、加速收敛：

$$
V \leftarrow \alpha V-\eta \nabla
$$

$$
W \leftarrow W+V
$$

其中 $V$ 为历史（负）梯度加权和，$\alpha$ 为历史权重（如 0.9），$\nabla=\partial L/\partial W$ 为当前梯度，$\eta$ 为学习率。

```python
# 只需给 SGD 设置 momentum 参数即可
optimizer = torch.optim.SGD([X], lr=lr, momentum=0.9)
```

> 直观理解：每次更新方向 = 当前梯度方向 + 一部分上一步的方向。在「峡谷」地形里横摆的梯度会被抵消、纵向前进被累积，从而更快到底。
> 

### 7.5.2 学习率衰减

训练后期如果学习率一直很大，会在最优点附近来回震荡。学习率衰减让 $\eta$ 随 epoch 逐步减小，先「大步探索」再「小步微调」。

**等间隔衰减 StepLR**——每隔 `step_size` 个 epoch 把学习率乘 `gamma`：

```python
scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=20, gamma=0.7)
# 每个 epoch 末尾调用 scheduler.step()
```

![StepLR 学习率呈阶梯状下降](../../attachments/7da659fe-5cab-4818-90aa-f0bac6ec52c0/deep-learning-cdf3f1f6c395.webp)

StepLR 学习率呈阶梯状下降

**指定间隔衰减 MultiStepLR**——在指定 epoch（milestones）处衰减：

```python
scheduler = torch.optim.lr_scheduler.MultiStepLR(optimizer, milestones=[10, 50, 200], gamma=0.7)
```

![MultiStepLR 在指定节点突变](../../attachments/e7fe0ce3-b198-46e5-9b15-a82c19dacded/deep-learning-92508a0b842e.webp)

MultiStepLR 在指定节点突变

**指数衰减 ExponentialLR**——$\eta \leftarrow \eta \times \gamma^{epoch}$，平滑连续下降：

```python
scheduler = torch.optim.lr_scheduler.ExponentialLR(optimizer, gamma=0.99)
```

![ExponentialLR 指数级平滑下降](../../attachments/c07db7cd-da6c-4e13-8e73-6a9bd5a04cef/deep-learning-2f8b62d33d5f.webp)

ExponentialLR 指数级平滑下降

> [!note] ⏱️
> `scheduler.step()` 的调用时机很重要：通常放在**每个 epoch 结束时**（即一批 mini-batch 训练完之后）调用一次。若放进 batch 循环内部，学习率会下降得过快。

### 7.5.3 AdaGrad（自适应梯度）

AdaGrad 为**每个参数**维护独立的、随训练递减的学习率：梯度一直很大的方向学习率被压小，梯度稀疏的方向学习率保持较大。

$$
H \leftarrow H+\nabla^2
$$

$$
W \leftarrow W-\eta\frac{1}{\sqrt{H}}\nabla
$$

其中 $H$ 为历史梯度的平方和。

```python
optimizer = torch.optim.Adagrad([X], lr=lr)
```

> 缺点：$H$ 只增不减，学习率单调下降，训练久了会「过早停止」学习。这直接催生了 RMSProp。
> 

### 7.5.4 RMSProp（均方根传播）

RMSProp 是 AdaGrad 的改进：不再把所有历史梯度一视同仁地累加，而是用**指数移动加权平均**逐渐遗忘久远的梯度：

$$
H \leftarrow \alpha H+(1-\alpha)\nabla^2
$$

$$
W \leftarrow W-\eta\frac{1}{\sqrt{H}}\nabla
$$

其中 $H$ 为历史梯度平方和的指数移动平均，$\alpha$ 为权重（如 0.99）。

```python
optimizer = torch.optim.RMSprop([X], lr=lr, alpha=0.99)
```

> 口诀：**AdaGrad 记全部旧账，RMSProp 只记最近一段时间的账**。因此在非平稳目标（如 RNN）上 RMSProp 表现更好。
> 

### 7.5.5 Adam（自适应矩估计）

Adam 同时融合了 **Momentum（一阶动量）** 与 **RMSProp（二阶动量）**，并做了偏差修正，是实践中最常用的默认优化器：

$$
v \leftarrow \alpha_1 v+(1-\alpha_1)\nabla
$$

$$
h \leftarrow \alpha_2 h+(1-\alpha_2)\nabla^2
$$

$$
\hat{v}=\frac{v}{1-\alpha_1^{t}},\qquad \hat{h}=\frac{h}{1-\alpha_2^{t}}
$$

$$
W \leftarrow W-\eta\frac{\hat{v}}{\sqrt{\hat{h}}}+\text{(eps)}
$$

其中 $\eta$ 为学习率，$\alpha_1,\alpha_2$ 为一阶/二阶动量系数（默认 0.9 / 0.999），$t$ 为迭代次数（从 1 开始）。

![Adam 优化轨迹（对比 SGD）](../../attachments/90269571-3a24-47fa-bae7-3f5987991a15/deep-learning-3694a6828a3c.webp)

Adam 优化轨迹（对比 SGD）

```python
optimizer = torch.optim.Adam([X], lr=lr, betas=(0.9, 0.999))
```

> [!note] 🏆
> **偏差修正为什么必要？** $v,h$ 从 0 开始累加，训练初期（t 很小）会严重偏小。除以 $1-\alpha^t$ 正好把它放大回无偏估计，避免前几步更新被「压得过小」。这是 Adam 能「开箱即用」的关键之一。

**优化器家族一张图记住：** SGD → Momentum（加惯性）→ AdaGrad（自适应、单调降）→ RMSProp（自适应、指数遗忘）→ Adam（一阶+二阶动量+偏差修正）。

---

## 7.6 应用案例：房价预测

使用 Kaggle 的 **House Prices** 数据集（`pip install pandas scikit-learn`）演示一个端到端的回归流程。数据文件 `data/house_prices.csv`，目标列 `SalePrice`。

### 7.6.1 特征工程

- 数值型特征：用**均值**填充缺失 → **标准化**；
- 类别型特征：用字符串 `"NaN"` 填充缺失 → **独热编码**；
- 用 `ColumnTransformer` 把两条管道组合，再用 `TensorDataset` 封装成 PyTorch 数据集。

```python
import torch
import pandas as pd
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

def create_dataset():
    data = pd.read_csv("data/house_prices.csv")
    data.drop(["Id"], axis=1, inplace=True)
    X = data.drop("SalePrice", axis=1)
    y = data["SalePrice"]

    numerical_features = X.select_dtypes(exclude="object").columns
    categorical_features = X.select_dtypes(include="object").columns
    x_train, x_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42)

    numerical_transformer = Pipeline(steps=[
        ("fillna", SimpleImputer(strategy="mean")),
        ("std", StandardScaler()),
    ])
    categorical_transformer = Pipeline(steps=[
        ("fillna", SimpleImputer(strategy="constant", fill_value="NaN")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer(transformers=[
        ("num", numerical_transformer, numerical_features),
        ("cat", categorical_transformer, categorical_features),
    ])

    x_train = pd.DataFrame(preprocessor.fit_transform(x_train).toarray(),
                           columns=preprocessor.get_feature_names_out())
    x_test = pd.DataFrame(preprocessor.transform(x_test).toarray(),
                          columns=preprocessor.get_feature_names_out())

    train_dataset = TensorDataset(torch.tensor(x_train.values).float(),
                                  torch.tensor(y_train.values).float())
    test_dataset = TensorDataset(torch.tensor(x_test.values).float(),
                                 torch.tensor(y_test.values).float())
    return train_dataset, test_dataset, x_train.shape[1]
```

### 7.6.2 搭建模型

一个带 BatchNorm 与 Dropout 的两层 MLP：

```python
model = nn.Sequential(
    nn.Linear(feature_num, 128),
    nn.BatchNorm1d(128),
    nn.ReLU(),
    nn.Dropout(0.2),
    nn.Linear(128, 1),
)
```

### 7.6.3 损失函数：对数均方根误差

房价更关心**相对误差**而非绝对误差：20 万的房子错 10 万很严重，1000 万的房子错 10 万微不足道。为此在 log 空间上算 RMSE：

$$
\text{Loss}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}\bigl(\log y_i-\log\hat{y}_i\bigr)^2}
$$

```python
def log_rmse(pred, target):
    mse = nn.MSELoss()
    pred.squeeze_()
    pred = torch.clamp(pred, 1, float("inf"))   # 限制在 [1, +inf), 防 log(0)
    return torch.sqrt(mse(torch.log(pred), torch.log(target)))
```

> `torch.clamp(pred, 1, inf)` 是为了防止预测值 ≤ 0 时 `log` 出错（`log(0)` = -inf，`log(负数)` = NaN）。这是动手时极易忽略的工程细节。
> 

### 7.6.4 模型训练

```python
def train(model, train_dataset, test_dataset, lr, epoch_num, batch_size, device):
    def init_weight(layer):
        if type(layer) == nn.Linear:
            nn.init.xavier_normal_(layer.weight)
    model.apply(init_weight)
    model = model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    train_loss_list, test_loss_list = [], []
    for epoch in range(epoch_num):
        model.train()
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        train_loss_accumulate = 0
        for X, y in train_loader:
            X, y = X.to(device), y.to(device)
            output = model(X)
            loss_value = log_rmse(output, y)
            optimizer.zero_grad()
            loss_value.backward()
            optimizer.step()
            train_loss_accumulate += loss_value.item()
        this_train_loss = train_loss_accumulate / len(train_loader)
        train_loss_list.append(this_train_loss)

        model.eval()
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=True)
        test_loss_accumulate = 0
        with torch.no_grad():
            for X, y in test_loader:
                X, y = X.to(device), y.to(device)
                output = model(X)
                test_loss_accumulate += log_rmse(output, y).item()
        this_test_loss = test_loss_accumulate / len(test_loader)
        test_loss_list.append(this_test_loss)

        print(f"train_loss:{this_train_loss:.6f}, test_loss:{this_test_loss:.6f}")
    return train_loss_list, test_loss_list

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
train_loss_list, test_loss_list = train(model, train_dataset, test_dataset, 0.1, 200, 64, device)
```

> [!note] ✅
> **训练/验证切换是纪律**：`model.train()` 会开启 Dropout 和 BatchNorm 的训练行为；`model.eval()` 会关闭它们。验证阶段务必配合 `with torch.no_grad():`，既省显存又提速。忘记切换是「训练集很好、验证集崩掉」的常见元凶。

---

## 7.7 本章小结

本章把「用 PyTorch 完整搭一个深度学习模型」所需的所有零件串了起来：

1. **激活函数**：Sigmoid / Tanh（对称、易饱和）、ReLU（默认首选）、Softmax（多分类输出）。
2. **参数初始化**：对称性要求随机初始化；Xavier 配 Sigmoid/Tanh，He 配 ReLU；`nn.Linear` 默认已是 He 均匀。
3. **正则化**：Dropout 随机失活，训练开、推理关。
4. **模型搭建**：继承 `nn.Module` 实现 `__init__` + `forward`；简单结构可用 `nn.Sequential`。
5. **损失函数**：BCELoss（二分类）、CrossEntropyLoss（多分类，内含 Softmax）、MAE/MSE/Smooth L1（回归）。
6. **参数更新**：Momentum、学习率衰减（Step/MultiStep/Exponential）、AdaGrad、RMSProp、Adam（默认推荐）。
7. **实战案例**：房价预测，用 log-RMSE 衡量相对误差。

> 训练四步曲再强调一次：**前向 → `loss.backward()` → `optimizer.step()` → `optimizer.zero_grad()`**。
> 

---

## 7.8 常见问题

### 为什么全 0 初始化会让网络学不好？

因为所有权重相同会破坏神经元的「对称性」：反向传播时它们得到相同梯度、更新成相同值，多个神经元退化为一个，网络不再有多样化特征。必须随机初始化（且各层方差要合理）。

### CrossEntropyLoss 前面还要不要加 Softmax？

不要。`nn.CrossEntropyLoss` 内部已包含 `LogSoftmax + NLLLoss`。再加一层 Softmax 等于重复归一化，会导致梯度错误、训练异常。

### Xavier 和 He 初始化怎么选？

Xavier 适合 Sigmoid/Tanh（对称、不丢信息）；He（Kaiming）把方差放大一倍，专门补偿 ReLU 丢弃一半神经元。用 ReLU 家族就选 He。

### 训练效果好、验证集却很差，可能是什么原因？

常见三连：① 验证时忘记 `model.eval()` 和 `torch.no_grad()`；② 过拟合（可加 Dropout/正则/早停）；③ 数据泄漏（测试集参与了预处理 fit）。先排查前两项。

### 为什么要对房价误差取 log？

取 log 后衡量的是**相对误差**：房价高低不同但误差占比相同时惩罚应接近，才符合业务直觉。并注意用 `torch.clamp` 防止对非正数取对数。