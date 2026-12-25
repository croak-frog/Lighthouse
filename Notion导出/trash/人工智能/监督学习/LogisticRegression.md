# LogisticRegression

# 逻辑回归与**二项分布**和**伯努利分布**

逻辑回归与**二项分布**和**伯努利分布**关系密切，它们之间的联系主要体现在**概率建模**和**最大似然估计**上。逻辑回归的基础是利用二项分布或伯努利分布建模二分类问题中的概率。

### 1. 伯努利分布与逻辑回归的关系

### 1.1 **伯努利分布的定义**

- **伯努利分布（Bernoulli Distribution）** 是描述**单次试验**中结果的分布，取值为0或1，用于描述单个二分类变量的分布。
- 如果一个随机变量  Y  服从伯努利分布，则其概率质量函数（PMF）为：
    
    
    $P(Y = y) = p^y \cdot (1 - p)^{1-y}, \quad y \in \{0, 1\}$
    
    其中：
    
    - p  是成功的概率（即  Y = 1  的概率）。
    - 1 - p  是失败的概率（即  Y = 0  的概率）。

### 1.2 **逻辑回归中伯努利分布的应用**

- 逻辑回归的核心任务是估计样本属于正类（即1类）的概率  p ，用来建模**单个样本的分类结果**。
- 在逻辑回归中，对于每个样本  i ，假设标签  $y_i$  是一个**伯努利随机变量**，其成功概率由逻辑回归模型的Sigmoid函数预测得到：
    
    
    $p_i = \sigma(z_i) = \frac{1}{1 + e^{-z_i}}$
    
    其中：
    
    - $z_i$  是线性模型对样本  i  的输出： $z_i = \beta_0 + \beta_1 x_{i1} + \cdots + \beta_n x_{in}$ 。
    - $p_i$  是样本  i  属于正类的概率。

### 1.3 **伯努利分布的似然函数**

- 对于单个样本，逻辑回归的对数似然函数基于伯努利分布，定义为：
    
    
    $\log L(\beta) = y_i \log(p_i) + (1 - y_i) \log(1 - p_i)$
    
- **解释**：在逻辑回归中，每个样本的标签  $y_i$  被视为服从伯努利分布，其成功概率为模型预测的  p_i 。通过最大化伯努利分布的对数似然函数，可以找到最优的逻辑回归参数  $\beta$ 。

### 2. 二项分布与逻辑回归的关系

### 2.1 **二项分布的定义**

- **二项分布（Binomial Distribution）** 是描述**多次独立试验**中成功次数的分布，它是伯努利分布在多次试验情况下的推广。
- 如果一个随机变量  Y  服从二项分布，则其概率质量函数为：
    
    
    $P(Y = k) = \binom{n}{k} p^k (1-p)^{n-k}, \quad k \in \{0, 1, \ldots, n\}$
    
    其中：
    
    - n  是试验次数。
    - k  是成功的次数。
    - p  是单次试验成功的概率。

### 2.2 **逻辑回归与二项分布的联系**

- **逻辑回归可以看作是多次伯努利试验的情况**，即对多个样本的二分类结果建模。逻辑回归中，多个样本的标签  $y_1, y_2, \ldots, y_n$  可以看作是**独立的伯努利试验**。
- 当我们有多个独立样本时，整个数据集上的标签分布可以视为**服从二项分布**，每个样本的成功概率由逻辑回归模型给出。

### 2.3 **二项分布的似然函数**

- 在逻辑回归的最大似然估计中，我们实际上是在最大化**多个独立样本的联合似然函数**，它对应于二项分布的似然函数。
- 对于  m  个样本的二项分布，对数似然函数为：
    
    
    $\log L(\beta) = \sum_{i=1}^m \left[ y_i \log(p_i) + (1 - y_i) \log(1 - p_i) \right]$
    
    - 其中，每个  $y_i$  是一个独立的伯努利随机变量，服从成功概率为  $p_i$  的伯努利分布。
    - 当考虑整个数据集的联合分布时，可以看作是二项分布的建模。

### 3. 总结：逻辑回归与二项分布、伯努利分布的关系

- **伯努利分布**：逻辑回归中，每个样本的标签（0或1）被视为服从伯努利分布，其成功概率由逻辑回归模型的输出  p  给出。
- **二项分布**：在多个独立样本的情况下，逻辑回归对整个数据集的建模可以看作是对二项分布的建模，其中每次试验的成功概率由逻辑回归的输出给定。
- **最大似然估计**：逻辑回归的参数估计基于最大似然估计，通过最大化伯努利分布或二项分布的似然函数来找到最优参数。

逻辑回归的推导本质上是在**伯努利分布的单次试验**基础上，通过对多次试验的**二项分布**进行建模和优化，从而得出一组能够表征数据类别概率的模型参数。

重点：

1：在纸上自行推导一遍逻辑回归的损失函数和其导函数

$伯努利分布+指数族函数——sigmoid函数$

$MLE—J(\theta)—梯度$

2：编写代码，实现梯度下降的方式，求解逻辑回归二分类模型

```python
import numpy as np 
import matplotlib.pyplot as plt 
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

X,y = make_classification(n_samples=1000,n_features=2,
                          n_informative=2,n_redundant=0, 
                          random_state=42)
y=y.reshape(-1,1)

X = (X-np.mean(X,axis=0))/np.std(X,axis=0)

X=np.hstack((np.ones((X.shape[0],1)),X))

X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,
                                               random_state=42)
weights = np.zeros((X_train.shape[1],1))
learning_rate = 0.01
iterations = 1000

def sigmoid(z):
    return 1/(1+np.exp(-z))

for i in range(iterations):
    z=np.dot(X_train,weights)
    predictions = sigmoid(z)
    error=predictions-y_train
    gradient=np.dot(X_train.T,error)/X_train.shape[0]
    weights -= learning_rate*gradient

z_test=np.dot(X_test,weights)
y_pred=sigmoid(z_test)
y_pred=np.where(y_pred>=0.5,1,0)

accuracy=accuracy_score(y_test,y_pred)
print(f'Accuracy: {accuracy * 100:.2f}%')

plt.scatter(X_test[:,1],X_test[:,2],c=y_test.ravel(),cmap='viridis')
x_boundary=np.linspace(X_test[:,1].min(),X_test[:,1].max(),100)
y_boundary=-(weights[0]+weights[1]*x_boundary)/weights[2]

plt.plot(x_boundary,y_boundary,'r-')
plt.show()
```

3：编写代码，调用 scikit-learn 模块中的逻辑回归，求解多分类模型

```python
import numpy as np
from sklearn import datasets
from sklearn.linear_model import LogisticRegression

iris = datasets.load_iris()
print(list(iris.keys()))
print(iris['DESCR'])
print(iris['feature_names'])

X = iris['data'][:, 3:]
print(X)

print(iris['target'])
# y = (iris['target'] == 2).astype(np.int)
y = iris['target']
print(y)

multi_classifier = LogisticRegression(solver='sag', max_iter=1000, multi_class='multinomial')
multi_classifier.fit(X, y)

X_new = np.linspace(0, 3, 1000).reshape(-1, 1)
print(X_new)
y_proba = multi_classifier.predict_proba(X_new)
print(y_proba)
y_hat = multi_classifier.predict(X_new)
print(y_hat)

```

4：将课程中绘制逻辑回归损失函数代码，至少敲一遍

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from sklearn.preprocessing import scale

data = load_breast_cancer()
X, y = scale(data['data'][:, :2]), data['target']
# 求出两个维度对应的数据在逻辑回归算法下的最优解
lr = LogisticRegression(fit_intercept=False)
lr.fit(X, y)
# 分别把两个维度所对应的参数W1和W2取出来
theta1 = lr.coef_[0, 0]
theta2 = lr.coef_[0, 1]
print(theta1, theta2)

# 已知W1和W2的情况下，传进来数据的X，返回数据的y_predict
def p_theta_function(features, w1, w2):
    z = w1*features[0] + w2*features[1]
    return 1 / (1 + np.exp(-z))

# 传入一份已知数据的X，y，如果已知W1和W2的情况下，计算对应这份数据的Loss损失
def loss_function(samples_features, samples_labels, w1, w2):
    result = 0
    # 遍历数据集中的每一条样本，并且计算每条样本的损失，加到result身上得到整体的数据集损失
    for features, label in zip(samples_features, samples_labels):
        # 这是计算一条样本的y_predict
        p_result = p_theta_function(features, w1, w2)
        loss_result = -1*label*np.log(p_result)-(1-label)*np.log(1-p_result)
        result += loss_result
    return result

theta1_space = np.linspace(theta1-0.6, theta1+0.6, 50)
theta2_space = np.linspace(theta2-0.6, theta2+0.6, 50)

result1_ = np.array([loss_function(X, y, i, theta2) for i in theta1_space])
result2_ = np.array([loss_function(X, y, theta1, i) for i in theta2_space])

fig1 = plt.figure(figsize=(8, 6))
plt.subplot(2, 2, 1)
plt.plot(theta1_space, result1_)

plt.subplot(2, 2, 2)
plt.plot(theta2_space, result2_)

plt.subplot(2, 2, 3)
theta1_grid, theta2_grid = np.meshgrid(theta1_space, theta2_space)
loss_grid = loss_function(X, y, theta1_grid, theta2_grid)
plt.contour(theta1_grid, theta2_grid, loss_grid)

plt.subplot(2, 2, 4)
plt.contour(theta1_grid, theta2_grid, loss_grid, 30)

fig2 = plt.figure()
ax = fig2.add_subplot(111, projection='3d')
ax.plot_surface(theta1_grid, theta2_grid, loss_grid)

plt.show()

```

[[Notion导出/trash/人工智能/监督学习/LogisticRegression/面试题|面试题]]