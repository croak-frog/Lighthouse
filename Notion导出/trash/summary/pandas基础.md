# pandas基础

## 1.**探索Chipotle快餐数据**

```python
import pandas as pd
path1='/Users/jess/Downloads/exercise_data/chipotle.tsv'
chipo=pd.read_csv(path1,sep='\t')
chipo.head(10)
chipo.shape
chipo.shape[1]
chipo.columns
chipo.index
c = chipo[['item_name','quantity']].groupby(['item_name'],as_index=False).agg({'quantity':sum})
c.sort_values(['quantity'],ascending=False,inplace=True)
c.head()
chipo['item_name'].nunique()
chipo['choice_description'].value_counts().head()
total_items_orders = chipo['quantity'].sum()
total_items_orders
dollarizer = lambda x: float(x[1:-1])
chipo['item_price'] = chipo['item_price'].apply(dollarizer)
chipo['sub_total'] = round(chipo['item_price'] * chipo['quantity'],2)
chipo['sub_total'].sum()
chipo['order_id'].nunique()
chipo[['order_id','sub_total']].groupby(by=['order_id']
).agg({'sub_total':'sum'})['sub_total'].mean()
chipo['item_name'].nunique()
```

```python

```