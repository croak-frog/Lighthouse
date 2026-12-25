# SQL高频面试题

## 1、**讲一下Union和Join的区别**

UNION是两张表进行上下拼接，产生的两个记录集(字段要一样的)并在一起，成为一个新的记录集，分为UNION和UNION ALL两种方法；

union进行并集操作时不包括重复行，同时进行默认规则的排序。

union all进行并集操作时包括重复行，不进行排序。

JOIN 是两张表进行左右连接，条件匹配的记录将合并产生一个记录集，有LEFT JOIN、RIGHT JOIN、INNER JOIN、OUTER JOIN等多种方法。

## 2、**说一下SQL窗口函数并举例**

1.窗口函数
窗口函数和普通聚合函数的区别：
①聚合函数是将多条记录聚合为⼀条；窗⼝函数是每条记录都会执行，有几条记录执行完还是几条。
②聚合函数也可以⽤于窗⼝函数。
原因就在于窗⼝函数的执⾏顺序（逻辑上的）是在FROM，JOIN，WHERE， GROUP BY，HAVING之后，在ORDER BY，LIMIT，SELECT DISTINCT之前。它执⾏时GROUP BY的聚合过程已经完成了，所以不会再产⽣数据聚合。
注:窗口函数是在where之后执行的，所以如果where子句需要用窗口函数作为条件，需要多⼀层查询，在子查询外面进行,例如:
select user_id,avg(diff) from (         select user_id,lead(log_time)over(partition user_id order by log_time) - log_time as diff         from user_log )t where datediff(now(),t.log_time)<=30 group by user_id

2.窗口函数的基本用法：
over关键字用来指定函数执⾏的窗⼝范围,若后⾯括号中什么都不写,则意味着窗口包含满足WHERE条件的所有行，窗口函数基于所有行进行计算；如果不为空,则⽀持以下4中语法来设置窗⼝。
①window_name:给窗口指定⼀个别名。如果SQL中涉及的窗口较多,采用别名可以看起来更清晰易读
②partition by子句：窗口按照哪些字段进⾏分组,窗⼝函数在不同的分组上分别执⾏
③order by子句：按照哪些字段进⾏排序,窗⼝函数将按照排序后的记录顺序进⾏编号
④frame子句：frame是当前分区的⼀个子集,子句⽤来定义子集的规则,通常⽤来作为滑动窗⼝使⽤

3.（⾯试考点）序号函数:row_number(),rank(),dense_rank()的区别

ROW_NUMBER():顺序排序——1、2、3
RANK():并列排序，跳过重复序号——1、1、3
DENSE_RANK():并列排序，不跳过重复序号——1、1、2

4.分布函数:percent_rank(),cume_dist()
percent_rank(): 每⾏按照公式 (rank-1) / (rows-1) 进⾏计算。其中，rank为RANK()函数产⽣的序号，rows 为当前窗⼝的记录总⾏数

- -给窗口指定别名：WINDOW w AS(PARTITION BY stu_id ORDER BY score) rows =5 mysql> SELECT -> RANK() OVER w AS rk, -> PERCENT_RANK()OVER w AS prk, -> stu_id,lesson_id,score -> FROM t_score -> WHERE stu_id=1 -> WINDOW w AS (PARTITION BY stu_id ORDER BY score) -> ; +----+-----+--------+-----------+-------+ | rk | prk | stu_id | lesson-id | score | +----+-----+--------+-----------+-------+ | 1 | 0 | 1 | L003 | 79 | | 2 | 0.25| 1 | L002 | 86 | | 3 | 0.5| 1 | L004 | 88 | | 4 | 0.75| 1 | L005 | 98 | | 5 | 0.75| 1 | L001 | 98 | +----+-----+--------+-----------+-------+

cume_dist(): 分组内⼩于、等于当前rank值的⾏数/分组内总⾏数
eg:查询⼩于等于当前成绩（score）的⽐例

- -cd1: 没有区分，则所有数据均为一组，总行数为8 --cd2: 按照lesson_id分成了两组，行数各为4 mysql> SELECT stu_id,lesson_id,score -> CUME_DIST() OVER (ORDER BY score) AS cd1, -> CUME_DIST() OVER (PARTITION BY lesson_id ORDER BY score) AS cd2 -> FROM t_score -> WHERE lesson_id IN('L001','L002') -> ; +--------+-----------+-------+-------+------+ | stu_id | lesson_id | score | cd1 | cd2 | +--------+-----------+-------+-------+------+ | 2 | L001 | 84 | 0.125 | 0.25 | | 1 | L001 | 98 | 0.75 | 0.5 | | 4 | L001 | 99 | 0.875 | 0.75 | | 3 | L001 | 100 | 1 | 1 | | 1 | L001 | 86 | 0.25 | 0.25 || 4 | L002 | 88 | 0.375 | 0.5 | | 2 | L002 | 90 | 0.5 | 0.75 | | 3 | L002 | 91 | 0.625 | 1 | +--------+-----------+-------+-------+------+

5.前后函数:lag(expr,n),lead(expr,n)
用途：返回位于当前行的前n行（ LAG(expr,n) ）或后n⾏ （ LEAD(expr,n) ）的expr的值
应用场景：查询前1名同学的成绩和当前同学成绩的差值

mysql> SELECT stu_id,lesson_id,scire,pre_score             -> score-pre_score AS diff             -> FROM(             ->     SELECT stu_id,lesson_id,score             ->     LAG(score,1) OVER w AS pre_score              ->     FROM t_score               ->     WHERE lesson_id IN('L001','L002')               ->     WINDOW w AS (PARTITION BY lesson_id ORDER BY score)) t               -> ;

6.头尾函数：FIRST_VALUE(expr),LAST_VALUE(expr)
⽤途：返回第⼀个（ FIRST_VALUE(expr) ）或最后⼀个（ LAST_VALUE(expr) ）expr的值
应用场景：截⽌到当前成绩，按照⽇期排序查询第1个和最后1个同学的分数

## 3、SQL的执行顺序

[SQL的执行顺序_不想做靓仔的博客-CSDN博客_sql执行顺序](https://blog.csdn.net/dz77dz/article/details/115111559)

![Untitled](../../attachments/118fa223-9255-439f-8bb7-866ed318dabd/Untitled.png)

![Untitled](../../attachments/02c72760-ce09-4e0f-9a3e-d7fb5fc15393/Untitled.png)

从这个顺序中我们可以发现，所有的查询语句都是从 **FROM** 开始执行的。在实际执行过程中，每个步骤都会为下一个步骤生成一个虚拟表，这个虚拟表将作为下一个执行步骤的输入。 接下来，我们详细的介绍下每个步骤的具体执行过程。

# **1 FROM 执行笛卡尔积**

FROM 才是 SQL 语句执行的第一步，并非 SELECT 。对FROM子句中的前两个表执行笛卡尔积(交叉联接），生成虚拟表VT1，获取不同数据源的数据集。
**FROM子句执行顺序为从后往前、从右到左**，FROM 子句中写在最后的表(基础表 driving table)将被最先处理，即最后的表为驱动表，当FROM 子句中包含多个表的情况下，我们需要选择数据最少的表作为基础表。

# **2 ON 应用ON过滤器**

对虚拟表**VT1** 应用ON筛选器，ON 中的逻辑表达式将应用到虚拟表 **VT1**中的各个行，筛选出满足ON 逻辑表达式的行，生成虚拟表 **VT2**

# **3 JOIN 添加外部行**

如果指定了OUTER JOIN保留表中未找到匹配的行将作为外部行添加到虚拟表 **VT2**，生成虚拟表 **VT3**。保留表如下：

- LEFT OUTER JOIN把左表记为保留表
- RIGHT OUTER JOIN把右表记为保留表
- FULL OUTER JOIN把左右表都作为保留表

在虚拟表 **VT2**表的基础上添加保留表中被过滤条件过滤掉的数据，非保留表中的数据被赋予NULL值，最后生成虚拟表 **VT3**。
如果FROM子句包含两个以上的表，则对上一个联接生成的结果表和下一个表重复执行步骤1~3，直到处理完所有的表为止。

# **4 WHERE 应用WEHRE过滤器**

对虚拟表 **VT3**应用WHERE筛选器。根据指定的条件对数据进行筛选，并把满足的数据插入虚拟表 **VT4**。

- 由于数据还没有分组，因此现在还不能在WHERE过滤器中使用聚合函数对分组统计的过滤。
- 同时，由于还没有进行列的选取操作，因此在SELECT中使用列的别名也是不被允许的。

# **5 GROUP BY 分组**

按GROUP BY子句中的列/列表将虚拟表 **VT4**中的行唯一的值组合成为一组，生成虚拟表**VT5**。如果应用了GROUP BY，那么后面的所有步骤都只能得到的虚拟表VT5的列或者是聚合函数（count、sum、avg等）。原因在于最终的结果集中只为每个组包含一行。

同时，从这一步开始，后面的语句中都可以使用SELECT中的别名。

# **6 AGG_FUNC 计算聚合函数**

计算 max 等聚合函数。SQL Aggregate 函数计算从列中取得的值，返回一个单一的值。常用的 Aggregate 函数包涵以下几种：

- AVG：返回平均值
- COUNT：返回行数
- FIRST：返回第一个记录的值
- LAST：返回最后一个记录的值
- MAX： 返回最大值
- MIN：返回最小值
- SUM： 返回总和

# **7 WITH 应用ROLLUP或CUBE**

对虚拟表 **VT5**应用ROLLUP或CUBE选项，生成虚拟表 **VT6**。

CUBE 和 ROLLUP 区别如下：

- CUBE 生成的结果数据集显示了所选列中值的所有组合的聚合。
- ROLLUP 生成的结果数据集显示了所选列中值的某一层次结构的聚合。

# **8 HAVING 应用HAVING过滤器**

对虚拟表VT6应用HAVING筛选器。根据指定的条件对数据进行筛选，并把满足的数据插入虚拟表VT7。

**HAVING** 语句在SQL中的主要作用与**WHERE**语句作用是相同的，但是**HAVING**是过滤聚合值，在 SQL 中增加 HAVING 子句原因就是，WHERE 关键字无法与聚合函数一起使用，HAVING子句主要和GROUP BY子句配合使用。

# **9 SELECT 选出指定列**

将虚拟表 **VT7**中的在SELECT中出现的列筛选出来，并对字段进行处理，计算SELECT子句中的表达式，产生虚拟表 **VT8**。

# **10 DISTINCT 行去重**

将重复的行从虚拟表 **VT8**中移除，产生虚拟表 **VT9**。DISTINCT用来删除重复行，只保留唯一的。

# **11 ORDER BY 排列**

将虚拟表 **VT9**中的行按ORDER BY 子句中的列/列表排序，生成游标 **VC10** ，注意不是虚拟表。因此使用 ORDER BY 子句查询不能应用于表达式。同时，ORDER BY子句的执行顺序为从左到右排序，是非常消耗资源的。

# **12 LIMIT/OFFSET 指定返回行**

从VC10的开始处选择指定数量行，生成虚拟表 **VT11**，并返回调用者。

## 4.**说一下SQL窗口函数并举例**

## 5.