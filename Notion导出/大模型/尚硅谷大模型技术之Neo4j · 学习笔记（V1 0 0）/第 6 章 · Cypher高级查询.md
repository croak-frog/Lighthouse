# 第 6 章 · Cypher高级查询

> [!note] 🎯 **本章导读**：本章介绍 Cypher 高级查询：数据准备、过滤、排序、分页、聚合、联合查询、子查询与高级模式匹配。

Cypher 支持多种高级查询功能，用于增强数据筛选、排序、分页、统计、合并等能力，帮助我们更灵活地从图中提取和处理数据。本章将介绍 MATCH 语句常用的组合方式与增强用法。

## 6.1 数据准备

为了更好地理解 Cypher 的高级查询功能，我们需要在图数据库中预先构建一套示例数据集。该数据集围绕“人物-电影”构建图模型，模拟了导演、演员、电影之间的真实关系，并引入社交网络中的“关注”关系。数据模型如下图所示：

![neo4j-9c4f37894794.webp](../../attachments/98428427-1be7-4965-9b12-5d4c4b8c66a8/neo4j-9c4f37894794.webp)

```
// =======================
// 清空旧数据
// =======================
MATCH (n) DETACH DELETE n;

// =======================
// 创建人物节点（9人）
// =======================
CREATE
  (:Person {name:'张艺谋', birth:'1951-11-14'}),
  (:Person {name:'陈凯歌', birth:'1952-08-12'}),
  (:Person {name:'巩俐', birth:'1965-12-31'}),
  (:Person {name:'葛优', birth:'1957-04-19'}),
  (:Person {name:'章子怡', birth:'1979-02-09'}),
  (:Person {name:'刘德华', birth:'1961-09-27'}),
  (:Person {name:'吴京', birth:'1974-04-03'}),
  (:Person {name:'贾玲', birth:'1982-04-29'}),
  (:Person {name:'郭帆', birth:'1980-12-15'});

// =======================
// 创建电影节点（10部）
// =======================
CREATE
  (:Movie {title:'红高粱', year:1987, rating:8.4, genre:['文艺','历史']}),
  (:Movie {title:'活着', year:1994, rating:9.2, genre:['剧情','历史']}),
  (:Movie {title:'霸王别姬', year:1993, rating:9.6, genre:['剧情','爱情']}),
  (:Movie {title:'英雄', year:2002, rating:7.5, genre:['动作','武侠']}),
  (:Movie {title:'无间道', year:2002, rating:9.1, genre:['犯罪','悬疑']}),
  (:Movie {title:'一代宗师', year:2013, rating:8.0, genre:['动作','传记']}),
  (:Movie {title:'流浪地球', year:2019, rating:8.5, genre:['科幻','灾难']}),
  (:Movie {title:'战狼2', year:2017, rating:7.1, genre:['动作','军事']}),
  (:Movie {title:'你好，李焕英', year:2021, rating:7.7, genre:['喜剧','家庭']}),
  (:Movie {title:'满江红', year:2023, rating:7.2, genre:['悬疑','历史']});

// =======================
// 创建导演关系（9条）
// =======================
MATCH
  (zhang:Person {name:'张艺谋'}),
  (chen:Person {name:'陈凯歌'}),
  (liu:Person {name:'刘德华'}),
  (wu:Person {name:'吴京'}),
  (jia:Person {name:'贾玲'}),
  (guo:Person {name:'郭帆'}),
  (m1:Movie {title:'红高粱'}),
  (m2:Movie {title:'活着'}),
  (m3:Movie {title:'霸王别姬'}),
  (m4:Movie {title:'英雄'}),
  (m5:Movie {title:'无间道'}),
  (m6:Movie {title:'战狼2'}),
  (m7:Movie {title:'你好，李焕英'}),
  (m8:Movie {title:'流浪地球'}),
  (m9:Movie {title:'满江红'})
CREATE
  (zhang)-[:DIRECTED {award:true}]->(m1),
  (zhang)-[:DIRECTED {award:true}]->(m2),
  (zhang)-[:DIRECTED {award:false}]->(m4),
  (zhang)-[:DIRECTED {award:false}]->(m9),
  (chen)-[:DIRECTED {award:true}]->(m3),
  (liu)-[:DIRECTED {award:false}]->(m5),
  (wu)-[:DIRECTED {award:false}]->(m6),
  (jia)-[:DIRECTED {award:true}]->(m7),
  (guo)-[:DIRECTED {award:true}]->(m8);

// =======================
// 创建参演关系（11条）
// =======================
MATCH
  (gong:Person {name:'巩俐'}), (ge:Person {name:'葛优'}),
  (zhangyi:Person {name:'章子怡'}), (liu:Person {name:'刘德华'}),
  (wu:Person {name:'吴京'}), (zhang:Person {name:'张艺谋'}),
  (jia:Person {name:'贾玲'}),
  (m1:Movie {title:'红高粱'}), (m2:Movie {title:'活着'}),
  (m3:Movie {title:'霸王别姬'}), (m4:Movie {title:'英雄'}),
  (m5:Movie {title:'无间道'}), (m6:Movie {title:'流浪地球'}),
  (m7:Movie {title:'满江红'}), (m8:Movie {title:'战狼2'}),
  (m9:Movie {title:'你好，李焕英'})
CREATE
  (gong)-[:ACTED_IN {role:'九儿', award:true}]->(m1),
  (gong)-[:ACTED_IN {role:'家珍', award:false}]->(m2),
  (ge)-[:ACTED_IN {role:'福贵', award:true}]->(m2),
  (ge)-[:ACTED_IN {role:'袁四爷', award:false}]->(m3),
  (zhangyi)-[:ACTED_IN {role:'如月', award:false}]->(m4),
  (zhangyi)-[:ACTED_IN {role:'宫二', award:true}]->(m7),
  (liu)-[:ACTED_IN {role:'刘建明', award:false}]->(m5),
  (wu)-[:ACTED_IN {role:'刘培强', award:true}]->(m6),
  (zhang)-[:ACTED_IN {role:'秦桧', award:false}]->(m7),
  (wu)-[:ACTED_IN {role:'冷锋', award:true}]->(m8),
  (jia)-[:ACTED_IN {role:'贾晓玲', award:true}]->(m9);

// =======================
// 创建关注关系（11条）
// =======================
MATCH
  (gong:Person {name:'巩俐'}), (zhang:Person {name:'张艺谋'}),
  (zhangyi:Person {name:'章子怡'}), (chen:Person {name:'陈凯歌'}),
  (ge:Person {name:'葛优'}), (liu:Person {name:'刘德华'}),
  (wu:Person {name:'吴京'}), (jia:Person {name:'贾玲'}),
  (guo:Person {name:'郭帆'})
CREATE
  (gong)-[:FOLLOWS]->(zhang),
  (zhangyi)-[:FOLLOWS]->(zhang),
  (zhang)-[:FOLLOWS]->(chen),
  (ge)-[:FOLLOWS]->(chen),
  (liu)-[:FOLLOWS]->(zhang),
  (gong)-[:FOLLOWS]->(zhangyi),
  (wu)-[:FOLLOWS]->(zhang),
  (jia)-[:FOLLOWS]->(zhang),
  (guo)-[:FOLLOWS]->(zhang),
  (liu)-[:FOLLOWS]->(wu),
  (zhang)-[:FOLLOWS]->(guo);
```

## 6.2 过滤

在图查询中，我们不仅要匹配（MATCH）图结构（节点和关系），还需要筛选符合特定条件的数据。Cypher 使用 WHERE 子句来实现数据过滤功能，它可以应用于节点、关系的属性，支持函数、布尔逻辑、列表判断等多种表达式。

### 6.2.1 基本比较运算符

WHERE 子句支持多种比较运算符，如 =, <>, <, >, <=, >=。

示例：查询出生在 1970 年之后的演员

```
MATCH (p:Person)
WHERE p.birth > '1970-01-01'
RETURN p.name, p.birth
```

### 6.2.2 多条件组合

可以通过 AND 和 OR 组合多个判断条件，构建复杂的过滤逻辑。

示例：查询评分高于 8 且年份早于 2000 年的电影

```
MATCH (m:Movie)
WHERE m.rating > 8.0 AND m.year < 2000
RETURN m.title, m.year, m.rating
```

### 6.2.3 集合包含

IN 操作用于判断某个值是否包含在一个列表中。

示例：查找类型包含“历史”的电影

```
MATCH (m:Movie)
WHERE '历史' IN m.genre
RETURN m.title, m.genre
```

### 6.2.4 字符串匹配

可使用CONTAINS、STARTS WITH、END_WITH操作进行字符串匹配，适用于文本类型的属性，支持模糊或前缀匹配。

示例：查询名字中包含“张”的人物

```
MATCH (p:Person)
WHERE p.name CONTAINS '张'
RETURN p.name
```

### 6.2.5 空值判断

可使用IS NULL / IS NOT NULL 进行空值判断，用于判断属性是否存在或为空，特别适用于数据完整性筛选。

```
MATCH (p:Person)
WHERE p.birth IS NULL
RETURN p.name
```

## 6.3 排序

在图查询中，当我们需要对结果集按某种规则进行升序或降序排列时，可以使用 Cypher 的 ORDER BY 子句。它类似于 SQL 中的排序功能，常与 RETURN 一起使用，适用于数值、字符串、日期等属性字段。

ORDER BY字句默认使用**升序**（ASC），也可以显式指定为 DESC（降序）。

示例：按电影评分从高到低排序

```
MATCH (m:Movie)
RETURN m.title, m.rating
ORDER BY m.rating DESC
```

## 6.4 分页

在实际应用中，返回的数据量往往较大，不适合一次性展示或处理。为此，Cypher 提供了 SKIP 和 LIMIT 子句，用于对查询结果进行分页控制，非常适用于构建分页查询接口或分批处理数据。

### 6.4.1 使用 LIMIT 限制返回数量

LIMIT n 表示最多返回前 n 条结果，用于快速查看或测试数据。

示例：返回评分最高的前 3 部电影

```
MATCH (m:Movie)
RETURN m.title, m.rating
ORDER BY m.rating DESC
LIMIT 3
```

### 6.4.2 使用 SKIP 跳过指定数量

SKIP n 表示跳过前 n 条记录，通常与 LIMIT 搭配实现分页功能。

示例：跳过前 5 条，返回第 6~10 条电影

```
MATCH (m:Movie)
RETURN m.title, m.year
ORDER BY m.year DESC
SKIP 5
LIMIT 5
```

## 6.5 聚合

Cypher 提供了多种聚合函数，用于对图数据进行计数、求平均、求最大最小值、聚合列表等统计分析。当 RETURN 中同时包含聚合函数和非聚合字段时，Cypher 会**自动按照非聚合字段进行分组**，无需显式使用 SQL 中的 GROUP BY 关键字。

### 6.5.1 数值类聚合

这类函数用于对数值属性进行处理，支持统计数量count()、平均值avg()、总和sum()、最大值max()和最小值min()等操作。

示例：统计演员总数（去重）

```
MATCH (p:Person)-[:ACTED_IN]->()
RETURN count(DISTINCT p) AS 演员人数
```

示例：每位演员参演电影数量

```
MATCH (p:Person)-[:ACTED_IN]->(m:Movie)
RETURN p.name, count(m) AS 参演电影数
```

### 6.5.2 列表类聚合

collect() 函数可以将多个结果合并为一个列表，常用于归集某一实体关联的多个对象或属性值。

示例：每位导演的作品名称列表

```
MATCH (p:Person)-[:DIRECTED]->(m:Movie)
RETURN p.name, collect(m.title) AS 导演作品
```

## 6.6 联合查询

在图查询中，我们有时需要将多个字段类型相同的查询结果合并为一个统一结果集。Cypher 提供了 UNION 和 UNION ALL 语句来实现这一功能，类似于 SQL 中的联合查询。

UNION：合并结果并自动去重

UNION ALL：合并结果但保留重复项

使用 UNION和UNION ALL 时，各个查询的 RETURN 字段数量和类型必须保持一致。

示例：查询“张艺谋”导演和参演的电影

```
MATCH (p:Person {name:'张艺谋'})-[:DIRECTED]->(m:Movie)
RETURN m.title AS title, '导演' AS role
UNION
MATCH (p:Person {name:'张艺谋'})-[:ACTED_IN]->(m:Movie)
RETURN m.title AS title, '演员' AS role
```

## 6.7 子查询

Cypher 中的子查询使用 CALL (变量) {} 定义，用于执行独立的匹配、过滤或聚合操作。子查询对每一行输入数据执行一次，其返回的变量可在主查询中继续使用。

示例：每位导演评分最高的电影

```
MATCH (p:Person)-[:DIRECTED]->()
WITH DISTINCT p
CALL (p) {
  MATCH (p)-[:DIRECTED]->(m:Movie)
  RETURN m.title AS title, m.rating AS rating
  ORDER BY rating DESC
  LIMIT 1
}
RETURN p.name AS 导演, title AS 最高评分作品, rating AS 评分
```

**说明：**

在这个查询中，WITH 子句的使用起到了关键作用。它是 Cypher 中用于中间结果传递的重要语句，用法上与 RETURN 非常相似，语法格式也几乎相同。

WITH 和 RETURN 的唯一区别在于：

- WITH 将结果传递给下一阶段查询
- RETURN 则用于输出最终结果。

本示例中的 WITH DISTINCT p 表示从所有匹配到的导演中只保留唯一的 p，从而避免重复执行子查询。

在子查询部分，CALL (p) { ... } 表示对子查询传入变量 p，并在内部查找该导演执导的所有电影，按评分排序后选出评分最高的一部。子查询返回的 title 和 rating 会传回主查询，与导演姓名一同输出。

## 6.8 高级模式匹配

在 Cypher 查询中，模式匹配是核心功能之一。本节将深入学习节点、关系和路径的高级模式匹配技巧，以实现更精确和灵活的图数据查询。

### 6.8.1 节点模式匹配

节点的标签用于标识其类型。除了基本的单标签(:Person)或多标签(:Person:Actor)匹配，Cypher 还支持通过标签表达式组合多个标签，以表达更复杂的类型筛选条件。

标签表达式支持以下逻辑运算符：

- &  表示同时具备多个标签；
- |  表示任意一个标签匹配即可；
- !  表示排除某个标签；
- 括号：用于控制逻辑优先级。

示例：匹配Person或者Movie节点

```
MATCH (n:(Person|Movie))
RETURN n
```

示例：匹配非Person节点

```
MATCH (n:(!Person))
RETURN n;
```

### 6.8.2 关系模式匹配

关系用于描述节点之间的连接类型。除了基础的关系模式，Cypher还支持通过标签（类型）表达式进行组合匹配，以及在不确定方向的情况下进行无向查询。

### 1）标签（类型）表达式

示例：匹配任意一个类型的关系

```
MATCH (:Person {name: '张艺谋'})-[:ACTED_IN|DIRECTED]->(m:Movie)
RETURN DISTINCT m.title
```

说明：由于一个关系只能有一个类型，因此对于关系而言，表达式中的&操作无意义。

### 2）无方向关系

默认情况下，关系匹配是有方向的（例如 → 或 ←）。在某些场景中，关系的方向可能不重要，此时可使用无方向关系模式：

示例：查询与巩俐有过合作的人

```
MATCH path = (p1:Person {name: '巩俐'})-[:ACTED_IN]-(m:Movie)-[:ACTED_IN]-(p2:Person)
RETURN path;
```

### 6.8.3 路径模式匹配

在图数据库中，路径用于描述节点之间通过若干关系连接而成的结构。Cypher 提供了强大的路径模式语法，支持指定路径长度范围，可用于匹配**固定长度**或**变长**路径。

语法形式如下：

```
()-[:TYPE]->{n}()      // 恰好 n 跳
()-[:TYPE]->{m,n}()    // m 到 n 跳
()-[:TYPE]->{m,}()     // 至少 m 跳
()-[:TYPE]->{,n}()     // 最多 n 跳
```

示例：查询张艺谋粉丝的粉丝

```
MATCH path= (a:Person)-[:FOLLOWS]->{2}(b:Person{name:'张艺谋'})
RETURN path
```