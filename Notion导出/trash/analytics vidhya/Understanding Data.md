# Understanding Data

## DIfferent variable Datatypes

```mermaid
mindmap
Data types
	Qualitative Data
		norminal data
			example
				gender
				hair color
				Marital status
			pie 
			bar 
		ordinal data
			example
				ranking of users in a competition
				economic status 
				Rating of a product taken by the company on a scale of 1—10
	quantitative data
		discrete data
			example
				The number of students in a class
				The number of workers in a company
				The number of test questions you answered correctly
			bar
		continuous data
			exampe
				The amount of time required to complete a project
				The height of children
				The speed of cars
			bar
		interval data
		retio data
			
				
```

![Untitled](../../attachments/b562efe5-374f-4815-8d00-87db6bd2addc/Untitled.png)

![Untitled](../../attachments/8ceeba93-4162-4eca-b7db-ce36e74327fd/Untitled.png)

![Untitled](../../attachments/fc9ec81b-4548-43c4-b7c9-4389496ac43c/Untitled.png)

![Untitled](../../attachments/186298ce-16df-4a1c-bfdd-19eacfa82f43/Untitled.png)

![Untitled](../../attachments/e46c0e0f-084f-4f01-9891-acee0d887626/Untitled.png)

## the measure of central tendencies

```mermaid
mindmap
continuous variable
	population
		parameter
	sample
		statistic
	the measure of central tendencies
		mean
			advantages 
				easiest to measure
				easier to compute
			disadvantage
				heavily affected by the outlier
		median
			advantage
				Higher resistance to outlier as compared to mean
			disadvantage
				Data needs to be ordered either in ascending or descending order
		mode
			advantage
				Higher resistance to outlier as compared to mean and median			
			disadvantage
				Difficult to determine if data has more than 1 mode
```

## **Dispersion of Data : Range, IQR, Variance, Standard Deviation**

```mermaid
mindmap
dispersion of data
	range
		influence by outliers
	interquartile range（IQR）
		ascending
		not influence by outliers
		box plot
		formula to find outlier
			[Q1 – 1.5 * IQR, Q3 + 1.5 * IQR]
	variance
	standard deviation
	Mean absolute deviation (MAD)
	Degree of Freedom (DOF)
		DOF means how many values are free to vary
	
```

![Untitled](../../attachments/e044ae3c-145c-4304-926e-2deb9fd2049d/Untitled.png)

***68 % of values lie within 1 standard deviation.***

***95 % of values lies within 2 standard deviation.***

***99.7 % of values lie within 3 standard deviation.***

![Untitled](../../attachments/8964427c-b3b5-44c3-9de8-d926b61b5c4a/Untitled.png)

## 数据可视化

数据可视化的目的是要帮助我们了解数据的集中趋势、离散程度、分布形态以及进行异常值检测。

可视化连续变量

散点图：

散点图可以帮助我们了解变量间的关系。

散点图的画法：

```python
plt.scatter(x,y)
sbs.scatterplot(x,y,hue)
```

lineplot画法

```python
fig=sns.lineplot(x,y,markevery,marker,hue,data)
fig.set(xlabel='')
```

![Untitled](../../attachments/1085b42a-aff6-4cd2-8d86-ffd9cc192cf6/Untitled.png)

swarmplot

可以清晰看见数据的中值。

```python
sns.swarmplot(x,y)
```

直方图

可以查看整个数据集的形状和分布

```python
plt.hist()
sns.distplot(xxx,kde=False,color,bins)
```

kdeplot

更加平滑展现分布

```python
sns.kdeplot(x,shade)
```

box plot

展现数据分布

```python
plt.figure
plt.title
plt.boxplot(x,labels=[])
sns.boxplot(x,y,data)
```

可视化分类变量

条形图

```python
sns.countplot(x)
```

饼图

```python
plt.pie(df['variety'].value_counts(),autopct='%.3f',labels=[],fill)
```

## 处理连续变量的方法

```mermaid
mindmap
deal with Continuous Variables
	分箱
		容易分析和解释
		会导致信息丢失
	标准化
	偏态分布变换
		Log、1/x、sqrt、exp、Box—cox、power
	异常值处理
		1%
		boxplot
	PCA（主成分分析）
	因子分析
	time to date
```

## 正态分布

```mermaid
mindmap
正态分布
	偏态分布
		左偏
		右偏
	检验正态性
		直方图（hist）
		kde图
		Q_Q Plot
		偏度和峰度
			偏度
				偏度可以告诉我们异常值的方向
				偏度系数
			峰度

```

左偏（负偏）

![Untitled](../../attachments/d5630091-3981-4a4d-b222-079c137c8d16/Untitled.png)

右偏（正偏）

![Untitled](../../attachments/80fcb373-6ec6-4aed-8614-3fb337f5633e/Untitled.png)

![Untitled](../../attachments/3b70546f-6048-4e87-ac65-a23e3e49390b/Untitled.png)

![Untitled](../../attachments/51dbb956-901b-472a-8df2-3297e28396a2/Untitled.png)

在 Q-Q Plot 中，首先从样本数据中提取出一些特定的分位数（quantile），然后将这些分位数与相应的理论分位数进行比较。如果样本数据与理论分布相似，那么数据点将沿着一条近似直线排列，否则数据点将偏离直线。

对于正态分布的 Q-Q Plot，x 轴表示理论分位数，y 轴表示样本数据的分位数。如果样本数据与正态分布接近，数据点将大致位于一条直线上。如果数据点向上偏离直线，则表示样本数据在尾部比正态分布更大；如果数据点向下偏离直线，则表示样本数据在尾部比正态分布更小。

偏度系数：

1. 使用mode的皮尔逊偏度系数。**SK1= 平均值-众数/ sd**
    
    ，其中 sd 是样本的标准差。
    
2. 使用中位数的皮尔逊偏度系数。**SK2=3(平均值-中位数)/sd**
    
    ，其中 sd 是样本的标准差。一般在mode未知时使用。
    

## 不同的概率分布函数

概率密度函数（PDF）

![Untitled](../../attachments/0aafd580-eb34-4130-b643-e1dd03cbc557/Untitled.png)

**概率质量函数 (PMF)**

![Untitled](../../attachments/28d92f1c-ed15-421c-8d1a-37cf57d307f7/Untitled.png)

**累积分布函数 (CDF)**

![Untitled](../../attachments/4fd6adc6-43f0-41d6-a3c3-9d96d4525846/Untitled.png)

```mermaid
mindmap
分布的类型
	分布函数的类型
		概率密度函数PDF
		概率质量函数PMF
		累计分布函数CDF
	
			
	
```

```mermaid
mindmap
离散分布
	均匀分布
		X~U(a,b)
		均值:a+b/2
		方差:n^2—1/12
	二项分布
		n次独立实验中成功次数的分布
		X ~ B(n, p)
		平均值 = np
		方差 = npq
	伯努利分布
		X ~ B(1, p)
	泊松分布
		X ~ P o ( λ )
		在固定时间间隔内发生给定数量的事件的概率。
		例子
			某一天餐厅的就餐人数。
			呼叫中心每小时的通话次数。
		均值=方差=λ
	超几何分布
		由有限个物件中抽出n个物件，成功抽出k次指定种类的物件的概率
	多项式分布
		多项分布描述了具有多种可能结果的随机变量（多个二项分布）
```

```mermaid
mindmap
连续分布
	正态分布
		连续随机变量取实值的概率
		X ~ N ( μ,  σ 2 )
		例子
			人的身高
			学生的考试成绩
			智商分数
		平均值 = μ
		方差 = σ 2
	T分布
		X~t(k)
		如果样本量为n，则k=n—1
		随着自由度增加，t分布趋于正态分布
		t 分布可用于假设检验（检验两个样本平均值之间是否存在显着差异）
	卡方分布
		X~χ 2 (k)
		求 t 分布的 2 次方即可得到卡方分布
		用于假设检验、计算置信区间以及拟合优度
		平均值 = k
		方差 = 2k
```

![Untitled](../../attachments/66561913-d298-4fe2-9dc3-874f75f8ae2d/Untitled.png)