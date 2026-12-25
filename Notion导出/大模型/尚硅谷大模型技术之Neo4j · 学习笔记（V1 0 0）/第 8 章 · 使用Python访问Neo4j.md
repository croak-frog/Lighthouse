# 第 8 章 · 使用Python访问Neo4j

> [!note] 🎯 **本章导读**：本章介绍使用 Python 访问 Neo4j：安装 neo4j 驱动、创建 Driver 对象、执行 Cypher 语句。

## 8.1 安装neo4j驱动

Neo4j Python 驱动程序是通过 Python 应用程序与 Neo4j 实例交互的官方库。安装命令如下：

```bash
pip install neo4j
```

## 8.2 创建Driver对象

连接 Neo4j 的第一步是创建 Driver 对象，它负责管理数据库连接池，是与数据库交互的核心入口。Driver 是不可变的、线程安全的，但创建成本较高，因此在应用中应仅创建一个实例并复用，避免重复创建带来的性能开销。使用完毕后必须关闭 Driver 以释放资源，可以通过显式调用 driver.close() 方法，或使用 with 语句自动管理其生命周期，推荐后者以避免资源泄漏。

示例代码如下：

```python
from neo4j import GraphDatabase

URI = "neo4j://localhost"
AUTH = ("neo4j", "password")
# 通过创建 Driver 对象并提供 URL 和身份验证令牌来连接到数据库
# 获取 Driver 实例后，使用 .verify_connectivity() 方法确保可以建立有效的连接
with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()
    print("Connection established.")
```

## 8.3 执行Cypher语句

execute_query()是Neo4j Python驱动提供的简洁高效的查询执行方法，适合大多数基础查询场景。

方法签名（只包含常用参数，完整签名可参考[官方文档](https://neo4j.com/docs/api/python-driver/current/api.html)）如下：

```
execute_query(
    query: str,               # 要执行的Cypher查询语句
    parameters_: dict = None,  # 查询参数（可选）
    database_: str = None,    # 目标数据库（可选，默认为配置的默认数据库）
    **kwargs                  # 其他配置选项
) -> EagerResult
```

参数说明：

| 参数名 | 类型 | 必选 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| query | str | 是 | - | 要执行的Cypher查询语句 |
| parameters_ | dict | 否 | None | 用字典形式传入查询参数 |
| database_ | str | 否 | None | 指定目标数据库名称 |
| **kwargs | - | 否 | - | 用keyword参数形式传入查询参数 |

返回值：

execute_query() 默认返回一个 EagerResult，是一个命名元组，包含以下组件：

| 属性 | 说明 |
| --- | --- |
| records | 包含查询结果的记录列表，每条记录是一个字典式对象 |
| summary | 执行摘要，包含命中数、耗时、是否更新等信息 |
| keys | 返回结果的字段名列表 |

具体案例如下：

```python
from neo4j import GraphDatabase

# 连接配置
URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "Atguigu.123")

# 执行查询
with GraphDatabase.driver(URI, auth=AUTH) as driver:
    # 查询某个导演在某个年份之后拍过的电影
    records, summary, keys = driver.execute_query(
        """
        MATCH (p:Person{name:$name})-[r:DIRECTED]->(m:Movie)
        WHERE m.year > $year
        RETURN p.name AS director,m.year AS year, m.title AS movie
        """,
        parameters_={"name": "张艺谋", "year": 1990},
        database_="neo4j"
    )

    # 处理结果
    print(f"查询返回了 {len(records)} 条记录")
    for record in records:
        print(f"{record['director']}在{record['year']}年拍摄了《{record['movie']}》")
```