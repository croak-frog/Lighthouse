# Leetcode

# `pandas.melt()`

`pandas.melt()` 是 `pandas` 提供的一种函数，用来将宽格式（wide format）数据转换为长格式（long format）。与 `pivot()` 相对，`melt()` 可以将原本分散在多个列中的数据“压缩”到一列中，使其更加适合做数据分析和可视化。

### `melt()` 的典型用途：

当你有多个列包含相似类型的测量值时，通常需要将这些列转变为行，使得列名变为变量的一部分，而这些列的值则转化为某一列。这有助于更好地处理和分析数据，尤其是在数据可视化或与其他长格式数据集合合并时。

### 基本语法：

```python
pd.melt(frame, id_vars=None, value_vars=None, var_name=None, value_name='value', col_level=None, ignore_index=True)

```

- `frame`：要进行转换的 `DataFrame`。
- `id_vars`：不需要被转换的列，保持不变，这些列会被保留为标识变量。
- `value_vars`：需要被转换的列，这些列的值会合并为一列。如果未指定，默认会将除 `id_vars` 外的所有列进行转换。
- `var_name`：用于存放转换后的列名的名称。默认是 `variable`。
- `value_name`：用于存放转换后的值的列名。默认是 `value`。
- `ignore_index`：默认为 `True`，会忽略原索引，重新生成新的索引。

### `pd.melt()` 的作用：

`melt()` 的主要作用是将多个列中的数值“融化”成两列：一列表示这些列的名称（通常是变量名），另一列表示这些列对应的值。

### 示例：

### 示例 1：简单的 `melt()`

假设你有一个 DataFrame，表示每个城市在不同年份的人口。

```python
import pandas as pd

data = {
    'city': ['New York', 'Los Angeles', 'Chicago'],
    '2010': [8008278, 3792621, 2695598],
    '2020': [8336817, 3967000, 2716000]
}

df = pd.DataFrame(data)
print(df)

```

输出：

```
           city      2010      2020
0     New York  8008278  8336817
1  Los Angeles  3792621  3967000
2      Chicago  2695598  2716000

```

我们希望将城市和年份分别作为变量，并将人口值合并到一列中：

```python
df_melted = pd.melt(df, id_vars=['city'], value_vars=['2010', '2020'], var_name='year', value_name='population')
print(df_melted)

```

输出：

```
           city  year  population
0     New York  2010     8008278
1  Los Angeles  2010     3792621
2      Chicago  2010     2695598
3     New York  2020     8336817
4  Los Angeles  2020     3967000
5      Chicago  2020     2716000

```

### 解释：

- `id_vars=['city']`：`city` 列作为标识变量，不参与列的转换。
- `value_vars=['2010', '2020']`：指定哪些列的值要被融化，这些列会变成一列。
- `var_name='year'`：将 `value_vars` 中的列名转为 `year` 列。
- `value_name='population'`：将这些列的值转换为 `population` 列。

### 示例 2：未指定 `value_vars`

如果你没有指定 `value_vars`，`melt()` 会将除了 `id_vars` 之外的所有列进行转换。

```python
df_melted = pd.melt(df, id_vars=['city'], var_name='year', value_name='population')
print(df_melted)

```

输出：

```
           city  year  population
0     New York  2010     8008278
1  Los Angeles  2010     3792621
2      Chicago  2010     2695598
3     New York  2020     8336817
4  Los Angeles  2020     3967000
5      Chicago  2020     2716000

```

这和上一个结果是一样的，因为 `2010` 和 `2020` 是唯一剩下的列。

### 示例 3：多个 `id_vars` 和 `value_vars`

假设有一个数据集表示多个城市和国家在不同年份的房价：

```python
data = {
    'country': ['USA', 'USA', 'Canada', 'Canada'],
    'city': ['New York', 'Los Angeles', 'Toronto', 'Vancouver'],
    '2010': [500000, 450000, 350000, 400000],
    '2020': [650000, 700000, 550000, 600000]
}

df = pd.DataFrame(data)
print(df)

```

输出：

```
  country         city   2010   2020
0     USA     New York  500000  650000
1     USA  Los Angeles  450000  700000
2  Canada      Toronto  350000  550000
3  Canada    Vancouver  400000  600000

```

我们希望将国家和城市作为标识变量，并将不同年份的房价合并到一列中：

```python
df_melted = pd.melt(df, id_vars=['country', 'city'], var_name='year', value_name='price')
print(df_melted)

```

输出：

```
  country         city  year   price
0     USA     New York  2010  500000
1     USA  Los Angeles  2010  450000
2  Canada      Toronto  2010  350000
3  Canada    Vancouver  2010  400000
4     USA     New York  2020  650000
5     USA  Los Angeles  2020  700000
6  Canada      Toronto  2020  550000
7  Canada    Vancouver  2020  600000

```

### 解释：

- `id_vars=['country', 'city']`：保留 `country` 和 `city` 作为标识变量。
- `value_vars` 未指定，默认将 `2010` 和 `2020` 作为待转换列。
- `var_name='year'` 和 `value_name='price'`：年份列转换为 `year`，房价数据转换为 `price`。

### 示例 4：忽略索引 (`ignore_index`)

有时你可能希望保持或忽略原索引。默认情况下，`melt()` 会生成一个新的索引，原索引会被忽略。

```python
df_melted = pd.melt(df, id_vars=['country', 'city'], var_name='year', value_name='price', ignore_index=False)
print(df_melted)

```

输出：

```
   country         city  year   price
0      USA     New York  2010  500000
1      USA  Los Angeles  2010  450000
2   Canada      Toronto  2010  350000
3   Canada    Vancouver  2010  400000
0      USA     New York  2020  650000
1      USA  Los Angeles  2020  700000
2   Canada      Toronto  2020  550000
3   Canada    Vancouver  2020  600000

```

### 解释：

- `ignore_index=False`：保留原始 DataFrame 的索引。你可以看到新生成的 DataFrame 中，索引重复使用了 `0, 1, 2, 3`。

### 示例 5：处理多级索引

假设你有一个具有多层列标签的 DataFrame，`melt()` 也能处理这种情况。

```python
data = {
    ('population', '2010'): [1000, 1500, 2000],
    ('population', '2020'): [1100, 1600, 2100],
    ('GDP', '2010'): [300, 450, 500],
    ('GDP', '2020'): [350, 500, 600]
}

df = pd.DataFrame(data, index=['USA', 'Canada', 'Mexico'])
print(df)

```

输出：

```
       population         GDP
              2010  2020  2010  2020
USA          1000  1100   300   350
Canada       1500  1600   450   500
Mexico       2000  2100   500   600

```

要使用 `melt()`，你需要指定列级别 (`col_level`) 来决定如何处理多层索引：

```python
df_melted = pd.melt(df, col_level=0, var_name='indicator', value_name='value')
print(df_melted)

```

输出：

```
   indicator  value
0  population   1000
1  population   1500
2  population   2000
3  population   1100
4  population   1600
5  population   2100
6        GDP    300
7        GDP    450
8        GDP    500
9        GDP    350
10       GDP    500
11       GDP    600

```

### 解释：

- `col_level=0`：将多级列标签的第一级别 (`population` 和 `GDP`) 用作 `indicator` 列，实际值存储在 `value` 列中。

### 总结：

- `pd.melt()` 是将宽格式数据转换为长格式数据的工具。
- `id_vars` 参数指定不需要转换的列（保持不变）。
- `value_vars` 参数指定需要转换的列。
- 可以通过 `var_name` 和 `value_name` 来设置新列的名称。
- `melt()` 常用于数据清洗和数据准备阶段，特别是在你需要将列名转化为变量、以及将多个测量值合并为一列时非常有用。

# `pivot()`

`pivot()` 是 pandas 中用于重塑数据的一个函数，它可以将长格式（tidy data）数据转换为宽格式（wide format）数据。在某些情况下，它也类似于 Excel 中的数据透视表功能。通过 `pivot()`，你可以从 DataFrame 中的某些列创建新的索引和列，将特定的数据值分配到新的结构中。

### 基本语法：

```python
DataFrame.pivot(index=None, columns=None, values=None)

```

- `index`: 用作新 DataFrame 的行索引的列名称。
- `columns`: 用作新 DataFrame 的列名称的列名称。
- `values`: 用于填充表格中数值的列名称。

### 主要用途：

`pivot()` 函数通过指定 `index`、`columns` 和 `values` 参数，将数据转换为一种宽格式的表格。它会将一列中的唯一值用作新的列名，将另一列用作行索引。

### 示例：

### 示例 1：简单的 `pivot`

假设我们有一个数据集，表示不同城市、年份和人口的数据：

```python
import pandas as pd

data = {
    'city': ['New York', 'Los Angeles', 'New York', 'Los Angeles'],
    'year': [2010, 2010, 2020, 2020],
    'population': [8008278, 3792621, 8336817, 3967000]
}

df = pd.DataFrame(data)
print(df)

```

输出：

```
           city  year  population
0     New York  2010     8008278
1  Los Angeles  2010     3792621
2     New York  2020     8336817
3  Los Angeles  2020     3967000

```

我们想将 `city` 作为列，`year` 作为行索引，`population` 作为值来进行数据透视：

```python
df_pivot = df.pivot(index='year', columns='city', values='population')
print(df_pivot)

```

输出：

```
city    Los Angeles  New York
year
2010        3792621    8008278
2020        3967000    8336817

```

### 解释：

- `index='year'`: 将 `year` 列作为行索引。
- `columns='city'`: 将 `city` 列的值作为新的列名称。
- `values='population'`: 将 `population` 列的值填入新表中相应的 `year` 和 `city` 的位置。

### 示例 2：多索引的 `pivot`

如果你有一个数据集包含多个属性，可以通过设置多个索引来创建更复杂的数据透视表。

```python
data = {
    'country': ['USA', 'USA', 'Canada', 'Canada'],
    'city': ['New York', 'Los Angeles', 'Toronto', 'Vancouver'],
    'year': [2010, 2010, 2020, 2020],
    'population': [8008278, 3792621, 2731571, 631486]
}

df = pd.DataFrame(data)
print(df)

```

输出：

```
  country         city  year  population
0     USA     New York  2010     8008278
1     USA  Los Angeles  2010     3792621
2  Canada      Toronto  2020     2731571
3  Canada    Vancouver  2020      631486

```

假设我们想用 `country` 和 `year` 作为行索引，`city` 作为列，`population` 作为值：

```python
df_pivot = df.pivot(index=['country', 'year'], columns='city', values='population')
print(df_pivot)

```

输出：

```
city                Los Angeles  New York     Toronto  Vancouver
country year
Canada  2020                NaN       NaN   2731571.0   631486.0
USA     2010          3792621.0  8008278.0        NaN        NaN

```

### 解释：

- `index=['country', 'year']`: 将 `country` 和 `year` 列作为复合行索引。
- `columns='city'`: 将 `city` 列的值用作新的列名称。
- `values='population'`: 填充 `population` 列的数据到新表中。

注意，某些组合（如加拿大和 2010 年）在表中不存在，因此会用 `NaN` 填充。

### 注意事项：

1. **`pivot()` 不能处理重复的数据**：
如果数据集中某些 `index` 和 `columns` 的组合有多个值，会报错。如果出现这种情况，可以使用 `pivot_table()`，它允许聚合重复数据。

### 示例：重复值引发的错误

```python
data = {
    'city': ['New York', 'Los Angeles', 'New York', 'Los Angeles'],
    'year': [2010, 2010, 2010, 2010],
    'population': [8008278, 3792621, 8336817, 3967000]
}

df = pd.DataFrame(data)
df.pivot(index='year', columns='city', values='population')

```

这会引发 `ValueError: Index contains duplicate entries`，因为在 2010 年，`New York` 和 `Los Angeles` 都有重复的值。

### 解决方案：使用 `pivot_table()`

`pivot_table()` 可以处理重复的索引和列组合，它允许通过聚合函数来解决重复值。

### 示例：

```python
df_pivot = df.pivot_table(index='year', columns='city', values='population', aggfunc='mean')
print(df_pivot)

```

这样，你可以通过指定 `aggfunc`（如 `mean`、`sum` 等）来处理重复值。

### 2. **使用 `pivot()` 创建宽表的局限性**：

- `pivot()` 适合在数据中没有重复索引和列组合的情况下使用。
- 如果数据具有重复的索引-列组合，建议使用 `pivot_table()`，它功能更强大并且可以处理重复数据。

### 3. **`pivot_table()` 和 `pivot()` 的区别**：

- `pivot()`：要求 `index` 和 `columns` 的组合是唯一的，否则会报错。
- `pivot_table()`：允许你通过聚合函数（如 `sum`, `mean`）来解决重复数据的情况，功能更强大。

### 总结：

- **`pivot()`**：将长格式数据转换为宽格式数据，将列值转为行索引或列标签。
- **`pivot_table()`**：功能类似于 `pivot()`，但可以处理重复的索引和列组合，并允许进行聚合操作。

# `pandas.pivot_table()`

`pandas.pivot_table()` 是一个非常灵活且功能强大的函数，用于对数据进行聚合和透视操作。与 `pivot()` 函数不同的是，`pivot_table()` 可以处理重复的索引和列组合，并允许通过指定聚合函数来对数据进行汇总或计算，类似于 Excel 中的数据透视表功能。

### 基本语法：

```python
pd.pivot_table(data, values=None, index=None, columns=None, aggfunc='mean', fill_value=None, margins=False, margins_name='All', dropna=True, observed=False)

```

- `data`: 要进行透视的数据集，即 `DataFrame`。
- `values`: 要进行聚合的列。如果未指定，则默认对所有数值型数据进行聚合。
- `index`: 用作新 `DataFrame` 行索引的列或列的组合。
- `columns`: 用作新 `DataFrame` 列索引的列或列的组合。
- `aggfunc`: 用于聚合的函数或函数列表，默认为 `'mean'`。可以是常见的聚合函数，如 `'sum'`, `'mean'`, `'count'`, `'min'`, `'max'`，也可以是用户自定义函数。
- `fill_value`: 当数据缺失时，用这个值进行填充。
- `margins`: 如果为 `True`，将会添加汇总行和列（类似于 Excel 中的总计）。
- `margins_name`: 汇总行和列的名称，默认为 `'All'`。
- `dropna`: 默认 `True`，会删除全为 `NaN` 的列。
- `observed`: 当 `index` 或 `columns` 是分类类型时，仅包含出现过的分类。

### 用法详解及示例：

### 示例 1：基础透视表

假设有以下 `DataFrame`，表示销售数据：

```python
import pandas as pd

data = {
    'Date': ['2021-01-01', '2021-01-02', '2021-01-02', '2021-01-03'],
    'City': ['New York', 'Los Angeles', 'New York', 'Los Angeles'],
    'Sales': [100, 150, 200, 130],
    'Cost': [70, 90, 120, 80]
}

df = pd.DataFrame(data)
print(df)

```

输出：

```
         Date         City  Sales  Cost
0  2021-01-01     New York    100    70
1  2021-01-02  Los Angeles    150    90
2  2021-01-02     New York    200   120
3  2021-01-03  Los Angeles    130    80

```

我们可以创建一个透视表来总结城市的销售和成本数据，使用 `City` 作为行索引，`Date` 作为列索引，`Sales` 和 `Cost` 作为需要聚合的数值列：

```python
pivot = pd.pivot_table(df, values=['Sales', 'Cost'], index='City', columns='Date', aggfunc='sum')
print(pivot)

```

输出：

```
              Cost                 Sales
Date     2021-01-01 2021-01-02 2021-01-03 2021-01-01 2021-01-02 2021-01-03
City
Los Angeles      NaN       90.0       80.0       NaN      150.0      130.0
New York        70.0      120.0        NaN     100.0      200.0        NaN

```

### 解释：

- `index='City'`：将城市列作为行索引。
- `columns='Date'`：将日期列作为列索引。
- `values=['Sales', 'Cost']`：指定需要聚合的值列为销售额和成本。
- `aggfunc='sum'`：对数据进行求和聚合。

### 示例 2：多个索引和列

你可以在透视表中使用多个索引或列来创建更复杂的结构。例如，假设你想根据城市和日期进行汇总，并将 `Sales` 和 `Cost` 数据分类显示：

```python
pivot = pd.pivot_table(df, values=['Sales', 'Cost'], index=['City', 'Date'], aggfunc='sum')
print(pivot)

```

输出：

```
                         Cost  Sales
City       Date
Los Angeles 2021-01-02   90.0  150.0
            2021-01-03   80.0  130.0
New York    2021-01-01   70.0  100.0
            2021-01-02  120.0  200.0

```

### 解释：

- `index=['City', 'Date']`：将 `City` 和 `Date` 同时作为行索引，显示更加详细的信息。
- `aggfunc='sum'`：对 `Sales` 和 `Cost` 进行求和聚合。

### 示例 3：使用多个聚合函数

你可以通过传递一个函数列表给 `aggfunc`，来对数据应用多个聚合函数。

```python
pivot = pd.pivot_table(df, values='Sales', index='City', columns='Date', aggfunc=['sum', 'mean'])
print(pivot)

```

输出：

```
              sum                mean
Date     2021-01-01 2021-01-02 2021-01-03 2021-01-01 2021-01-02 2021-01-03
City
Los Angeles      NaN     150.0     130.0        NaN     150.0     130.0
New York       100.0     200.0       NaN      100.0     200.0       NaN

```

### 解释：

- `aggfunc=['sum', 'mean']`：分别计算 `Sales` 列的总和和平均值。

### 示例 4：填充缺失值 (`fill_value`)

有时透视表中会有缺失值 (`NaN`)，因为某些索引组合没有数据。你可以使用 `fill_value` 参数来填充这些缺失值。

```python
pivot = pd.pivot_table(df, values='Sales', index='City', columns='Date', aggfunc='sum', fill_value=0)
print(pivot)

```

输出：

```
Date        2021-01-01  2021-01-02  2021-01-03
City
Los Angeles         0         150         130
New York          100         200           0

```

### 解释：

- `fill_value=0`：将缺失值用 0 进行填充。

### 示例 5：添加汇总行和列 (`margins`)

通过设置 `margins=True`，可以为透视表添加汇总行和列，类似于 Excel 中的数据透视表功能。

```python
pivot = pd.pivot_table(df, values='Sales', index='City', columns='Date', aggfunc='sum', margins=True, margins_name='Total')
print(pivot)

```

输出：

```
Date        2021-01-01  2021-01-02  2021-01-03  Total
City
Los Angeles         0         150         130    280
New York          100         200           0    300
Total             100         350         130    580

```

### 解释：

- `margins=True`：添加汇总行和列，计算行和列的总和。
- `margins_name='Total'`：汇总行和列的名称为 `Total`。

### 示例 6：计算频次 (`count`)

你可以使用 `aggfunc='count'` 来统计每个索引组合中出现的记录数量。

```python
pivot = pd.pivot_table(df, values='Sales', index='City', columns='Date', aggfunc='count', fill_value=0)
print(pivot)

```

输出：

```
Date        2021-01-01  2021-01-02  2021-01-03
City
Los Angeles         0           1           1
New York            1           1           0

```

### 解释：

- `aggfunc='count'`：统计 `Sales` 列中每个 `City` 和 `Date` 组合的记录数量。

### 示例 7：使用自定义聚合函数

你还可以传递自定义的聚合函数来对数据进行复杂的计算。

```python
import numpy as np

# 自定义函数：计算数据的标准差
pivot = pd.pivot_table(df, values='Sales', index='City', columns='Date', aggfunc=np.std, fill_value=0)
print(pivot)

```

输出：

```
Date        2021-01-01  2021-01-02  2021-01-03
City
Los Angeles       0.0         0.0         0.0
New York          0.0         0.0         0.0

```

### 解释：

- `aggfunc=np.std`：使用 `numpy` 中的标准差函数 `std` 对 `Sales` 列进行聚合计算。

### 总结：

`pd.pivot_table()` 是一个强大的数据透视表工具，允许你根据不同的索引和列对数据进行分组和聚合。与 `pivot()` 不同，`pivot_table()` 可以处理重复值，并支持多种聚合函数和自定义聚合逻辑。常用的参数和功能包括：

- `index` 和 `columns`：定义行索引和列索引。
- `values`：需要聚合的列。
- `aggfunc`：用于聚合的函数，可以是 `sum`, `mean`, `count`, 自定义函数等。
- `fill_value`：填充缺失值。
- `margins`：添加汇总行和列，用于计算总计。

# python中merge和concat的区别

在 Python 中，`pandas` 提供了两种用于合并数据框的主要方法：`merge()` 和 `concat()`。虽然它们都用于合并 `DataFrame`，但它们的用途和工作方式有很大的不同。

### 1. `merge()` 的用途和特点

`merge()` 类似于 SQL 中的 `JOIN` 操作，用于根据某些列的值将两个 `DataFrame` 进行合并。你可以通过指定公共列来连接两个数据框，并且可以控制合并的方式（如 `inner`、`outer`、`left`、`right`）。

### 语法：

```python
pd.merge(left, right, how='inner', on=None, left_on=None, right_on=None)

```

- **left** 和 **right**：要合并的两个 `DataFrame`。
- **how**：控制连接方式，有以下几种：
    - `'inner'`：交集，默认值，只保留匹配到的行。
    - `'outer'`：并集，保留所有行，不匹配的部分会填充为 `NaN`。
    - `'left'`：左连接，保留左边表的所有行。
    - `'right'`：右连接，保留右边表的所有行。
- **on**：要连接的公共列名，如果两个 `DataFrame` 中有相同列，可以直接使用 `on` 参数。
- **left_on** 和 **right_on**：如果两个 `DataFrame` 中用于连接的列名不同，可以分别使用 `left_on` 和 `right_on` 指定列。

### 示例：

```python
import pandas as pd

df1 = pd.DataFrame({
    'customer_id': [1, 2, 3],
    'customer_name': ['Alice', 'Bob', 'Charlie']
})

df2 = pd.DataFrame({
    'customer_id': [1, 2, 4],
    'order_id': [101, 102, 103]
})

# 合并两个表，基于 'customer_id' 列进行 inner join（默认）
merged_df = pd.merge(df1, df2, on='customer_id')
print(merged_df)

```

输出：

```
   customer_id customer_name  order_id
0            1         Alice       101
1            2           Bob       102

```

### 解释：

- `pd.merge(df1, df2, on='customer_id')`：根据 `customer_id` 列的值进行连接，结果保留了 `customer_id` 在两个表中都有的记录。
- **inner join**：只有两张表中都有匹配值的行被保留下来。

### 2. `concat()` 的用途和特点

`concat()` 用于在**行或列**方向上拼接多个 `DataFrame`，它不需要指定公共列或索引。你可以简单地把 `concat()` 理解为“堆叠”操作。

### 语法：

```python
pd.concat(objs, axis=0, join='outer', ignore_index=False)

```

- **objs**：要拼接的多个 `DataFrame`，可以是列表或字典。
- **axis**：控制拼接的方向，`0` 表示在行方向拼接（垂直拼接），`1` 表示在列方向拼接（水平拼接）。
- **join**：控制拼接时的连接方式，类似 `merge()` 中的 `how` 参数。`outer` 表示保留所有数据，`inner` 表示取交集。
- **ignore_index**：如果为 `True`，拼接后重新生成索引。

### 示例：

```python
import pandas as pd

df1 = pd.DataFrame({
    'customer_id': [1, 2, 3],
    'customer_name': ['Alice', 'Bob', 'Charlie']
})

df2 = pd.DataFrame({
    'customer_id': [4, 5],
    'customer_name': ['David', 'Eve']
})

# 垂直拼接
concat_df = pd.concat([df1, df2], ignore_index=True)
print(concat_df)

```

输出：

```
   customer_id customer_name
0            1         Alice
1            2           Bob
2            3       Charlie
3            4         David
4            5           Eve

```

### 解释：

- `pd.concat([df1, df2], ignore_index=True)`：将两个数据框按行拼接（垂直拼接），并重新生成索引。
- **垂直拼接**：没有指定任何列匹配，而是直接在行上堆叠数据。

### `merge()` 和 `concat()` 的主要区别

| 特性 | `merge()` | `concat()` |
| --- | --- | --- |
| 用途 | 类似 SQL 中的 `JOIN`，根据某些列连接数据框 | 将多个数据框在行或列方向上堆叠（拼接） |
| 是否需要公共列 | 需要至少一个公共列，或通过 `left_on`/`right_on` 指定 | 不需要公共列，直接拼接 |
| 控制拼接方式 | 可以通过 `how='inner'/'outer'/'left'/'right'` 控制 | 通过 `axis=0/1` 控制垂直或水平拼接 |
| 典型应用场景 | 数据库风格的表连接操作 | 将多个数据框连接为一个，进行批量操作 |
| 是否能自动调整列名 | 列名需要显式匹配 | 如果列名不匹配，会产生 `NaN` 或重复列 |
| 拼接方向 | 只能通过公共列进行“水平”连接 | 可以进行“水平”或“垂直”拼接 |

### 使用场景：

1. **使用 `merge()` 的场景**：
    - 需要根据公共的列连接多个表格。
    - 类似 SQL 中 `JOIN` 操作的数据分析场景。
    - 当你需要从多个表中汇总数据，并且它们有共享键（如主键和外键）。
2. **使用 `concat()` 的场景**：
    - 需要简单地拼接多个表，按行或按列堆叠。
    - 将数据集追加或分片数据汇总到一个数据集。
    - 当你不关心连接的公共列，只需要将数据整合成一个表。

### 总结：

- **`merge()`**：用于根据某些条件合并多个数据集，类似于 SQL 中的 `JOIN` 操作。需要有明确的列来连接数据框，支持复杂的连接方式。
- **`concat()`**：用于将多个数据集按行或列拼接在一起，更像是一种简单的“堆叠”操作，不需要指定连接条件，主要用于数据整合。