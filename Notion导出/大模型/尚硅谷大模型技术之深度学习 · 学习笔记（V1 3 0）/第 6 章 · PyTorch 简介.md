# 第 6 章 · PyTorch 简介

# 6.1 什么是 PyTorch

PyTorch 是一个开源的 Python 机器学习库，底层由 C++ 实现。它的前身是 Torch——一个用 Lua 编写、有着与 NumPy 类似张量操作的机器学习科学计算框架。PyTorch 把它带到了 Python 生态，并广泛应用于计算机视觉、自然语言处理等人工智能领域。

PyTorch 的两大核心特征：

- **张量计算**：类似 NumPy 的多维数组运算，但能在 GPU / MPS 等硬件加速器上运行。
- **自动微分**：基于带自动微分系统的深度神经网络，能自动计算梯度。

> 官网地址：[https://pytorch.org/](https://pytorch.org/)
> 

> [!note] 🧭
> **一句话理解**：NumPy 给的是「会算的多维数组」，PyTorch 给的是「会算 + 能上 GPU + 能自动求导的多维数组」——这正是训练神经网络最关键的三个能力。

# 6.2 PyTorch 安装

PyTorch 分为 **CPU 版本** 和 **GPU 版本**。版本选择页面：[https://pytorch.org/get-started/locally/](https://pytorch.org/get-started/locally/)

## 6.2.1 CPU 版本安装

直接通过 pip 安装即可：

```python
pip3 install torch torchvision torchaudio
```

若需离线安装，可到 [https://download.pytorch.org/whl/torch/](https://download.pytorch.org/whl/torch/) 下载对应的 whl 包。手动下载时务必注意 **PyTorch 与 torchvision 的版本对应关系**，可到 [https://github.com/pytorch/vision](https://github.com/pytorch/vision) 或 [https://pytorch.org/get-started/previous-versions/](https://pytorch.org/get-started/previous-versions/) 查看。

## 6.2.2 GPU 版本安装

绝大多数情况下我们会安装 GPU 版本。PyTorch 目前不仅支持 NVIDIA 的 CUDA GPU，还支持 AMD 的 ROCm GPU。GPU 版安装只需两步：

1. 根据 NVIDIA 驱动版本与要安装的 PyTorch 版本，确定要装的 **CUDA 版本**。
2. 根据 CUDA 版本，安装对应版本的 PyTorch。

### GPU 计算能力要求

N 卡要求计算能力（compute capability）**≥ 3.0**，可在 [https://developer.nvidia.cn/cuda-gpus#compute](https://developer.nvidia.cn/cuda-gpus#compute) 查询具体显卡的计算能力。

### CUDA 版本如何选择

CUDA（Compute Unified Device Architecture）是 NVIDIA 开发的并行计算平台，让开发者能利用 GPU 做通用计算。选版本时要同时满足两个约束：

| 约束方向 | 查看方式 |
| --- | --- |
| 驱动支持的最高 CUDA 版本 | `nvidia-smi` 命令的 CUDA Version 栏，或 NVIDIA 控制面板 → 系统信息 → 组件 → NVCUDA64.DLL |
| 目标 PyTorch 支持的 CUDA 版本 | PyTorch 下载页面或 [https://download.pytorch.org/whl/torch/](https://download.pytorch.org/whl/torch/) 中的 `cuXXX` 标记（如 `cu126` 表示支持 CUDA 12.6） |

两者取交集即可。若机器已有合适的显卡驱动，通常 **不必单独安装 CUDA Toolkit**（PyTorch 的 pip 包已自带对应 CUDA 运行时）。

## 6.2.3 安装并验证

推荐新建虚拟环境安装：

```python
conda create -n pytorch-2.6.0-gpu python=3.12
conda activate pytorch-2.6.0-gpu
# 复制官网给出的安装命令执行，例如：
# pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
```

若下载慢或失败，可配置国内镜像源：

```python
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

在虚拟环境中使用 Jupyter Notebook 需另行安装：`conda install jupyter notebook`。编写代码时记得在 IDE 中选择新建的虚拟环境作为 Python 解释器。

安装完做一次自检：

```python
import torch
print(torch.__version__)          # 版本号
print(torch.cuda.is_available())  # True 表示 GPU 可用
```

> [!note] ✅
> **自检通过标准**：`torch.cuda.is_available()` 返回 `True` 说明 GPU 版安装成功。

# 6.3 张量创建

Tensor（张量）是 PyTorch 的核心数据结构。在深度学习中，张量表示**多维数组**，是标量、向量、矩阵的推广。例如一张 RGB 图像就是一个三维张量：第 1 维是高、第 2 维是宽、第 3 维是颜色通道。

## 6.3.1 基本张量创建

### torch.tensor(data) —— 按内容创建

```python
import torch
import numpy as np

# 创建标量张量
tensor1 = torch.tensor(10)
print(tensor1)

# 使用列表创建张量
tensor2 = torch.tensor([1, 2, 3])
print(tensor2)

# 使用 numpy 创建张量
tensor3 = torch.tensor(np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))
print(tensor3)
```

### torch.Tensor(size) —— 按形状创建

```python
# 创建指定形状的张量，默认类型为 float32
tensor1 = torch.Tensor(3, 2, 4)
print(tensor1)
print(tensor1.dtype)

# 也可以传入内容来创建
tensor2 = torch.Tensor([[1, 2, 3, 4], [5, 6, 7, 8]])
print(tensor2)
```

> 注意 `torch.Tensor` 与 `torch.tensor` 大小写不同：前者是类构造器（传形状时返回未初始化内存），后者是工厂函数（按值创建）。
> 

### 创建指定类型的张量

| 方法 | 数据类型 |
| --- | --- |
| `torch.IntTensor` | int32 |
| `torch.LongTensor` | int64 |
| `torch.ShortTensor` | int16 |
| `torch.FloatTensor` | float32 |
| `torch.DoubleTensor` | float64 |

也可在 `torch.tensor()` 中用 `dtype` 参数指定：

```python
# 元素类型不匹配会做类型转换（截断，不是四舍五入）
tensor1 = torch.IntTensor([1.1, 2.2, 3.6])   # -> [1, 2, 3]
tensor2 = torch.tensor([3.1, 2.2, 1.6], dtype=torch.int32)
print(tensor1)
print(tensor2)

print(torch.LongTensor([1, 2, 3]).dtype)   # torch.int64
print(torch.FloatTensor([9, 8, 7]).dtype)  # torch.float32
```

## 6.3.2 指定区间的张量创建

```python
# arange(start, end, step)：[start, end) 内按步长生成
tensor1 = torch.arange(10, 30, 2)
print(tensor1)

# arange(end)：[0, end)，步长 1
tensor2 = torch.arange(6)
print(tensor2)

# linspace(start, end, steps)：区间内均匀取 steps 个点（含端点）
tensor3 = torch.linspace(10, 30, 5)
print(tensor3)

# logspace(start, end, steps, base)：以 base 为底，区间内的数为指数
tensor4 = torch.logspace(1, 3, 3, 2)  # 2^1, 2^2, 2^3 = [2, 4, 8]
print(tensor4)
```

## 6.3.3 按数值填充张量

| 函数 | 说明 |
| --- | --- |
| `torch.zeros(size)` | 全 0 |
| `torch.ones(size)` | 全 1 |
| `torch.full(size, value)` | 按指定值填充 |
| `torch.empty(size)` | 未初始化（内容随机，速度快） |
| `torch.zeros_like(input)` / `ones_like` / `full_like` / `empty_like` | 与给定张量同形状 |
| `torch.eye(n, [m])` | 单位矩阵 |

```python
tensor1 = torch.zeros(2, 3)
print(tensor1)

print(torch.ones_like(tensor1))         # 同形状全 1
print(torch.full((2, 3), 6))           # 同形状全 6

print(torch.eye(3))       # 3*3 单位矩阵
print(torch.eye(3, 4))    # 3 行 4 列
```

## 6.3.4 随机张量创建

| 函数 | 说明 |
| --- | --- |
| `torch.rand(size)` | [0, 1) 均匀分布 |
| `torch.randint(low, high, size)` | [low, high) 均匀分布整数 |
| `torch.randn(size)` | 标准正态分布 N(0,1) |
| `torch.normal(mean, std, size)` | 自定义正态分布 |
| `torch.rand_like` / `randint_like` / `randn_like` | 与给定张量同形状 |
| `torch.randperm(n)` | 0~n-1 的随机排列（洗牌） |

```python
print(torch.rand(2, 3))                     # [0,1) 均匀
tensor1 = torch.rand(2, 3)
print(torch.randint_like(tensor1, 1, 10))   # 同形状 [1,10) 整数
print(torch.randn(4, 2))                    # 标准正态
tensor2 = torch.normal(5, 1, tensor1.shape) # 均值5 标准差1 的正态
print(tensor2)
print(torch.randperm(10))                   # 随机排列
```

随机种子控制可复现性：

```python
print(torch.random.initial_seed())   # 查看当前种子
torch.manual_seed(42)                # 设置种子
print(torch.random.initial_seed())
```

# 6.4 张量转换

## 6.4.1 元素类型转换

```python
tensor1 = torch.tensor([1, 2, 3])
print(tensor1, tensor1.dtype)

# 方式一：type(dtype)
tensor1 = tensor1.type(torch.float32)
print(tensor1, tensor1.dtype)

# 方式二：double() / long() / float() 等
tensor1 = torch.tensor([1, 2, 3]).double()
print(tensor1)
tensor1 = tensor1.long()
print(tensor1, tensor1.dtype)
```

## 6.4.2 Tensor 与 ndarray 转换

| 方向 | 方法 | 是否共享内存 |
| --- | --- | --- |
| Tensor → ndarray | `Tensor.numpy()` | ✅ 共享 |
| ndarray → Tensor | `torch.from_numpy(ndarray)` | ✅ 共享 |
| ndarray → Tensor | `torch.tensor(ndarray)` | ❌ 拷贝 |

> 共享内存意味着改一个，另一个也跟着变；需要独立副本时用 `.numpy().copy()` 或 `.copy()`。
> 

```python
# numpy() 共享内存
tensor1 = torch.rand(3, 2)
numpy_array = tensor1.numpy()
tensor1[:, 0] = 4      # 修改 tensor，ndarray 同步变化
print(numpy_array)

numpy_array = tensor1.numpy().copy()  # 拷贝，互不影响
```

```python
import numpy as np
# from_numpy 共享内存
numpy_array = np.random.randn(3)
tensor1 = torch.from_numpy(numpy_array)
numpy_array[0] = 100   # 修改 ndarray，tensor 同步变化
print(tensor1)

# torch.tensor 不共享内存
tensor2 = torch.tensor(numpy_array)
numpy_array[0] = -1    # 不影响 tensor2
print(tensor2)
```

## 6.4.3 Tensor 与标量转换

张量中只有 1 个元素时，用 `Tensor.item()` 提取为 Python 标量：

```python
tensor1 = torch.tensor(1)
print(tensor1.item())   # 1
```

# 6.5 张量数值计算

## 6.5.1 四则运算

| 运算 | 运算符 | 函数（不改原值） | 函数（原地修改） |
| --- | --- | --- | --- |
| 加 | `+` | `add()` | `add_()` |
| 减 | `-` | `sub()` | `sub_()` |
| 乘 | `*` | `mul()` | `mul_()` |
| 除 | `/` | `div()` | `div_()` |

> **下划线后缀约定**：带 `_` 的方法（`add_`、`neg_`、`pow_` …）是 **in-place（原地）操作**，会直接修改原张量；不带下划线的返回新张量。
> 

```python
tensor1 = torch.randint(1, 9, (2, 3))
print(tensor1 + 10)     # 返回新张量
print(tensor1.add(10))  # 返回新张量，tensor1 不变
print(tensor1.add_(10)) # 原地修改 tensor1
```

其它常用一元运算同样遵循「带下划线=原地」：`-`/`neg()`/`neg_()` 取负，`**`/`pow()`/`pow_()` 求幂，`sqrt()`/`sqrt_()` 开方，`exp()`/`exp_()` 以 e 为底求幂，`log()`/`log_()` 求自然对数。

```python
t1 = torch.tensor([1., 2., 3.])
print(t1.exp())    # e^x
print(t1.log())    # ln(x)
print(t1.sqrt())   # 开方
print(t1.pow(2))   # 平方
```

## 6.5.2 哈达玛积（元素级乘法）

两个形状相同的矩阵对应位置元素相乘，称哈达玛积（Hadamard product），用 `*` 或 `mul()`：

```python
tensor1 = torch.tensor([[1, 2], [3, 4]])
tensor2 = torch.tensor([[1, 2], [3, 4]])
print(tensor1 * tensor2)      # [[1,4],[9,16]]
print(tensor1.mul(tensor2))
```

## 6.5.3 矩阵乘法

| 方法 | 适用维度 |
| --- | --- |
| `mm()` | 严格二维矩阵相乘 |
| `@` / `matmul()` | 多维张量，按最后两维做矩阵乘法，其余维度广播 |

```python
# 2 维矩阵乘法
tensor1 = torch.tensor([[1, 2, 3], [4, 5, 6]])   # (2,3)
tensor2 = torch.tensor([[1, 2], [3, 4], [5, 6]]) # (3,2)
print(tensor1.mm(tensor2))
print(tensor1 @ tensor2)
print(tensor1.matmul(tensor2))

# 3 维张量：# 按最后两维相乘，其余维广播
tensor1 = torch.tensor([[[1, 2, 3], [4, 5, 6]], [[6, 5, 4], [3, 2, 1]]])
tensor2 = torch.tensor([[[1, 2], [3, 4], [5, 6]], [[6, 5], [4, 3], [2, 1]]])
print(tensor1 @ tensor2)
```

## 6.5.4 节省内存

`X = X @ Y` 会先算 `X@Y` 分配新内存，再让 `X` 指向新地址（`id(X)` 会变）。若之后不再用旧 `X`，可用**切片赋值**复用内存：

```python
X = torch.randint(1, 9, (3, 2, 4))
Y = torch.randint(1, 9, (3, 4, 1))
print(id(X))
X[:] = X @ Y      # 原地写回，id 不变，省内存
print(id(X))
```

# 6.6 张量运算函数

| 函数 | 作用 |
| --- | --- |
| `sum()` | 求和 |
| `mean()` | 均值 |
| `max()` / `min()` | 最大/最小值及其索引 |
| `argmax()` / `argmin()` | 最大/最小值的索引 |
| `std()` | 标准差 |
| `unique()` | 去重 |
| `sort()` | 排序 |

以上函数都支持 `dim=` 参数，沿指定维度计算：

```python
tensor1 = torch.randint(1, 9, (3, 2, 4)).float()
print(tensor1.sum())            # 全部求和
print(tensor1.sum(dim=0))       # 按第 0 维求和
print(tensor1.mean(dim=1))      # 按第 1 维求均值
print(tensor1.max(dim=2))       # 按第 2 维求最大值与索引
print(tensor1.argmin())         # 最小值的索引
print(tensor1.std())            # 标准差
print(tensor1.unique())         # 去重
print(tensor1.sort())           # 排序（返回值+索引）
```

# 6.7 张量索引操作

## 6.7.1 简单索引

```python
tensor1 = torch.randint(1, 9, (3, 5, 4))
print(tensor1[0])         # 第 0 维第 0
print(tensor1[:, 1])      # 第 0 维全部，第 1 维第 1
print(tensor1[2, 1, 3])   # 第 0 维 2、第 1 维 1、第 2 维 3
```

## 6.7.2 范围索引

```python
print(tensor1[1:])                 # 第 0 维第 1 到最后
print(tensor1[-1:, 1:4, 0:3])      # 各维用切片
```

## 6.7.3 列表索引（花式索引）

```python
# 取 [0,1] 与 [1,2] 两对坐标
print(tensor1[[0, 1], [1, 2]])
```

## 6.7.4 布尔索引

用条件生成布尔掩码，再筛选元素：

```python
# 第 2 维第 0 列 > 5 的元素
print(tensor1[:, :, 0] > 5)             # 布尔掩码
print(tensor1[tensor1[:, :, 0] > 5])    # 取出满足的元素
```

# 6.8 张量形状操作

## 6.8.1 交换维度

```python
tensor1 = torch.randint(1, 9, (2, 3, 6))
print(tensor1.transpose(1, 2))   # 只交换两个维度
print(tensor1.permute(2, 0, 1))  # 重排多个维度：(2,3,6)->(6,2,3)
```

## 6.8.2 调整形状

| 方法 | 说明 |
| --- | --- |
| `reshape()` | 调整形状，必要时复制数据 |
| `view()` | 调整形状，要求内存连续，与原张量 **共享内存** |

```python
tensor1 = torch.randint(1, 9, (3, 5, 4))
print(tensor1.reshape(6, 10))
print(tensor1.reshape(3, -1))   # -1 自动推断
```

`view()` 要求内存连续（`is_contiguous()` 判断），转置后往往不连续，需先 `contiguous()`：

```python
tensor1 = torch.randint(1, 9, (3, 5, 4))
print(tensor1.view(-1, 10))          # 连续时可 view

tensor2 = tensor1.T                   # 转置后不连续
print(tensor2.is_contiguous())        # False
print(tensor2.contiguous().view(-1))  # 先转连续再 view
```

## 6.8.3 增加 / 删除维度

```python
tensor1 = torch.tensor([1, 2, 3, 4, 5])
print(tensor1.unsqueeze(dim=0).shape)   # (1,5)
print(tensor1.unsqueeze(dim=1).shape)   # (5,1)
print(tensor1.unsqueeze(dim=-1).shape)  # (5,1)

# squeeze() 删除所有大小为 1 的维度
tensor2 = tensor1.unsqueeze_(dim=0)     # (1,5)
print(tensor2.squeeze().shape)          # (5,)
```

# 6.9 张量拼接操作

| 函数 | 说明 |
| --- | --- |
| `torch.cat(tensors, dim)` | 按**已有维度**拼接，其它维度大小须相同 |
| `torch.stack(tensors, dim)` | 按**新维度**堆叠，所有张量形状须完全一致 |

```python
# cat：沿第 1 维拼接
tensor1 = torch.randint(1, 9, (2, 2, 5))
tensor2 = torch.randint(1, 9, (2, 1, 5))
print(torch.cat([tensor1, tensor2], dim=1).shape)   # (2,3,5)

# stack：在第 2 维新开一维堆叠
tensor1 = torch.randint(1, 9, (3, 1, 5))
tensor2 = torch.randint(1, 9, (3, 1, 5))
tensor3 = torch.stack([tensor1, tensor2], dim=2)
print(tensor3.shape)   # (3,1,2,5)
```

# 6.10 自动微分模块（torch.autograd）

训练神经网络时，框架会根据模型构建一张**计算图（computational graph）**，记录「哪些数据经过哪些操作组合出输出」，再通过反向传播，根据损失函数对参数的梯度来调整权重。PyTorch 内置的微分引擎 `torch.autograd` 自动完成这套梯度计算。

考虑最简单的单层神经网络：输入 x、参数 w、偏置 b、损失函数 L：

![单层神经网络计算图：x 与 w 相乘加 b 得到 z，再与目标 y 计算 MSE 损失](../../attachments/bb9f373b-0991-4c3c-8cec-cdef07159748/deep-learning-ea5d3f7df93b.webp)

单层神经网络计算图：x 与 w 相乘加 b 得到 z，再与目标 y 计算 MSE 损失

```python
import torch

x = torch.tensor(10.0)              # 输入
y = torch.tensor(3.0)               # 目标值
w = torch.rand(1, 1, requires_grad=True)  # 权重
b = torch.rand(1, 1, requires_grad=True)  # 偏置

z = w * x + b                       # 前向
loss = torch.nn.MSELoss()           # 损失函数
loss_value = loss(z, y)             # 计算损失

loss_value.backward()               # 反向传播：自动求梯度
print("w 的梯度:\n", w.grad)
print("b 的梯度:\n", b.grad)
```

关键概念：

- **叶子节点**：x、w、b 这类不依赖其它计算得到的张量，是计算图的基石。叶子节点张量**不能做 in-place 操作**。`is_leaf` 属性可判断：

```python
print(x.is_leaf)          # True
print(w.is_leaf)          # True
print(z.is_leaf)          # False（由 w*x+b 算出）
print(loss_value.is_leaf) # False
```

- **数据与计算记录**：数据存在张量的 `data` 属性，计算记录存在 `grad_fn` 属性。
- **动态图 vs 静态图**：PyTorch 是**动态图**机制——计算过程中逐步搭建计算图，每个 Tensor 都记录 `grad_fn` 以供求导。
- **requires_grad**：设为 `True` 时 PyTorch 追踪该张量参与的所有操作，反向传播时计算梯度。依赖叶子节点的节点 `requires_grad` 默认为 `True`。
- **梯度释放**：非叶子节点的梯度在反向传播后会被释放（除非设 `retain_grad=True`）；叶子节点的梯度会**累积**，所以训练循环里通常要 `optimizer.zero_grad()` 清零。
- **detach()**：把某段计算移出计算图，返回的新变量值相同但**断开梯度**，反向传播不会流经它。

```python
x = torch.ones(2, 2, requires_grad=True)
y = x * x
u = y.detach()      # 断开 y 的梯度
z = u * x
z.sum().backward()  # z 对 x 求导时把 u 当常数
print(x.grad == u)  # tensor([[True, True], [True, True]])
```

# 6.11 机器学习案例：线性回归

造一张带噪声的线性数据，用 PyTorch 拟合出真实的 w、b。用 PyTorch 训练模型一般分 **4 步**：

> [!note] 🔁
> **准备数据 → 构建模型 → 定义损失函数与优化器 → 训练循环**（取批次 → 前向 → 算损失 → 清零梯度 → 反向传播 → 更新参数）

```python
import torch
import matplotlib.pyplot as plt
from torch import nn, optim
from torch.utils.data import TensorDataset, DataLoader

# 1. 准备数据
X = torch.randn(100, 1)
w = torch.tensor([2.5])
b = torch.tensor([5.2])
noise = torch.randn(100, 1) * 0.1
y = w * X + b + noise
dataset = TensorDataset(X, y)
dataloader = DataLoader(dataset, batch_size=10, shuffle=True)

# 2. 构建模型
model = nn.Linear(in_features=1, out_features=1)

# 3. 损失函数与优化器
loss = nn.MSELoss()
optimizer = optim.SGD(model.parameters(), lr=1e-3)

# 4. 训练
loss_list = []
for epoch in range(1000):
    total_loss = 0
    train_num = 0
    for x_train, y_train in dataloader:
        y_pred = model(x_train)             # 前向预测
        loss_value = loss(y_pred, y_train)  # 计算损失
        total_loss += loss_value.item()
        train_num += len(y_train)
        optimizer.zero_grad()               # 梯度清零
        loss_value.backward()               # 反向传播
        optimizer.step()                    # 更新参数
    loss_list.append(total_loss / train_num)

print(model.weight, model.bias)   # 拟合出的 w、b

plt.plot(loss_list)
plt.xlabel("epoch")
plt.ylabel("loss")
plt.show()
```

![线性回归训练损失曲线：loss 随 epoch 快速下降并趋于平稳](../../attachments/1e7bef75-db54-4bb7-ad6d-072a11dee310/deep-learning-48912a0e4a0d.webp)

线性回归训练损失曲线：loss 随 epoch 快速下降并趋于平稳

# 6.12 要点速记

> [!note] 📌
> - **张量 = 多维数组**，是 PyTorch 的核心数据结构，支持 GPU 加速。
> - **带下划线的方法 = 原地操作**（`add_`、`pow_`、`unsqueeze_` …），会改原张量。
> - **Tensor ↔ ndarray**：`numpy()` / `from_numpy()` **共享内存**，`torch.tensor()` 拷贝。
> - **reshape vs view**：都要元素总数不变；`view` 要求内存连续且共享内存。
> - **cat 按已有维度拼**，**stack 按新维度堆**。
> - **autograd 四要素**：`requires_grad=True` 追踪、`backward()` 求导、`.grad` 取梯度、`zero_grad()` 清零。
> - **训练四步**：数据 → 模型 → 损失&优化器 → 训练循环（前向/损失/清零/反向/更新）。

# 6.13 常见问题

### **Q：torch.Tensor 和 torch.tensor 有什么区别？**

`torch.Tensor` 是张量类本身，`torch.Tensor(3, 2, 4)` 按形状创建 **float32** 张量（内容未初始化）；`torch.tensor(data)` 是工厂函数，按给定数据创建。日常按值造张量用 `torch.tensor` 更直观。

### **Q：为什么训练时一定要 [optimizer.zero](http://optimizer.zero)_grad()？**

PyTorch 的叶子节点梯度是**累加**的（每次 backward 会把新梯度加到 `.grad` 上），不清零会越积越多。所以每个 batch 更新前要清零。

### **Q：view() 报错 “view size is not compatible with input tensor's size and stride” 怎么办？**

说明张量内存不连续（如转置后）。先调用 `.contiguous()` 让内存连续，再 `view()`；或直接用 `reshape()`（它会自动处理连续性）。

### **Q：mm() 和 @ / matmul() 的区别？**

`mm()` 只接受严格的二维矩阵；`@`（即 `matmul`）支持高维，按最后两维做矩阵乘法、其余维广播，更通用。