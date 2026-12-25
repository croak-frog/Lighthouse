# DATA Analysis

卡方检验是用来看分类变量之间有没有相关性。

# 数据分析面试题

## 1 数理统计

### 1.1T检验和ANOVA都是用来看样本之间均值是否相等，但是两者又有什么区别呢？

![Untitled](../../attachments/d1c89896-6638-4f22-b706-64c38ede009c/Untitled.png)

[]()

卡方检验、方差分析以及T检验的核心区别在于：数据类型不一样。

方差分析和T检验的区别在于，对于T检验的X来讲，其只能为2个类别比如男和女。如果x为3个类别比如本科以下，本科，本科以上；此时只能使用方差分析。

方差分析
从理论上讲，方差分析有两个前提条件，一是因变量Y需要满足正态性要求，二是满足方差齐检验。
方差不齐时可使用‘非参数检验’，同时还可使用welch 方差，或者Brown-Forsythe方差，非参数检验是避开方差齐问题。

![Untitled](../../attachments/a8c3fee1-9fb4-4c59-855e-7231b5aa917f/Untitled.png)

### 1.1.1 差异分析方法汇总

[]()

T检验

t检验（t test）又称学生t检验（Student t-test）可以说是统计推断中非常常见的一种检验方法，用于统计量服从正态分布，但方差未知的情况。

中心极限定理：当样本量N逐渐趋于无穷大时，N个抽样样本的均值的频数逐渐趋于正态分布。

常用用途：

1.单样本均值检验

用于检验总体方差未知、正态分布或近似正态的单样本的均值是否与已知的总体均值相等。

![Untitled](../../attachments/b3a234c2-f9ed-4520-8f82-1b6676a5227b/Untitled.png)

检验原理

H0：样本均值与总体均值相等。

H1：样本均值与总体均值不等。

在$H_0$成立的条件下，$\bar X-\mu=0$，若上述统计量的值偏离0“太多”，是小概率事件，在一次抽样中几乎不可能发生，其发生的概率即为p值。给定显著性水平α（如0.05），根据研究的问题确定是双侧检验（two-side test）还是单侧检验（one-side test），若为双侧检验，则查t界值表中自由度为n−1，双侧α，得到临界值$t_{\frac{\alpha}{2},n-1}$；若为单侧检验，则查t界值表中自由度为n−1，双侧α，得到临界值$t_{\alpha,n-1}$。

对于**要检验样本均值是否等于总体均值的双侧检验**，若根据样本数据算出来的t统计量的绝对值$\left|\frac{\sqrt n(\bar X-\mu)}{s}\right|>t_{\frac{\alpha}{2},n-1}$，则拒绝原假设，认为样本均值与总体均值不等，否则不拒绝原假设。

对于**要检验样本均值是否比总体均值大的单侧检验**，若根据样本数据算出来的t统计量 $\frac{\sqrt n(\bar X-\mu)}{s}<t_{{\alpha},n-1}$，则拒绝原假设，认为样本均值不大于总体均值，否则不拒绝原假设。

对于**要检验样本均值是否比总体均值小的单侧检验**，若根据样本数据算出来的tt统计量$\frac{\sqrt n(\bar X-\mu)}{s}>t_{{\alpha},n-1}$，则拒绝原假设，认为样本均值不小于总体均值，否则不拒绝原假设。

2.两样本独立均值检验

检验两独立、服从正态分布的样本均值是否相等。

记两总体分别为$X_1\sim N(\mu_1,\sigma_1^2),X_2\sim N(\mu_2,\sigma_2^2)$，样本均值、样本标准差：

![Untitled](../../attachments/030cfe7b-3f41-4af2-a211-6b9541c9158b/Untitled.png)

根据总体方差是否相等可以分为两类

2.1总体方差相等且未知，样本方差满足$\frac{1}{2}<\frac{s_1^2}{s_2^2}<2$

记总体方差为$\sigma^2=\sigma_1^2=\sigma_2^2$

跟之前的思路类似，要检验两总体均值是否相等，先给出样本均值的差的分布，根据假设易得:

![Untitled](../../attachments/804af3c6-e177-4519-8066-509996303b5e/Untitled.png)

两样本的**合并标准差**（pooled standard deviation），可以证明它的方差，即两样本的合并方差是总体方差$\sigma^2$的无偏估计（unbiased estimator），证明见文末**附录1**。

同样地，在$H_0$成立的条件下，$\mu_1-\mu_2=0$。根据研究的问题确定是双侧检验（two-side test）还是单侧检验（one-side test），若为双侧检验，则查t界值表中自由度为$n-1$，双侧$\alpha$，得到临界值$t_{\frac{\alpha}{2},n-1}$；若为单侧检验，则查t界值表中自由度为$n-1$，双侧$\alpha$，得到临界值$t_{\alpha,n-1}$。

**检验原理**

1. 对于**要检验两总体均值是否相等的双侧检验**，若根据样本数据算出来的t统计量的绝对值$\left|\frac{\bar X_1-\bar X_2}{s_p\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}\right|>t_{\frac{\alpha}{2},n-1}$，则拒绝原假设，认为样本均值与总体均值不等，否则不拒绝原假设。
2. 对于**要检验总体均值**$\bar X_1>\bar X_2$**单侧检验**，若根据样本数据算出来的t统计量$\left|\frac{\bar X_1-\bar X_2}{s_p\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}\right|>t_{{\alpha},n-1}$，则拒绝原假设，认为总体均值$\bar X_1>\bar X_2$，否则不拒绝原假设。
3. 对于**要检验总体均值**$\bar X_1<\bar X_2$**单侧检验**，若根据样本数据算出来的t统计量 $\left|\frac{\bar X_1-\bar X_2}{s_p\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}\right|>t_{{\alpha},n-1}$，则拒绝原假设，认为总体均值$\bar X_1<\bar X_2$，否则不拒绝原假设。

**2.2总体方差不等且未知（或者对它们一无所知），满足$s_1^2>2s_2^2$或$s_2^2>2s_1^2$**

在这种情况（来自正态总体的两独立样本，无法假定它们方差相等）下，如何进行[区间估计](https://www.zhihu.com/search?q=%E5%8C%BA%E9%97%B4%E4%BC%B0%E8%AE%A1&search_source=Entity&hybrid_search_source=Entity&hybrid_search_extra=%7B%22sourceType%22%3A%22article%22%2C%22sourceId%22%3A%22138711532%22%7D)和假设检验的这个问题是由[Walter Behrens](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Walter_Behrens_%28statistician%29) and [Ronald Fisher](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Ronald_Fisher)提出来的，故称为[Behrens–Fisher problem](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Behrens%25E2%2580%2593Fisher_problem)。对于这个问题的研究，Behrens和Fisher给出了他们的估计[Behrens_and_Fisher_approach](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Behrens%25E2%2580%2593Fisher_problem%23Behrens_and_Fisher_approach)，而现在最常用的是[Welch's_approximate_t_solution](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Behrens%25E2%2580%2593Fisher_problem%23Welch%27s_approximate_t_solution)，它是[Satterthwaite_equation](https://link.zhihu.com/?target=https%3A//en.wikipedia.org/wiki/Welch%25E2%2580%2593Satterthwaite_equation)的解。

回到我们的问题。这里要引入Welch's t test，又名Welch's unequal variances *t*-test、unequal variances *t*-test（不等方差t检验)

在总体方差不等的情况下，2.1中t统计量的分母已不是总体方差的无偏估计，已不再适用，需重新构造一个t统计量，这里需要利用**Satterthwaite近似法**。

取统计量：

![Untitled](../../attachments/2c0ae59c-d292-4d3e-bf61-eaa72726f23b/Untitled.png)

它的自由度：

![Untitled](../../attachments/0bf2eb40-6daa-48bc-a0f4-81032aa1eb8f/Untitled.png)

[]()

[]()

[]()

[]()

[]()

[]()

[]()

其中$\nu_1=n_1-1,\nu_2=n_2-1$分别是$X_1,X_2$的自由度，当$n_1,n_2>5$时，近似t分布的效果比较好。

同样地，根据研究的问题确定是双侧检验（two-side test）还是单侧检验（one-side test），若为双侧检验，则查tt界值表中自由度为$\nu$，双侧$\alpha$，得到临界值$t_{\frac{\alpha}{2},\nu}$；若为单侧检验，则查t界值表中自由度为$\nu$，单侧$\alpha$，得到临界值$t_{\alpha,\nu}$。

检验原理同2.1

**3.配对样本均值检验**

这种情况常常出现在生物医学研究中，常见的情形有：

1. 配对的受试对象分别接受不同的处理（如将小白鼠配对为两组，分别接受不同的处理，检验处理结果的差异）
2. 同一受试对象的两个部分接受不同的处理（如对于一批血清样本，将其分为两个部分，利用不同的方法接受某种化合物的检验，检验结果的差异）
3. 同一受试对象的自身前后对照（如检验癌症患者术前、术后的某种指标的差异）

既然是配对设计，不妨设$n=n_1=n_2$；方差相等，有$\sigma^2=\sigma_1^2=\sigma_2^2$。取要检验的指标的差值$d_i=X_{1i}-X_{2i}$，计算d_i的样本标准差$s_d=\sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(d_i-\bar d)^2}$。要检验配对样本均数的差是否为0，即检验$d_i$的均值是否为0，这样就转化为了“1.单样本t检验”，由于正态性和方差相等的假定，差值的均值（以大写字母表示随机变量，小写字母表示样本取值）：

![Untitled](../../attachments/66f4523c-d94e-4906-bb41-c51bd3b81b16/Untitled.png)

![Untitled](../../attachments/18382f86-eb0e-4bef-9f1e-8faba3ea688e/Untitled.png)

## **4.回归系数的显著性检验**

目的：检验回归模型的回归系数是否等于给定的值，一般取为0，此时检验的意义是检验该回归系数对应的解释变量对被解释变量是否有显著影响（因为若接受取值为0的假设，则该解释变量的项对被解释变量没有作用了）。

![Untitled](../../attachments/5ea11836-c0f0-4671-b47e-bde6043c9ee8/Untitled.png)

anova方差分析

方差分析是一种分析调查或试验结果是否有差异的统计分析方法，也就是检验各组别间是否有差异。

**方差分析是通过检验各个总体均值是否相等来判断分类型自变量对数值型自变量是否有显著影响。**

方差分析按照自变量个数的不同，可以分为单因素方差分析、双因素方差分析、以及多因素方差分析。

方差分析的类型：

单因素方差分析，可以比较一个自变量（比如品牌）；而双因素方差可以比较两个自变量（品牌和销售地区）；多因素方差可比较三个及以上的自变量。

其实方差分析是通过对数据误差来源的分析来判断不同总体的均值是否相等从而来分析自变量是否对因变量有显著影响。

误差主要有两个来源：

一是组内误差(SSE)sum of squares for error
二是组间误差(SSA)sum of squares for factor A。

SST刻画全部数据的波动程度，SSE刻画组内数据的波动程度，SSA刻画不同组均值的差异引起的波动程度。
组内误差就是由于随机因素造成的组内随机误差，组间误差就是不同水平之间的误差，这种误差可能是由于随机性导致的也可能是由于本身的系统性误差导致的，误差是用平方和来表示的。总的误差为SST，有SST=SSE+SSA，也就是说，如果不同水平之间没有差异，那么组间误差就应该近似等于组内误差，比值就会接近1，而如果本身存在差异那说明还存在系统误差，这样比值就会>1，比值越大说明水平之间的差异越大，这样说明自变量确实对因变量有影响。

基本假定（适用前提）：

- 每个总体应该服从正态分布
- 各个总体的方差必须相同
- 观测值是独立的

### **1.2 说一个简单的场景，问用什么统计检验方法可以比较两个样本的均值是不是不同**

t检验，两样本的t检验可以检验两样本之间所代表的的总体均值是否相等。

### **1.3 有什么统计检验方法**

方差分析，t检验，卡方检验。

### **1.4 假设检验流程描述**