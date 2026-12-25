# 查缺补漏code

### 获取dict的key

```sql
my_dict.get("trend_combin")

```

```sql
for k, v in my_dict.items():
    if k == "trend_combin":
        print("找到了:", v)
```

```sql
my_dict['trend_combin']
```

### eval

`eval` 在 Python 里就是 **“执行一个字符串形式的 Python 表达式，并返回结果”**。