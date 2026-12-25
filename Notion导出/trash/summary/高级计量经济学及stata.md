# 高级计量经济学及stata

## 第十章 工具变量，2SLS与GMM

 工具变量主要是用来解决解释变量与扰动项相关。

当解释变量与扰动项相关时：

工具变量

将内生变量分为两部分，一部分与扰动项相关，一部分与扰动项不相关，选择与扰动项不相关的那一部分得到一致估计。

工具变量需要满足的条件：

1. 相关性：工具变量与内生解释变量相关。
2. 外生性：工具变量与扰动项不相关。

如果工具变量与内生变量的相关性很弱，存在弱工具变量问题，会导致估计量的方差变得很大。

传统工具变量法主要是通过两阶段最小二乘法来实现。

根据是否满足阶条件可分为三种情况： 

1. 不可识别(unidentified):工具变量个数小于内生解释变量个数；
2. 恰好识别(just or exactly identified):工具变量个数等于内生解释变量个数；
3. 过度识别(overidentified):工具变量个数大于内生解释变量个数。

在球形扰动的假定下，由二阶段最小二乘法所提供的的工具变量线性组合是所有线性组合中最渐进有效的。

1. 第一阶段（分离出内生变量的外生部分）
2. 第二阶段（使用此外生部分进行回归）

### 对工具变量的检验

不可识别检验

使用工具变量法的前提之一是秩条件成立，即rank[E(zx)]=K(满列秩)，如果矩阵E(zx)的列秩小于K,则不可识别。因此需要进行不可识别检验。
在扰动项为id的假设下（这要求不存在异方差），可以使用“Anderson LM统计量“，如果不作iid假设，则应使用“Kleibergen-Paap rk LM统计量。
秩条件成立的直观意义是工具变量与解释变量相关。

弱工具变量检验

如果z与x仅仅微弱地相关，会导致估计量的方差变大。
由于z中仅仅包含很少与x有关的信息，当利用这些信息估计时就不准确。

具体方法主要有四种：

偏$R^2$
最小特征值统计量(minimum eigenvalue statistic)
扰动项iid时，Cragg-Donald Wald F统计量
不作iid假设时，Kleibergen-Paap Wald rk F统计量

解决弱工具变量的方法：

寻找更强的工具变量
使用对弱工具变量更不敏感的“有限信息最大似然估计法”(Limited Information Maximum Likelihood Estimation,简记LIML,参见第24章)：在大样本下，LML与2SLS是渐近等价的，但在存在弱工具变量的情况下，LIML的小样本性质可能优于2SLS。
如果有较多工具变量，可舍弃弱工具变量。在选择舍弃哪个工具变量时，可以进行“冗余检验”(redundancy test)。冗余工具变量(redundant instruments)的含义是，使用这些工具变量不会提高估计量的渐近效率(asymptotic efficiency)。

过度识别检验

在恰好识别的情况下，目前公认无法检验工具变量的外生性，即工具变量与扰动项不相关。
过度识别检验的大前提是：有效工具变量至少与内生解释变量一样多。
直观思想：检验由不同工具变量组合而成的IV估计量是否收敛到同一值。

对解释变量内生性的检验

传统豪斯曼检验：

H0:所有解释变量均为外生变量。

如果存在异方差，传统豪斯曼检验失效

解决方法：

自助法
杜宾-吴-豪斯曼检验”(Durbin-Wu-Hausman Test) DWH

在球型扰动项的假定下，2SLS是最有效率的。但如果扰动项存在异方差或自相关，则存在更有效的方法，即“广义矩估计”(Generalized Method of Moments,简记GMM)。

只有在过度识别的情况下，才有必要使用GMM。

GMM的过度识别检验

检验部分工具变量的正交性

存在自相关时使用GMM

```sql
sum 查看数据的统计特征
pwcorr iq s,sig 考察智商与受教育年限的相关关系
reg lw s expr tenure rns smsa,r 使用稳健标准误进行回归
reg lw s iq expr tenure rns smsa,r 引入智商(q)作为“能力”的代理变量，再进行OLS回归。
ivregress 2sls lw s expr tenure rns smsa (iq =med kww mrt age),r
由于用iq来度量能力存在“测量误差”，故iq是内生变量，考虑使用变量(med,kww, mrt,age)
作为iq的工具变量，进行2SLS回归，并使用稳健标准误。
观察发现回归系数不可信，为此，进行过度识别检验，考察是否所有工具变量均外生，
即与扰动项不相关
estat overid 过度识别检验，拒绝原假设，找不满足外生性的变量，准备用c统计量检验外生性
ssc install ranktest
ivreg2 lw s expr tenure rns smsa (iq=med kww mrt age),r orthog (mrt age)
命令“ivreg2”的默认估计量为2SLS(如果加上选择项“gmm2 s robust”,则为两步最优GMM估计量)，
选择项“r”表示异方差稳健的标准误，选择项“orthog(mrt age)”表示检验(mrt,age)是否满足外生性
（正交性）。结果是强烈拒绝(mrt,age)满足外生性的原假设。
ivregress 2sls lw s expr tenure rns smsa (iq=med kww),r first
考虑仅使用变量(med,kww)作为ig的工具变量，再次进行2SLS回归，同时显示第一阶段的回归结果。
estat overid 再次进行过度识别检验
estat firststage,all forcenonrobust 检验工具变量（med，kww）与内生变量（iq）的相关性
ivregress liml lw s expr tenure rns smsa (iq=med kww),r 
对弱工具变量使用更不敏感的有限信息最大似然法（LIML）
ivreg2 lw s expr tenure rns smsa (iq=med kww),r redundant(kww)
对工具变量kww进行冗余检验
ivreg2 lw s expr tenure rns smsa (iq =med kww) 扰动项iid可以去掉robust
qui reg lw iq s expr tenure rns smsa
estimates store ols
qui ivregress 2sls lw s expr tenure rns smsa (iq=med kww)
estimates store iv
hausman iv ols,constant sigmamore
使用工具变量法的前提是存在内生解释变量。为此须进行豪斯曼检验，
其原假设为“所有解释变量均为外生”，即不存在内生变量。
（传统的豪斯曼检验是建立在同方差前提下，因此没有使用稳健标准误r）
estat endogenous 异方差稳健的DWH检验
ivreg2 lw s expr tenure rns smsa (iq=med kww),r endog(iq)
稳健的内生性检验
ivregress gmm lw s expr tenure rns smsa (iq=med kww)
存在异方差时用GMM估计
estat overid 过度识别检验
ivregress gmm lw s expr tenure rns smsa (iq =med kww),igmm
ssc install estout
```