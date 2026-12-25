# stata

# 1.多元回归分析

## 1.1多元线性回归分析

基本模型：

 $y=\alpha+\beta_1x_1+\beta_2x_2+\beta_3x_3+...+\mu$
基本假定：

线性假定—模型设定
独立性（$\mu$）——自相关检验
正态性（$\mu$）——正态性检验
同方差性（$\mu$）——异方差检验
自变量之间相互独立——多重共线性检验

多元线性模型：
$y=\alpha+\beta_1x_1+\beta_2x_2+\gamma_1z_1+\gamma_2z_2+...+\mu$
z为控制变量
关于控制变量的说明：

1. 与因变量有关，可能对因变量产生影响。
2. 与自变量不相关，否则产生多重共线性。
3. 用只含控制变量的模型作为依据，判断自变量的解释能力。
4. 显著与否，不是重点关注对象。

```sql
use "/Users/jess/Downloads/stata/1.1.dta"
use https://stats.idre.ucla.edu/stat/stata/webbooks/reg/elemapi2
绘制散点图
scatter api00 enroll
加上拟合曲线画散点图
twoway (scatter api00 enroll) (lfit api00 enroll)
计算相关系数（样本量377）
corr api00 growth meals ell mobility acs_46 avg_ed
成对相关系数的显著性（样本量）能够在一定程度上利用样本信息
pwcorr api00 growth meals ell mobility acs_46 avg_ed,obs sig
大部分相关系数显著——做回归分析
reg api00 growth meals ell mobility acs_46 avg_ed--考虑量纲的问题
标准化系数回归
reg api00 growth meals ell mobility acs_46 avg_ed,beta——每变化一个标准差
列出系数
listcoef
search listcoef
listcoef
检验变量的正态性
hist enroll
hist enroll,normal
kdensity enroll,normal
swilk enroll——定量检验变量正态性
iqr enroll
查看变换形式
ladder enroll——定量
gladder enroll——定性
检验残差的正态性
reg api00 growth meals ell mobility acs_46 avg_ed
predict r（命名残差）,r
kdensity r,normal
swilk r
异方差检验
imtest
hettest
多重共线性检验
vif
检验残差的自相关性
reg api00 acs_k3 acs_46 full enroll
rvfplot——绘制残差和拟合值的图
avplots——绘制每个自变量和因变量的图
lvr2plot——绘制杠杆残差平方图
稳健回归分析
reg api00 acs_k3 acs_46 full enroll,r
reg api00 acs_k3 acs_46 full enroll,cluster(dnum)
rreg api00 acs_k3 acs_46 full enroll,gen(wt)——加权回归
qreg api00 acs_k3 acs_46 full enroll——分位数回归
qreg api00 acs_k3 acs_46 full enroll,nolog
```

解决异方差的办法：FWLS和异方差稳健标准误
解决自相关的办法：OLS+异方差自相关稳健标准误、OLS+聚类稳健标准误、FGLS

### 1.2多项式回归分析

多项式回归起源于个体—环境匹配研究（P—E）
行为交互理论表明：个体或团队态度、行为等变化的原因不能简单归因于个体或环境的因素，而应当归因于二者相互作用共同产生的效应。
P—E研究的测量，主要有两种：

直接匹配测量。要求被试直接判断个体与环境的匹配程度。其优点在于操作简单，但它不能考察个体或环境的独立效应。
间接匹配测量。要求被试分别评价个体和环境的特征，然后再对二者进行比较。常用的计算指标：差异分数。缺陷是：当使用差异分数，两个测量指标同时大或同时小时，可能会得到相同的差异分数值，而实际上测量指标本身的高、低对结果变量通常具有不同的效应。

多项式回归法：

![Untitled](../../attachments/96b981c2-aed6-4d29-8585-fba6465b363a/Untitled.png)

![Untitled](../../attachments/623d9f8d-369e-4d55-9d81-405e9354ad5b/Untitled.png)

![Untitled](../../attachments/c309e426-c65f-4971-820f-a8f16afdf51f/Untitled.png)

模型构建：根据是否包含需要比较、存在共变、存在交互作用的变量，来判断是否使用多项式回归。基本模型如上，需要写明每个变量的含义。

【常见假设】

使用基本模型予以说明： 
H1:x和y一致性越高，Z取值越大。
该假设成立的条件：①不一致性线(y=-x)上，曲率(a4)为负且显著； ②第一主轴没有偏离一致性线(y=x)。
H2:在一致性情况下，与双低相比，双高对Z的影响更大。
该假设成立的条件：①一致性线(y=x)上，斜率(-b1/b2)为正且显著；②一致性线(y=x)上，曲率(a2)不显著。
H3:在不一致性情况下，与“低y高x”相比，“高y低x”时Z取值下降的更快。
在不一致性线上，Z的下降速率取决于各点的斜率（注：这和我们上文之前提到的斜率不一样)，所以为了求得斜率表达式，我们要对不一致性线求导，结果为斜率=a3+2a4x,所以斜率为0时，拐点的横坐标=-a3/2a4。若要满足我们的假设，拐点应该小于0，这样在正半轴下降速率会高于负半轴； 若假设相反，则拐点横坐标需大于0。
因此，该假设成立需要满足的条件：侧偏移量-a3/2a4取值为负。

[组织双元性学习与企业竞争优...基于多项式回归与响应面分析_齐昕.pdf](../../attachments/b3ebc64d-759e-4159-a552-0eb7dd4caf49/%E7%BB%84%E7%BB%87%E5%8F%8C%E5%85%83%E6%80%A7%E5%AD%A6%E4%B9%A0%E4%B8%8E%E4%BC%81%E4%B8%9A%E7%AB%9E%E4%BA%89%E4%BC%98%20%E5%9F%BA%E4%BA%8E%E5%A4%9A%E9%A1%B9%E5%BC%8F%E5%9B%9E%E5%BD%92%E4%B8%8E%E5%93%8D%E5%BA%94%E9%9D%A2%E5%88%86%E6%9E%90-%E9%BD%90%E6%98%95.pdf)

### 1.3中介作用与调节作用

`use https://stats.idre.ucla.edu/stat/stata/dae/logit.dta, clear`

**`*use http://fmwww.bc.edu/ec-p/data/wooldridge/crime1*`**

![Untitled](../../attachments/1a952034-87b6-4e64-87c5-c76a54d8a7dc/Untitled.png)

![Untitled](../../attachments/be1b3673-590a-4d97-ba0a-82a9b4bd7529/Untitled.png)

# 2.时间序列数据分析

## 2.1自相关分析

如果$i\neq j$，使得$E(\varepsilon_i\varepsilon_j|x)\neq0$，即误差项的协方差矩阵的非主对角元素不全为0，则称存在自相关。

自相关的危害：

1. t检验失效
2. F检验失效
3. OLS估计失效

自相关存在的情况：

1. 时间序列数据中的自相关，很常见
2. 截面数据中的自相关，不常见
3. 对数据的人为处理导致的自相关
4. 设定误差导致的自相关

自相关的处理：

1. 使用OLS+异方差自相关稳健标准误
2. 使用OLS+聚类稳健标准误
3. 使用可行广义最小二乘法（FGLS）
4. 修改模型设定

检验自相关的stata命令及选项

1. 图形检验
scatter x L.x     ac x        pac x
2. BG检验
estat bgodfrey,lags(p)   回归之后进行
3. Ljung—Box Q检验    
wntestq x,lags(p)
4. DW检验    回归之后进行（比较复杂）
回归分析后，使用命令‘estat dwatson’显示DW统计量

处理自相关的stata命令及选项：

1. 稳健标准误
newey y x1 x2 x3,lag(p)
HAC(异方差自相关)    稳健标准误必须指定滞后阶数 $p=n^{1/4}$
reg y x1 x2 x3,cluster(state) 假设以state聚类
2. 可行广义最小二乘法（FGLS）
prais y x1 x2 x3   （默认使用PW估计）
prais y x1 x2 x3,corc    （使用CO估计法）

```sql
tsset year
设置时间序列
scatter fylltemp L.fylltemp
corrgram fylltemp,lags(10)
ac fylltemp,lags(10)
pac fylltemp,lags(10)
pac fylltemp,lags(10) ylint(0) ciopts(bstyle(outline))
wntestq fylltemp,lags(10)
分析fylltemp的自相关性
xcorr wNAO fylltemp
xcorr wNAD fylltemp if year>=1970 & year<=1990,lags(7) table
绘制交叉相关图
reg fylltemp wNAO nuuktemp fyllsal
进行回归分析
estat bgodfrey,lags(7)
estat dwatson
进行自相关检验
newey fylltemp wNAO nuuktemp fyllsal,lag(10)
newey fylltemp wNAO nuuktemp fyllsal if year>=1970 & year<=1990,lag(10)
使用HAC标准误进行稳健回归分析
prais fylltemp wNAO nuuktemp fyllsal,nolog
使用FGLS进行分析
prais fylltemp wNAO nuuktemp fyllsal,nolog rhotype(dw)
基于DW值计算rho
prais fylltemp wNAO nuuktemp fyllsal,nolog rhotype(negar)
基于调整后的dw值计算rho
prais fylltemp wNAO nuuktemp fyllsal,nolog rhotype(theil)
基于调整后的自相关系数计算rho
```

```sql
以陈强老师高级计量经济学一书中案例(icecream.dta)为例：
use "/Users/zhangyiqun/Downloads/datasets_2e/icecream.dta"
tsset time
graph twoway connect consumption temp100 time,msymbol (circle) msymbol(triangle)
画出consumption、temp100和time的图并观察发现冰淇淋消费量与温度正相关。
reg consumption temp price income
price 和 cons不显著，由于是时间序列数据，怀疑扰动项存在自相关。
predict e1,res
g e2 =L.e1
twoway (scatter e1 e2)(lfit e1 e2)
画出残差与残差滞后的散点图
ac e1
pac e1
画出自相关和偏相关的图进行分析
estat bgodfrey
wntestq e1
estat dwatson
自相关检验
newey consumption temp price income,lag(3)
newey consumption temp price income,lag(6)
异方差自相关稳健标准误
prais consumption temp price income,corc
prais consumption temp price income,nolog
FGLS
reg consumption temp L.temp price income
添加滞后项进行回归，分析时间效应的影响
estat dwatson
estat bgodfrey
自相关检验
```

### 2.2ARMA模型

时间序列中的自相关集成移动平均模型的矩阵形势为：

$y_t=X_t\beta+\mu_t$

$\mu_t=\alpha\mu_{t-1}+\beta\epsilon_{t-1}+\epsilon_t$r

如果时间序列y的均值和方差不随时间的变化而变化，且$y_t$与$y_{t-u}$的协方差仅依赖于滞后期$u$与不依赖于$t$，那么时间序列$y$被称为“稳定的”。ARMA模型假定时间序列是稳定的，或者可以通过适当的变换变为稳定的。

使用ARMA模型进行分析的步骤：

第一，对变量的稳定性进行检验，若变量具有稳定性，进行第二步，否则，不能使用ARMA模型进行分析。

第二，做出变量的自相关图。

第三，根据变量的自相关图，选择合适的模型。

第四，使用选定的模型对变量进行分析，并检查系数是否显著。若有的系数不显著，所选择的模型可能存在问题；若所有系数都显著，进行第五步。

第五，检验残差是否具有自相关性。若残差具有自相关性，则所选择的模型存在问题；若残差不具有自相关性，则所选择的模型是适合的，根据模型得出的结论可以使用。

对于一个稳定的时间序列，自相关图可以帮助我们选择适当的ARIMA模型，选择规则如下：

- 模型AR$(p)$：一个p阶自相关序列的自相关关系随着滞后期增加而逐渐减小，偏自相关关系在滞后期p之后消失。
- 模型MA$(q)$：一个q阶移动平均序列的自相关关系在滞后期q之后消失，偏自相关关系随着滞后期的增加而逐渐减小。
- 模型ARMA$(p,q)$：一个自相关移动平均混合序列的自相关关系与偏相关关系都随着滞后期的增加而逐渐减小。

arima y，arima(1,0,1)。y表示因变量，因变量是自身滞后变量与干扰项的函数。括号中的第一个‘1’表示第一个自变量为因变量的一阶滞后变量，即$y_{t-1}$，括号中的‘0’表示因变量为因变量本身，括号中的第二个‘1’表示第二个自变量为干扰项的一期滞后变量。

只含有一个变量的ARIMA（2,1,1）的一般形式为：

$y_t-y_{t-1} = \lambda+\alpha(y_{t-1}-y_{t-2})+\beta(y_{t-2}-y_{t-3})+\gamma\epsilon_{t-1}+\epsilon_t$

 一种混合模型形式：

$y_t=\lambda+\alpha_1y_{t-1}+\alpha_2x_t+\alpha_3x_{t-1}+\alpha_4w_t+\beta\epsilon_{t-1}+\epsilon_t$

使用ARIMA模型中需要多尝试，多探索，寻找高质量的模型。

```sql
use "/Users/zhangyiqun/Downloads/SWS9_datasets/atlantic.dta"
tsset year
pperron fylltemp,lag(3)
dfuller fylltemp,lag(3)
dfgls fylltemp,notrend maxlag(3) 
检验平稳性
corrgram fylltemp,lags(4)
自相关分析，选择模型(AR1)
arima fylltemp,arima(1,0,0) nolog
ARMA模型估计
predict fyllres,res
计算残差
wntestq fyllres,lags(15)
检验残差自相关性
predict fyllhat
计算预测值
twoway line fylltemp year || line fyllhat year
画出实际值和预测值的图
arima  fylltemp wNAO if year>=1973&year<=1997,arima(1,0,0) nolog
predict fyllres2
wntestq fyllres2,lags(15)
predict fyllhat2
graph twoway line  fylltemp year if year>=1973&year<=1997 || line fyllhat2 year if year>=1973&year<=1997
修改模型
```

```sql
高级计量经济学案例
use "/Users/zhangyiqun/Downloads/datasets_2e/pe.dta", clear
tsset year
g d_logpe = d.logpe
corrgram d_logpe,lags(10)
ac d_logpe,lags(10)
pac d_logpe,lags(10)
arima d_logpe,ar(1/4) nolog
estat ic
predict e1,res
corrgram e1 ,lags(10)
arima d_logpe,ma(1/4) nolog
estat ic
predict e2,res
corrgram e2 ,lags(10)
arima d_logpe,ar(2 4) nolog
estat ic
arima d_logpe,ma(2 4) nolog
estat ic
```

### 2.3 VAR模型

研究者常常关心若干个变量的预测，比如，GDP增长率与失业率。一种方法是用单变量时间序列的方法对每个变量进行预测；另一种方法就是将这些变量放在一起，作为一个系统来预测，以使得预测相互自洽，这称为多变量时间序列。向量自回归正是这样的一种方法。进行VAR建模时，需要确定变量的滞后阶数、VAR系统中包含几个变量。

滞后阶数的选择:

1. 实用信息准则
2. 检验最后一阶系数的显著性
3. 检验VAR模型的残差是否存在自相关

变量个数的选择：

1. 变量个数越多，需要估计的系数越多
2. 变量个数太少，则可能存在遗漏变量
3. 根据理论确定哪些变量应包含在VAR模型中

脉冲响应函数反映了当 VAR 模型某个变量受到"外生冲击"时，模型中其他变量受到的动态影响。我们会根据这些变量受到此冲击后的一段时间内的动态变化画出脉冲响应图形。

脉冲响应函数是一种条件预测，更确切地说，是一种点估计，只不过我们会估计冲击发生后不同时点的值。

```sql
use "/Users/jess/Downloads/datasets_2e/varexample.dta"
tsline inflation unrate fedfunds
sum inflation unrate fedfunds if date <= tq(2002q1)
查看变量整体情况
varsoc inflation unrate fedfunds if date <= tq(2002q1),maxlag(13)
计算滞后期，不同的准则给的建议不同，综合一下选择滞后期
var inflation unrate fedfunds if date <= tq(2002q1),lags(1/5)
建立模型，看一下变量及其滞后期之间的的相互影响
varwle
对系数的联合显著性进行检验，联合显著性显著
varlmar
对残差是否自相关进行LM检验，不能拒绝原假设，残差没有自相关
varnorm
对残差正态性进行检验，拒绝原假设，符合正态性
varstable,graph
通过特征值检验VAR是否平稳过程
fcast compute f_,step(40)
计算因变量未来40期的值
fcast graph f_inflation f_unrate f_fedfunds,observed
绘制预测值图，并与实际值进行比较
vargranger
格兰杰因果关系检验
xcorr inflation unrate if date<=tq(2002q1),name(iu)
xcorr inflation fedfunds if date<=tq(2002q1),name(ir)
xcorr unrate fedfunds if date<=tq(2002q1),name(ur)
graph combine iu ir ur
xcorr inflation unrate if date<=tq(2002q1),table
计算交叉相关性，并命名
irf create iuf,set(macrovar) step(20)
des using macrovar.irf
将脉冲响应结果存储为文件macrovar
irf graph oirf,yline(0)
irf graph oirf,yline(0) i(unrate) r(inflation)
绘制正交化脉冲响应图
irf table fevd,r(inflation)
irf table fevd,r(inflation) noci
irf table fevd,r(unrate)
irf table fevd,r(unrate) noci
irf table fevd,r(fedfunds)
irf table fevd,r(fedfunds) noci
irf table fevd
irf graph fevd,r(inflation)
irf graph fevd,r(unrate)
irf graph fevd,r(fedfunds)
irf graph fevd
以表格/图形呈现方差分解
irf create ifu,order(inflation fedfunds unrate) step(40)
irf graph oirf,i(fedfunds) r(inflation) yline(0) noci
irf graph fevd,i(fedfunds) r(inflation) yline(0) noci
改变顺序，重新计算脉冲响应结果以检查稳健性。
中国工业经济文章实例分析。
```

### 2.4单位根检验

如果一个时间序列不是平稳过程，则称为非平稳序列。可能出现非平稳序列的情况如下：

1. 确定性趋势
2. 结构变动
3. 随机趋势

平稳的时间序列被称为“零阶单整”，记为I（0）。若时间序列的一阶差分为平稳过程，则称为“一阶单整”，记为I（1），也称为“单位根过程”。

如果时间序列存在单位根，则为非平稳序列，可能带来的问题如下：

1. 自回归系数的估计值向左偏向于0
2. 传统的t检验失效
3. 两个相互独立的单位根变量可能出现伪回归或伪相关。

单位根检验的方法：

1. Dicker—Fuller单位根检验（DF检验）
DF检验是左边单侧检验，拒绝域只能在分布的最左边。
2. Augmented  Dicker—Fuller单位根检验（ADF检验）
ADF检验是最常用的单位根检验
3. Phillips—Perron单位根检验（PP检验）
PP检验不必指定差分滞后项的滞后阶数，在金融数据中应用较多。
4. DF—GLS单位根检验
目前最有效的单位根检验
5. KPSS平稳性检验（将$H_0$变为：时间序列平稳）
6. 单整阶数的确定（一阶差分平稳额，则为I（1））

```sql
k_max=floor[12{(T+1)/100}^(0.25)]
use "/Users/jess/Downloads/datasets_2e/macro_swatson.dta"
line inf quarter
dfuller inf
计算ADF检验中的最大滞后阶数（P_max=12*(T/100)^(1/4)）
dis 
```

### 2.5 协整分析

**如果多个单位根序列拥有“共同的随机趋势”(common stochastic irend),则可以对这些变量作线性组合而消去此随机趋势。**

假设两个I(1)过程{$y_t$}{$x_t$}可以分别表示为：
$y_t = \alpha + \beta{w_t}+\epsilon_t$
$x_t = \gamma + \delta{w_t} + \mu_t$

其中，$w_t$为随机游走，$w_t = w_{t-1} + v_t$；而$\epsilon_t$,$\mu_t$,$v_t$均为白噪声。

由于{$y_t$}和{$x_t$}拥有共同的随机趋势$w_t$，故二者的如下线性组合为平稳过程：
$\delta{y_t}-\beta{x_t}=(\alpha\delta-\beta\gamma)+(\delta\epsilon_t-\beta\mu_t)$
在这种情况下，称{{$y_t$}和{$x_t$}是协整的，称向量（$\delta,-\beta$）为协整向量或协整系数。

格兰杰表示法定理：一个协整的I(1)系统同时有VMA、VAR、VECM表示法。

协整分析的对象是多个时间序列组成的系统，VAR模型分析的对象也是多个时间序列组成的系统。
但是，VAR模型中的时间序列是平稳的，协整分析中的时间序列是非平稳的。

```sql
use "/Users/jess/Downloads/datasets_2e/mpyr.dta"
假定以上变量均为一阶单整过程
tsset year
line logmr logy year
gen _logv= -logv
gen r10 =r/10
tsline _logv r10
考察变量之间的时间走势图，当升降型具有一定的联动性时考虑可能存在长期均衡关系，即为协整系统
vecrank logmr logy r,trend(trend) max
确定协整秩
varsoc logmr logy r
检验滞后阶数
vec logmr logy r,lags(2) rank(1)
使用Johansen的MLE方法估计该系统的向量误差修正模型(VECM)
reg logmr logy r
OLS估计进行比较
qui vec logmr logy r,lags(2) rank(1)
veclmar
检验VECM模型的残差是否存在自相关，如果存在自相关，则预示着需要增加滞后阶数。
vecnorm
检验残差的正态性
vecstable,graph
检验此VECM系统是否稳定
irf create money,set (money) step(10) replace
irf graph oirf
考察正交化脉冲响应函数
quietly vec logmr logy r if year <1980,lags(2) rank(1)
fcast compute f_,step(10)
fcast graph f_logmr f_logy f_r,observed lpattern("_")
```

### 2.6 ARCH模型

Engle指出，时间序列数据也存在一种特殊的异方差，即“自回归条件异方差”。ARCH

$y_t=x_t^T\beta+\epsilon_t$

$\epsilon_t$的条件方差$\sigma^2_t=Var(\epsilon_t|\epsilon_{t-1},…)$，假设$\sigma^2_t$取决于上一期的扰动项的平方：

$\sigma^2_t=\alpha_0+\alpha_1\epsilon^2_{t-1}$

这就是ARCH(1)扰动项。

$\sigma^2_t=\alpha_0+\alpha_1\epsilon^2_{t-1}+...+\alpha_p\epsilon^2_{t-p}$

这就是ARCH(p)扰动项。

ARCH模型考虑了方差的波动性，可以更好地预测方差，在金融领域有重要的应用价值。

在ARCH（p）模型中，前p个观测值视为给定的，若p很大，则要估计很多参数，就会损失样本容量。Bollerslev提出GARCH，使得待估计参数减少，对未来条件方差的预测更为准确。

GARCH(p,q)模型设定为：

$\sigma^2_t=\alpha_0+\alpha_1\epsilon^2_{t-1}+...+\alpha_q\epsilon^2_{t-q}+\gamma_1\sigma^2_{t-1}+...+\gamma_p\sigma^2_{t-p}$he

何时使用ARCH或GARCH模型？

1. 在stata中运行reg命令后，使用estat archlm检验，若拒绝原假设，则使用；
2. 检验残差平方的序列相关性，若残差平方存在自相关，则认为存在条件异方差，就使用；
3. 在估计ARCH或GARCH模型后，看条件方差方程中的系数是否显著。

ARCH模型

1. ARCH-M模型
金融理论认为，金融资产的风险越高，期望收益率也越高，超出正常收益率的部分被称为
“风险溢价”。在标准的ARCH模型中，变量的均值与条件方差没有关系，Engle等人（1987）提出了ARCH-in-Mean模型，简称ARCH-M模型，该模型考虑了风险溢价。
2.  TARCH模型
“坏消息〞对资产价格波动性的影响可能大于好消息的影响。Glosten等人（1993）提出了
非对称的门限GARCH模型 （Threshold GARCH模型），简称TARCH模型。
3. EGARCH模型
在标准的GARCH模型中，对参数的取值有所限制，给MLE估计带来不便。为了克服这一问题，將误差项的平方变换为指数形式，即Exponential GARH简称 为EGARCH模型，这一模型的优点在于，对方程中的所有参数没有限制。
4. 带ARMA的GARCH模型
将AR和（或）MA加入到GARCH模型中来。

```sql
use "/Users/jess/Downloads/datasets_2e/sp500.dta"
line r t
varsoc r,maxlag(10)
判断自回归的阶数
reg r L(1/5).r
用ols估计ar（5）模型
estat archlm,lags(1/5)
对OLS残差是否存在ARCH效应进行LM检验
predict e1,res
gen e2=e1^2
ac e2
pac e2
残差分析
corrgram e2,lags(10)
计算OLS残差平方的自回归阶数，以确定ARCH(P)中的p
varsoc e2
arch r L(1/5).r,arch(1/3) nolog
arch r L(1/5).r,arch(1) garch(1) nolog
arch r L(1/5).r,arch(1) garch(2) nolog
arch r L(1/5).r,arch(1) garch(1/2) nolog
arch r L(1/5).r,arch(1) garch(1) tarch(1) nolog
arch r L(1/5).r,arch(1) archm nolog
arch r L(1/5).r,arch(1) egarch(1) nolog
arch r L(1/2).r,arch(1) egarch(1) nolog
估计滞后5期的ARCH(3)模型
kdensity r,norm
qui var r,lags(1/5)
varnorm
正态性分析
arch r L(1/5).r,arch(1) garch(1) dist(t) nolog
predict v,variance
line v t
将其看做t分布重新进行估计
```

## 3.面板数据分析

### 3.1短面板

面板数据 (panel data或longitudlinal data），是一段时间内跟踪同一组个体的数据，既有截面维度（n个个体），又有时间维度（T个时期）。
T较小、n较大的面板数据被称为“短面板”；T较大、n较小的面板数据被称为“长面板”。
在面板模型中，若自变量中包含因变量的沸后值，则称为“动态面板”；反之，称为“静态面板”。
在面板数据中，若每个时期在样本中的个体完全一样，称为“平衡面板数据”；反之，称为“非平衡面板数据”。
面板数据的优势：

1. 可以解决遗漏变量问题；
2. 提供更多个体信息；
3. 样本容量较大，提高估计精度。

估计面板数据的一个板端策略就是将其看成截面数据而进行混合回归分析，即要求每个个体都拥有完全相同的回归方程；另一个极端策略就是为每个个体估计一个单独的回归方程。
前者忽略了个体问的异质性，这种异质性可能与因变量相关从而导致估计不一致；后者忽略了个体问的共性，也可能没有足够大的样本容量估计那么多参数。实践中常常采取折中策略。
基本模型（复合扰动模型）：

$y_{it}=x_{it}^T\beta +z_i^T\delta+\mu_i+\epsilon_{it}(i=1,…,n;t=1,…,T)$
$z_i$为不随时间而变的个体特征，$x_{it}$可以随个体及时间而变，扰动项由$\mu_i+\epsilon_{it}$两部分组成，称为“符合扰动项”。不可观测的随机变量$\mu_i$;是代表个体异质性的截距项。$\epsilon_{it}$为随个体和时间而变的扰动项。
如果$\mu_i$与某个自变量相关，则称之为固定效应模型 （FE）；如果$\mu_i$与所有自变量都不相关，则称为随机效应模型(RE）。
（1）个体固定效应
对于固定效应模型，基本方程两边減去均值得到：
$y_{it}-\bar{y_i}=(x_{it}-\bar{x_i})^T\beta+(\epsilon_{it}-\bar{\epsilon_i})$
已经消去$\mu_i$，只要扰动项与各期的自变量不相关，就可以使用OLS估计$\beta$，$\beta$称为固定效应统计量，由于主要使用了个体的组内信息，也称为组内估计量。
如果在原方程中引入（n-1） 个虛拟变量来代表不同的个体，可以得到同样的结果。所以，FE也被称为“最小二乘虚拟变量模型” (Least Square Dummy Variable Model，简称为LSDV）。

11.短面板
(2）时间固定效应
$y_{it}=x_{it}^T\beta +z_i^T\delta+\lambda_t+\mu_i+\epsilon_{it}$
入称为时间国定效应。也可以使用LSDV法估计。
（3）随机效应模型
随机效应模型假设$\mu_i$与自变量${x_{it},z_i}$均不相关，OLS估计是一致的。但是，由于扰动项由\mu_i+\epsilon_{it}组成，不是球型扰动项，OLS估计不是最有效率的。可以假设不同个体之问的扰动项互不相关，但由于u_i存在，同一个体不同时期的扰动项之间存在自相关。
同一个体不同时期的扰动项之间的自相关系数rho不随时间距离(t-s)而改变，所以随机效应模型也被称为“等相关模型”或“可交换扰动项模型”。rho越大，则复合扰动项($\mu_i+\epsilon_{it}$）中个体效应部分$u_i$越重要。
Stata报告rho的估计值。
一般而言，使用广义最小二乘法(FGLS)来估计随机效应模型；如果假设扰动项服从正态分布，也可以进行最大似然估计 (MLE）。
短面板数据分析的一般步聚：
第一步：使用xtline绘制变量的趋势因，定性分析；
第二步：进行混合回归分析，首先直接进行OLS佔计，接着使用选项vce(cluster var)进行聚类稳健回归分析；若二者的标准误相差不大，则进行混合回归分析；否则，需要进一步分析；
第三步：进行固定效应分析；
第四步：进行随机效应分析；
第五步：进行豪斯曼检验，确定使用FE还是RE，务必注意：当OLS标准误与聚类稳健标准误相差较大时，豪斯曼检验失效。此时，需要进行过度识别检验。

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/traffic.dta"
xtset state year
设定面板数据
xtdes
显示数据集的结构，观察是短面板还是长面板
xtsum fatal beertax spircons unrate perinck state year
数据集中以上变量的统计特征
xtline fatal
看一下被解释变量fatal在48个州的时间趋势图
reg fatal beertax spircons unrate perinck,vce(cluster state)
estimates store OLS
混合回归+聚类稳健标准误
reg fatal beertax spircons unrate perinck
混合回归+普通标准误
xtreg fatal beertax spircons unrate perinck,fe r
estimates store FE_robust
使用组内估计量进行固定效应
xtreg fatal beertax spircons unrate perinck,fe
estimates store FE
不加r的固定效应
reg fatal beertax spircons unrate perinck i.state,vce(cluster state)
estimates store LSDV
LSDV法
xtserial fatal beertax spircons unrate perinck,output
estimates store FD
一阶差分法
tab year,gen(year)
xtreg fatal beertax spircons unrate perinck year2-year7,fe r
estimates store FE_TW
在固定效应模型中考虑时间效应，即双向固定效应
test year2 year3 year4 year5 year6 year7
检验所有年度虚拟变量的联合显著性
xtreg fatal beertax spircons unrate perinck i.year,fe r
双向固定效应
xtreg fatal beertax spircons unrate perinck,re r theta
estimates store RE
随机效应 FGLS
xttest0
LM检验（H0：不存在个体随机效应）
xtreg fatal beertax spircons unrate perinck,mle nolog
estimates store MLE
MLE估计
xtreg fatal beertax spircons unrate perinck,be
estimates store BE
组间估计量
hausman FE RE,constant sigmamore
豪斯曼检验（H0：随机效应模型是最有效率的）
qui xtreg fatal beertax spircons unrate perinck,re r
xtoverid
过度识别检验
```

### 3.2 高维固定效应

当考虑多个维度的固定效应时，就需要分析高维面板固定效应，比如，分析年份、城市、省份、行业四个维度上的固定效应。高维面板固定效应应用广泛，深受研究者欢迎。
命令reghdfe 和ivreghdfe 是分析高维面板固定效应的常用命令，不仅可以进行高维分析，也可以进行低维分析，深受欢迎。

```sql
sysuse auto
clear
webuse nlswork
webuse psidextract, clear
sysuse auto,clear
des
sum
reghdfe price weight length,absorb(rep78)
```

### 3.3长面板

对于短面板，由于下较小，一般假定{$\epsilon_{it}$}独立同分布。
对对于长面板，由于T较大，考虑{$\epsilon_{it}$}可能存在的异方差与自相关。
在长面板中，n较小，对于可能存在的固定效应，加入个体虛拟变量即可(LSDV法)；对于时间效应，可以通过加上时问趋势项或其平方项来控制。
$y_{it}$ = $x_{it}^T\beta$ +$\epsilon_{it}$
令个体i的扰动项方差为$\sigma_i^2$=Var($\epsilon_{it}$)
(1）若$\sigma_i^2$$\neq$$\sigma_j^2$(i$\neq$j），则称扰动项{$\epsilon_{it}$}存在组间异方差；
(2）若Cov($\epsilon_{it}$, $\epsilon_{is}$)$\neq$ 0（t$\neq$s），则称扰动项{$\epsilon_{it}$}存在组内相关；
(3）若Cov($\epsilon_{it}$, $\epsilon_{is}$)$\neq$ 0（i$\neq$j），则称扰动项{$\epsilon_{it}$}存在组间同期相关或截面相关。

如何检验以上三种情况？重点！！！
组问异方差的检验：

①xtreg y x1 x2 x3 i.state, fer

xttest3

@xtgls y x1 x2 x3 i.state t xttest3

组内自相关的检验：

tab state, gen(state)

xtserial y x1 x2 ×3 state2-state10 t

组间同期相关的检验：

xtreg y x1 x2 x3t, fe

1. xttest2 (BP-LM检验只适用于长面板）
2. xtcsd（对长面板于短面板都适用）

xtcsd, pesaran abs show (Pesaran检验，统计量服从标准正态分布〕

xtcsd, friedman abs show (Friedman

检验，统计量服从卡方分布)

xtcsd, frees abs show (Frees检验）

对以上三种情况，如何解决？
一是使用LSDV法估计系数，对标准误进行校正；二是对异方差或自相关的具体形式进行假设，然后使用可行广义最小二乘法FGLS进行估计。
方法一：面板校正标准误(PCSE)【针对组间异方差和组间同期相关】
xtpcse y x1 x2 x3, hetonly（该选项表示存在组间异方差，但不存在组间同期相关；默认既存在组间异方差，又存在组间同期相关〕
方法二：假设扰动项服从某种分布【针对组内自相关】
xtpcse y x1 x2 x3, corr(ar1) corr(psar1) $\epsilon_{it} = \rho_i\epsilon_{i,t-1} + v_{it}$
corr(ar1)对应于pi=p的情形，corr(psar1)允许估计多个不同的p。如果T不比n大很多，建议使用corr(ar1)。如果不指定选项，则进行OLS回归。

全面FGLS估计法同时考虑组内自相关、组间异方差和同期相关这三个因素。
先对模型进行OLS估计，使用残差{eit}来估计扰动项$\epsilon_{it}$的协方差短阵，以此进行FGLS估计，还可以进行选代FGLS估计，即使用FGLS的残差再进行FGLS估计，直至收敛。
xtgls y x1 x2 x3, panels(option) corr(option) igls

panels(id)假定不同个体的扰动项独立同分布；
panels(het)假定不同个体的扰动项相互独立但可以有异方差；
panels(cor)假定不同个体的扰动项同期相关且有异方差。
corr(ar1)对应于组内自相关情形；
corr(psar1)允许每个个体有自己的自回归系数。
igls表示使用迭代FGLS。
一般而言，OLS+面板校正标准误差PCSE最为稳健，全面FGLS最有效率，仅解决组内自相关的FGLS介于二者之间。

由于长面板数据样本容量大，除了允许每个个体有自己的截距项或时间趋势外，还可以允许每个个体的回归方程斜率也不同，这称为 “变系数模型”。
变系数模型包括：
①将可变系数视为常数
reg Inc Inp Inpmin Iny i.state i.state#c.Iny t, vce(cluster state)
②随机系数模型
xtrCy x1 x2 x3,betas（显示对每组系数的估计）

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/mus08cigar.dta"
xtset state year
检验组间异方差
法1
qui xtreg lnc lnp lnpmin lny i.state,fe r
xttest3
法2
gen t= year-62
qui xtgls lnc lnp lnpmin lny i.state t
xttest3
检验组内自相关
tab state,gen(state)
xtserial lnc lnp lnpmin lny state2-state10 t
检验组间同期相关
法1：BP-LM检验只适用于长面板
qui xtreg lnc lnp lnpmin lny t,fe
xttest2
法2：命令xtcsd对长面板于短面板都适用
通过设置选项选择不同的检验方法
qui xtreg lnc lnp lnpmin lny t,fe
xtcsd,pes abs show
xtcsd,fri abs show
xtcsd,frees abs show
如何解决？
法1：使用面板校正标准误（pcse）
为了考虑时间趋势，生成时间变量t
使用LSDV法估计双向固定效应模型，作为对比标准，先不考虑组间异方差或同期相关
reg lnc lnp lnpmin lny i.state t,vce(cluster state)
est sto OLS
使用PCSE进行估计
xtpcse lnc lnp lnpmin lny i.state t
est sto PCSE
法2：假设扰动项服从某种分布
xtpcse lnc lnp lnpmin lny i.state t,corr(ar1)
est sto AR1
xtpcse lnc lnp lnpmin lny i.state t,corr(psar1)
est sto PSAR1
将以上结果一起呈现出来
est tab OLS PCSE AR1 PSAR1,b se
全面FGLS
xtgls lnc lnp lnpmin lny i.state t,panels(cor) corr(ar1)
xtgls lnc lnp lnpmin lny i.state t,panels(cor) corr(psar1)
同时考虑三种因素进行迭代FGLS
xtgls lnc lnp lnpmin lny i.state t,panels(cor) corr(ar1) igls
将可变系数视为常数
reg lnc lnp lnpmin lny i.state i.state#c.lny t,vce(cluster state)
随机系数模型
xtrc lnc lnp lnpmin lny,beta
```

### 3.4面板数据的单位根检验和协整检验

由于面板数据具有时间维度，从时间维度分析，也需要对面板数据进行单位根检验和协整检验。

$y_{it}=\rho_iy_{i,t-1}+z_{it}^T\gamma_i+\epsilon_{it}$

单位根检验H0:$\rho_i=1$,对于i=1,…n      Ha：$\rho_i<1$

$\Delta y_{it}=\phi_iy_{i,t-1}+z_{it}^T\gamma_i+\epsilon_{it}$

单位根检验H0:$\phi_i=0$,对于i=1,…n      Ha：$\phi_i<0$

![Untitled](../../attachments/f2f69990-791a-408f-a184-02b164e1a760/Untitled.png)

ips适用于非平衡面板

```sql
单位根检验
use http://www.stata-press.com/data/r13/pennxrate
xtunitroot llc lnrxrate if g7,lags(aic 10)
考虑到G7国家的相似性，消除交叉相互作用：
xtunitroot llc lnrxrate if g7,lags(aic 10) demean
xtunitroot ht lnrxrate if g7, demean
xtunitroot breitung lnrxrate if g7, robust
xtunitroot ips lnrxrate if g7, demean
xtunitroot ips lnrxrate if g7, lags(aic 10) demean
xtunitroot fisher lnrxrate ,dfuller drift lags(5) demean
xtunitroot hadri lnrxrate if g7,kernel(bartlett 5) demean
```

协整检验

![Untitled](../../attachments/90398ace-c313-4cc4-aa30-f56feaf3b83a/Untitled.png)

```sql
webuse xtcoint
xtcointtest kao productivity rddomestic rdforeign
xtcointtest pedroni productivity rddomestic rdforeign
xtcointtest pedroni productivity rddomestic rdforeign,ar(same)
xtcointtest westerlund productivity rddomestic rdforeign
xtcointtest westerlund productivity rddomestic rdforeign,allpanels
```

### 3.5 面板工具变量法

虽然面板数据能够在一定程度上解决遗漏变量问题，如果回归模型本身包含内生自变量，仍需使用工具变量法。操作分两步：第一步对模型进行变换以解决遗漏变量问题，第二步对变换后的模型使用2SLS。如果认为不存在遗漏变量，则可省略第一步。
(1）对固定效应模型进行离差变换，再使用工具变量法
xtivreg y varlist1 (varlist2 = varlist_iv), fe
varlist1为外生自变量，varlist2为内生自变量，varlist iv为工具变量，fe表示固定效应。
(2）对固定效应模型进行一阶差分，再使用工具变量法
xtivreg y varlist1 (varlist2 = varlist_iv), fd
fd表示一阶差分法

(3）对随机效应模型使用工具变量法
xtivreg y varlist1 (varlist2 = varlist_iv), re
re表示随机效应模型
xtivreg不提供选项vce(cluster var)，但可以使用选项vce(bootstrap)计算
自助法标准误。
（4） 当工具变量个数多于内生自变量个数时，对面板数据进行GMM估计
更有效率
命令xtivreg2只能处理固定效应模型。
xtivreg2 y varlist1 (varlist2 = varlist _iv), fe gmm
xtivreg2 y varlist1 (varlist2 = varlist_iv), fd gmm
(5）对于面板工具变量法的过度识别检验，可以用命令xtoverid实现。

6）特殊情况
固定效应模型中，全部自变量与ui相关；随机效应模型中，全部自变量与
wi不相关。介于二者之间的情形是，某些自变量与ui相关，其他自变量与ui不相关。此时，有可能使用工具变量法得不到对不随时间变化的变量系数的一
致估计。
豪斯曼-泰勒估计量可以解决这一问题，前提是：所有自变量与扰动项eit
不相关，部分自变量与ui不相关。
xthtaylor depvar indepvars, endog(varlist) amacurdy
endog(varlist)指定内生变量，amacurdy代表使 用Amemiya-MaCurdy估计量，默认使用豪斯曼-泰勒估计量。

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/mus08cigar.dta"
gen t = year-62
对固定效应模型进行离差变换，再使用工具变量法
xtivreg lnc t lny (lnp= lnpmin),fe
对固定效应模型进行一阶差分，再使用工具变量法
xtivreg lnc t lny (lnp= lnpmin),fd
对随机效应模型使用工具变量法
xtivreg lnc t lny (lnp= lnpmin),re
help xtivreg2
党工具变量个数多于内生自变量个数时，对面板数据进行GMM估计更有效率
xtivreg2 lnc t lny (lnp= lnpmin),fe gmm
xtivreg2 lnc t lny (lnp= lnpmin),fd gmm
对于面板工具变量法的过度识别检验，可以用命令xtoverid实现
qui xtivreg2 lnc t lny (lnp= lnpmin),fe gmm
xtoverid
某些自变量与ui相关，其他自变量与ui不相关
xthtaylor lnc lnp lnpmin lny state,endog(lnp)
xthtaylor lnc lnp lnpmin lny state,endog(lnp) amacurdy
```

### 3.6 动态面板

在面板模型中，如果自变量中包含了因变量的滞后值，则称之为动态面板。
$y_{it}=\alpha+\rho y_{i,t-1}+\beta x_{it}+u_i+\epsilon_{it}$
对于短面板而言，n较大而T较小，可以使用差分GMM、水平GMM和系统
GMM来佔计。
（1）差分GMM
前提：扰动项{$\epsilon_{it}$}不存在自相关。
带来的问题：①如果$x_{it}$仅为前定变量，并非“严格外生”，即虽然$x_{it}$与当期扰动项不相关，但与上一期扰动项相关，差分后，$\Delta$$x_{it}$成为内生变量。此时，需寻找其工具变量。
②如果T很大，就会出现很多工具变量，容易出现弱工具变量问题，产生偏差。

②不随时间变化的变量$z_i$被消掉了，无法估计其系数。
④如果序列$y_{it}$有很强的持续性，即一阶自回归系数接近于1，则导致弱工具变量问题。
因此，如果因变量的持续性很强，差分GMM不适用。
xtabond depvar indepvars, lags(p) maxldep(q) twostep vce(robust) pre(varlist)
endogenous(varlist) inst(varlist)
indepvars为满足严格外生性的自变量；
lags(p)表示因变量的p阶沸后值作为自变量，默认值为1;
maxldep(q)表示最多使用q阶因变量的滞后值作为工具变量，默认值为使用所有可能的滞
后值：
twostep表示使用GMM，默认方法为2SLS；
pre(varlist)指定前定变量；
endogenous(varlist) 指定内生变量；
inst(varlist)指定工具变量；
vce(robust)表示使用稳健标准差，允许扰动项存在异方差。

（2）水平GMM
为了解决问题③和④， Arellano和Bover （1995） 发展了水平GMM。
前提：①扰动项$\epsilon_{it}$不存在自相关；②{$\Delta y_{i,t-1},\Delta y_{i,t-2},...$}与个体效应$u_i$不相关。
（3）系统GMM
Blundell和Bond(1998）将差分GMIM和水平GMM结合在一起，将差分方程与水平方程作为一个方程茶统进行GMM估计，称为系统GMM。
与差分GMM相比，系统GMM可以提高估计效率，也可以估计不随时间变化的变量z的系数。
前提：①扰动项$\epsilon_{it}$不存在自相关；②{$\Delta y_{i,t-1},\Delta y_{i,t-2},...$}与个体效应$u_i$不相关。

xtdpdsys depvar indepvars, lags(p) maxldep(q) twostep vce(robust)
pre(varlist) endogenous(varlist) inst(varlist)
indepvars为满足严格外生性的自变量；
lags(p)表示因变量的p阶沸后值作为自变量，默认值为1；
maxldep(q)表示最多使用q阶因变量的滞后值作为工具变量，默认值为使用所有可能的滞后值；
twostep表示使用GMM，默认方法为2SLS；
pre(varlist)指定前定变量；
endogenous(varlist) 指定内生交量；
inst(varlist)指定工具变量；
vce(robust)表示使用稳健标准差，允许扰动项存在异方差。

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/mus08psidextract.dta"
使用差分GMM方法进行估计
xtabond lwage occ south smsa ind,lags(2)maxldep(3)pre (wks,lag(1,2)) endogenous(ms,lag(0,2))endogenous(union,lag(0,2))twostep vce(robust)
estimates store DiffGMM
检验扰动项是否不存在自相关
estat abond
检验扰动项的差分是否存在更高阶的自相关
estat abond,artests(3)
过度识别检验
quietly xtabond lwage occ south smsa ind,lags(2)maxldep(3)pre(wks, lag(1,2))endogenous(ms,lag(0,2))endogenous (union,lag(0,2))twostep
estat sargan
系统GMM
xtdpdsys lwage occ south smsa ind,lags(2)maxldep(3)pre (wks,lag(1, 2))endogenous (ms,lag (0,2))endogenous (union,lag (0,2))twostep vce (robust)
estimates store SysGMM
对比差分GMM与系统GMM
estimates table DiffGMM SysGMM,b se
自相关性检验
estat abond
过度识别检验
quietly xtdpdsys lwage occ south smsa ind,lags(2)maxldep(3)pre(wks, lag(1,2))endogenous(ms,lag(0,2))endogenous (union,lag(0,2))twostep
estat sargan
重新紧密系统GMM估计与检验
xtdpdsys lwage occ south smsa ind,lags(3)maxldep(5)pre(wks,lag (1,2)) endogenous(ms,lag(0,1))endogenous (union,lag(0,1))twostep vce(robust)
自相关检验
estat abond
过度识别检验
quietly xtdpdsys lwage occ south smsa ind,lags(3)maxldep(5)pre(wks, lag(1,2))endogenous (ms,lag (0,1))endogenous (union,lag(0,1))twostep
estat sargan
ssc install xtabond2
异方差稳健的hansen统计量
xtabond2 lwage L(1/2).lwage L(0/1).wks ms union occ south smsa ind, gmm(lwage,lag (2 4))gmm (wks ms union,lag(2 3))iv (occ south smsa ind) nolevel twostep robust
```

对于长面板而言，n较小而T较大，动态面板偏差较小，可通过校正偏差
LSDV方法（简称为LSDVC）得到一致佔计。
LSDVC法的基本思想：先使用LSDV法估计动态面板模型，记估计系数为$b_{LSDV}$；然后估计LSDV法的偏差，即为Bias；最后将LSDV系数估计值减去这一偏差，得到偏差校正后的一致估计：
$b_{LSDVC}=b_{LSDV}-Bias$
其中，$b_{LSDVC}$的标准误差可以通过自助法得到。
LSDVC法的局限：要求所有自变量都是严格外生的，而差分GMM和系统GMM通过引入工具变量来解决内生性问题。

xtlsdve y x1 x2 x3, initial (estimator) bias （#） vcov （#）
此命令仅允许以因变量的一阶滞后作为自变量。
initial (estimator)用来指定偏差校正的初始值，i(ah)表示使用
Anderson-Hsiao估计量作为初始值；i(ab)表示使用Arellano-Bond差分GMM估计量作为初始值；i(bb)表示使用Blunde11-Bond 系统GMM佔计量作为初始值。
bias (#）指定偏差校正的精度，bias (1)的精确度为0(T-1),bias (2) 的精确度为0（n1T1，类似于泰勒级数展开，以此类推。
vcov(#)指定用来估计方差一协方差短阵的自助法重复抽样的次数，一般设为vcov (50）。

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/mus08cigar.dta"
gen t =year -62
ssc install xtlsdvc
xtlsdvc lnc lnp lnpmin lny t,initial(ab)vcov(50)bias(3)
```

### 3.7 非线性面板

对于面板数据，如果因变量为虚拟变量、计数变量、受限变量等，则为非
线性面板。
（1） 面板二值选择模型
混合回归命令：
probit y x1 x2 x3, vce(cluster id） 混合probit回归
1ogit y x1 x2 x3, vce(cluster id） 混合1ogit回归
随机效应佔计：
xtprobit y x1 x2 x3默认为随机效应probit回归
xtlogit y x1 x2 x3
默认为随机效应1ogit回归
固定效应估计：
xtlogit y x1 x2 x3, fe

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/uprising.dta"
进行固定效应面板logit估计
xtlogit uprising age pop temp sfamine sfamine1 sfamine2 sfamine3 relief relief1 relief2 relief3,fe nolog
estimates store FE
进行混合回归logit模型
logit uprising age pop temp sfamine sfamine1 sfamine2 sfamine3 relief relief1 relief2 relief3 if dyn~=2,vce(cluster dyn)nolog
为了在固定效应模型和混合回归之间进行选择，进行豪斯曼检验
quietly logit uprising age pop temp sfamine sfamine1 sfamine2 sfamine3 relief relief1 relief2 relief3 if dyn~=2,nolog
estimates store POOLED
hausman FE POOLED
随机效应面板logit估计
xtlogit uprising age pop temp sfamine sfamine1 sfamine2 sfamine3 relief relief1 relief2 relief3 if dyn~=2,re nolog
estimates store RE
由于随机效应面板Logt的计算使用了数值积分，下面使用命令quadchk检验此数值积分的稳健性。
quadchk,noout
豪斯曼检验
hausman FE RE
估计面板probit的随机效应模型
xtprobit uprising age pop temp sfamine sfamine1 sfamine2 sfamine3 relief relief1 relief2 relief3 if dyn~=2,re nolog
```

（2）面板泊松回归
混合泊松回归：
poisson y x1 x2 x3, vce (cluster id) irrirr表示报告发生比率。
面板泊松回归：
xtpoisson y x1 x2 x3,fe normal irrfe为固定效应，默认为随机效应；
normal 表示在估计随机效应模型时，指定个体异质性服从正态分布，默认
服从Gamma分布。

（3）面板负二项回归
混合负二项回归命令：nbreg y x1 x2 x3, vce (cluster id)
面板负二项回归命令：xtnbreg y x1 x2 x3, fe irr
（4）面板tobit
混合tobit回归命令：
tobit y xl x2 x3, 11（#） ul (#) vce (cluster id)
11（#）表示下限；ul（#）表示上限。
随机效应面板tobit回归命令：
xttobit y x1 x2 x3,11（#） ul （#） tobit
选项tobit表示对。$\sigma_u$=0进行LR检验。

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/mus18data.dta"
xtset id year
xtdescribe
sum mdu lcoins ndisease female age lfam child
poisson mdu lcoins ndisease female age lfam child,vce (cluster id)nolog
xtpoisson mdu lcoins ndisease female age lfam child,re vce(boot,reps (50)seed(10101)nodots)
xtpoisson mdu lcoins ndisease female age lfam child,re normal nolog
quadchk,nooutput
xtpoisson mdu lcoins ndisease female age lfam child,re normal nolog intpoints(16)
quadchk,nooutput
ssc install xtpqml
xtpqml mdu lcoins ndisease female age lfam child,i(id)
sum mdu,detail
dis r(Var)/r(mean)
nbreg mdu lcoins ndisease female age lfam child,vce(cluster id)nolog
xtnbreg mdu lcoins ndisease female age lfam child,nolog vce (boot, reps(50)seed(10101)nodots)
xtnbreg mdu lcoins ndisease female age lfam child,fe nolog vce(boot, reps(50)seed(10101)nodots)
quietly xtnbreg mdu lcoins ndisease female age lfam child
est sto re
quietly xtnbreg mdu lcoins ndisease female age lfam child,fe
est sto fe
hausman fe re
tobit med lcoins ndisease female age lfam child,ll (0) nolog vce (cluster id)
xttobit med lcoins ndisease female age lfam child,ll(0)nolog tobit
```

## 4.实验与处理效应（政策评估）

### 4.1实验原理与两期did

实验类型：

1. 控制实验（实验室实验）：对x以外的因素全部控制不变，操作x，观察记录y的变化情况。
2. 随机实验：不能控制除x以外的全部因素，将实验对象分为控制组（对照组）和实验组（处理组），务必随机分组。
3. 自然实验（准实验）：由于某些并非为了实验目的而发生的外部事件，当事人被分在了实验组和控制组。
4. 思想实验：并无实验数据，在理想情形下的逻辑推理。
5. 仿真实验：基于一定的理论基础构建仿真模型，对实验组施加一定的干预条件，通过模拟仿真进行分析。

在理想的随机实验中，实验组和控制组成员的决定完全是随机的。个体究竟被分在哪一组或得到多大的实验“处理水平”，与个体特征或其他可能影响实验结果的因素是完全独立的。因此，自变量“处理水平”与被遗漏的扰动项是不相关的。
虽然在理想的随机实验中，OLS估计量是一致且无偏的，但由于遗漏了较多变量，扰动项的方差可能很大，OLS估计效率不高。通过引入遗漏变量，可以改善这一问题。
随机实验执行过程中可能出现两大类问题：
（1）内部有效性问题
①末能完全随机分组；②未能完全遵从实验设计；③中途退出实验；④实验效应或霍桑
效应；⑤样本过小。
（2）外部有效性问题
①样本代表性不足；②实验条件与大规模推广的条件不同；③一般均衡效应（比如，大规模推广就业培训后，雇主会减少自行提供的培训）；④自我选择效应。

自然实验成本低，说服力与随机实验类似，深受实证研究者青睐。
自然实验分两类：
第第一类，个体的分组或处理水平完全由自然实验所决定，可直接用OLS估计因果效应；
第二类，个体的分组或处理水平部分地由 自然实验所决定，此时应以自然实验带来的随机变动作为工具变量进行估计。
自然实验不存在实验效应（霍桑效应)。

![Untitled](../../attachments/2161d4ae-f48b-4245-ab2d-4cbfb3da846d/Untitled.png)

![IMG_0744.JPG](../../attachments/c7c18e83-ea3c-460d-aef0-271f2fe09081/IMG-0744.jpg)

![IMG_0745.JPG](../../attachments/b98b6504-5502-4fa3-b9f8-7bfa7edba049/IMG-0745.jpg)

```sql
use "/Users/zhangyiqun/Downloads/datasets_2e/cardkrueger1994.dta"
定义交叉项gd
gen gd =t* treated
手工计算双重差分法
reg fte gd treated t,r
使用diff来估计
diff fte,t(treated)p(t)robust
引入快餐品牌虚拟变量，再进行手工回归
reg fte gd treated t bk kfc roys,r
使用diff回归
diff fte,t(treated)p(t)cov(bk kfc roys)robust
检验各变量在实验组与控制组的均值是否相等
diff fte,t(treated)p(t)cov(bk kfc roys wendys)test
```

### 4.7倾向得分匹配（PSM）

【处理效应原理】
在研究中，常需要评估某项目或某政策实施后的效应，这类研究被称为“项目效应评佔”，项目效应也常被称为 “处理效应”
项目参与者全体构成实验组，未参与项目者则构成控制组。
是否参与项目是参加者自我选择的结果，由于实验组与控制组成员的初始条件不完全相同，存在“选择偏差”。
我们感兴趣的是，参加项目是否的确给参与者产生了影响？
Rubin（1974）提出了一个反事实框架，称为“鲁宾因果模型”(RCM）。虛拟变量Di=【0,1】表示个体是否参加项目，1代表参与，0代表未参与。通常称Di为“处理变量”，反映个体i是否得到“处理”。项目参与者感兴趣的结果（比如，收入）为yi。问题为：Di是否对yi有因果作用？

对于个体i，yi有两种状态，取洪于Di。具体而言，若Di=1，则yi=y1i;若Di=0，则yi=y0i。

![Untitled](../../attachments/9540e53a-43ac-4805-adf5-f0fd222916ee/Untitled.png)

y0i为个体未参加项目的末来收入，y1i为个体i参与项目的未来收入。要确定(y1i一y0i，即个体i参与项目的因果效应。
如果个体i参加了项目，可观测到y1i，但看不到y0i;
如果个体i未参加项目，可观测到y0i，但看不到y1i。
y= (1 - Di)y0i + Di1i = y0i+(y1i - y0i) Di
(y1i-y0i）为个体参加项目的处理效应。
假定样本为id，即对于任何i$\neq$j，(yoi,y1i,Di)的概率分布与(y0j,y1j,Dj)相同且二者相互独立。这意味着，个体i是否参与项目，不影响其他个体。此假定被称为“个体处理效应稳定假设”(SUTVA)。
由于(y1i-y0i)为随机变量，故关注其期望值，即平均处理效应 (ATE)。
ATE = E(y1i-y0i)
ATE表示随机从总体中抽取某个体的期望处理效应，无论该个体是否参与项目。
实际参加者的平均处理效应被称为“参与者平均处理效应”（ATT） 或“参与
者处理效应”（TOT)。
ATT=E(y1i-y0i|Di=1)
非参与者平均处理效应
ATU =E(y1i-y0i|Di=0)
由于个体通常会根据其参与项目的预期收益而自我选择是否参加项目，导致对乎均处理效应的估计带来困难，这称为“选择难题”。
解决选择难题的方法：
一是随机分组，使得个体i的Di独立于 (y0i,y1i）；
二是依可测变量选择，即个体i对Di的选择完全取决于可测变量xi。
【可忽略性假定】给定xi，则(y0i,y1i）独立于Dio
【均值可忽略性假定】给定xi， yOi和y1i都均值独立于Di。

假设个体i属于处理组，匹配估计量的基本思路：找到属于控制组的某个体j，使得个体j与个体i的可测变量取值尽可能相似（匹配），即xi$\approx$xj。基于可忽略性假定，个体i与个体j进入处理组的概率相似，具有可比性，故将yj作为y0i的估计量。因此，可将(yi-yj）作为对个体i处理效应的度量。
可以一对一匹配，世可以一对多匹配。
xi可能包含多个变量，比如，K维向量。这时，如果直接用xi进行匹配，则要在高维度空问进行匹配，可能遇到数据稀疏问题，即很难我到与xi相近的xj与之匹配。为此，一般使用某函数f(xi)将K维向量xi的信息压缩到一维，进而根据f(xi)进行匹配。

【定义】个体i的倾向得分为，在给定xi的条件下，个体i进入处理组的概率，即p(xi)=P(Di=1|x=xi)，简记为p(x)。

在使用样本估计p(x)时，最流行的是logit。使用倾向得分作为距离函数进行匹配，称为“倾向得分匹配” (pSM)。
【倾向得分定理】在给定x的条件下，(y0,y1)独立于D，意味着，给定p(x)的情况下，(y0, y1)独立于D。
【重叠假定】对于x的任何可能取值，都有0≤p(x)<1。

![Untitled](../../attachments/9a61ce95-34dc-4339-9eaa-2ac8f7fea756/Untitled.png)

通过PSM计算平均处理效应的步骤

1. 选择协变量，如果协变量选择不当或太少，导致可忽略性假定不满足，将引超偏差；
2. 估计倾向得分，一般用logit回归；
3. 进行倾向得分匹配；
4. 根据匹配后样本计算平均处理效应：ATT、ATE、ATU。

在进行倾向得分匹配时，方法包括：①k近邻匹配；②卡尺匹配或半径匹配；

③卡尺内最近邻匹配；④核匹配；⑤局部线性回归匹配；⑥样条匹配。
PSM的局限：

1. 通常要求比较大的样本量以得到高质量的匹配；
2. 要求处理组与控制组的倾向得分有较大的共同取值范围，否则，将丢失较多观测值，导致剩下的样本不具有代表性；
3. 只控制了可测变量的影响，如果存在依不可测变量选择，仍会带来“隐性偏差”。

psmatch2 D x1 x2 x3, outcome(y) logit ties ate common odds
pscore(varname) quietly
D为处理变量；x1x2x3为协变量；
outcome(y)指定y为结果变量；
logit表示使用logit进行估计，默认使用probit;
ties表示包含所有倾向得分相同的个体，默认按照数据顺序选择其中一个个体；
ate表示同时报告ATT/ATU/ATE，默认仅报告ATT；
common表示仅对共同取值范国内的个体进行匹配，默认对所有个体进行匹配；
odds表示使用儿率比(p/(1-p)）进行匹配，默认使用倾向得分p进行匹配；
pscore(varname)指定某变量作为倾向得分，默认通过x1 x2 x3来估计倾向得分；
quietly表示不报告对倾向得分的估计过程。

psmatch2 D x1 ×2 x3, outcome(y) neighbor(k) noreplacement
neighbor(k)表示进行k近邻匹配，默认k=1；
noreplacement表示无放回匹配，默认为有放回匹配，该选项只用于一对一匹配。
 psmatch2 D x1 x2 x3, outcome(y) radius caliper(real)
radius表示进行半径匹配（卡尺匹配）；
caliperQ用来指定卡尺E，必须为正实数。
psmatch2 D x1 x2 x3,outcome(y) nerghbor(k) caliper(real)
进行卡尺内的k近邻匹配。

psmatch2 D x1 x2 x3, outcome(y) kernel kerneltype(type) bwidth(real)

kernel表示进行核匹配；bwidtho指定带宽，默认带宽为0.06;

kerneltypeQ指定核函数，默认使用二次校 Cepan kernel)。

psmatch2 D x1 x2 x3, outcome(y) spline （进行样条匹配）

pstest x1 x2 x3, both graph

该命令检验匹配后的数据是否平衡；both表示同时显示匹配前的数据平衡情況，默认仅显示匹配后情形；graph图示各变量匹配前后的乎衡情况。

psgraph, bin（#）

该命令画直方图显示倾向得分的共同取值范围;bin0指定直方图的分组数，默认为20组。

```sql
ssc install psmatch2,replace
use "/Users/zhangyiqun/Downloads/datasets_2e/ldw_exper.dta"
作为参照进行一元回归
reg re78 t,r
引入协变量，进行多元回归
reg re78 t age educ black hisp married re74 re75 u74 u75,r
倾向得分匹配
先将数据随机排序
set seed 10101
gen ranorder=runiform()
sort ranorder
下面进行一对一匹配。由于样本容量并不十分大，进行有放回匹配，且允许并列。
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)n(1)ate ties logit common
使用自助法来得到标准误
set seed 10101
bootstrap r(att)r(atu)r(ate),reps (500):psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome(re78)n(1)ate ties logit common
使用命令pstest来考察此匹配结果是否较好地平衡了数据
quietly psmatch2 t age educ black hisp married re74 re75 u74 u75, outcome(re78)n(1)ate ties logit common
pstest age educ black hisp married re74 re75 u74 u75,both graph
画条形图来显示倾向得分的共同取值范围
psgraph
进行近邻匹配
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)n(4)ate ties logit common quietly
进行卡尺内一对四匹配
sum _pscore
dis 0.25*r(sd)
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)n(4)cal(0.01)ate ties logit common quietly
进行半径（卡尺）匹配
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)radius cal(0.01)ate ties logit common quietly
进行核匹配
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)kernel ate ties logit common quietly
进行局部线性回归匹配（使用默认的核函数与带宽）
psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)llr ate ties logit common quietly
使用自助法以得到自助标准误
set seed 10101
bootstrap r(att) r(atu) r(ate),reps (500):psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)llr ate ties logit common quietly
进行样条匹配（同样使用自助法计算标准误）
net install snp7_1.pkg
set seed 10101
bootstrap r(att)r(atu)r(ate),reps (500):psmatch2 t age educ black hisp married re74 re75 u74 u75,outcome (re78)spline ate ties logit common quietly
进行马氏匹配，并使用Adabie and Imbens(2006)提供的异方差稳健标准误
psmatch2 t,outcome(re78)mahal(age educ black hisp married re74 re75 u74 u75)n(4)ai(4)ate
```