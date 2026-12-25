# SQL

select product_id, round(click_cnt/show_cnt, 3) as ctr,
round(IF(click_cnt>0, cart_cnt/click_cnt, 0), 3) as cart_rate,
round(IF(cart_cnt>0, payment_cnt/cart_cnt, 0), 3) as payment_rate,
round(IF(payment_cnt>0, refund_cnt/payment_cnt, 0), 3) as refund_rate
from (
select product_id, COUNT(1) as show_cnt,
sum(if_click) as click_cnt,
sum(if_cart) as cart_cnt,
sum(if_payment) as payment_cnt,
sum(if_refund) as refund_cnt
from tb_user_event
where DATE_FORMAT(event_time, '%Y%m') = '202110'
group by product_id
) as t_product_index_cnt
where payment_cnt = 0 or refund_cnt/payment_cnt <= 0.5
order by product_id;

# 抖音短视频

![Untitled](../../attachments/49f903bb-0a2b-4b0e-9c89-544e8fc011d7/Untitled.png)

## 一、**问题**：计算2021年里有播放记录的每个视频的完播率(结果保留三位小数)，并按完播率降序排序

**注**：视频完播率是指完成播放次数占总播放次数的比例。简单起见，结束观看时间与开始播放时间的差>=视频时长时，视为完成播放。

![Untitled](../../attachments/a1df08c5-bbad-4bea-a8da-12510f187a0f/Untitled.png)

解释：
视频2001在2021年10月有3次播放记录，观看时长分别为30秒、24秒、34秒，视频时长30秒，因此有两次是被认为完成播放了的，故完播率为0.667；
视频2002在2021年9月和10月共2次播放记录，观看时长分别为42秒、30秒，视频时长60秒，故完播率为0.000。

```sql
SELECT a.video_id,
round(sum(IF(end_time-start_time >= duration,1,0))/COUNT(start_time),3) AS avg_comp_play_rate
FROM `tb_user_video_log` a
LEFT JOIN `tb_video_info` b
ON a.video_id = b.`video_id`
WHERE YEAR(start_time) = 2021
GROUP BY a.video_id
ORDER BY avg_comp_play_rate DESC;
```

题目分解：

计算2021年里有播放记录的每个视频的完播率(结果保留三位小数)，并按完播率降序排序

2021年：year()

有播放记录：有start_time就是有播放记录，count()

每个视频：group by video_id

完播率：播放完的/有播放记录的。

播放完的：时间差>视频时间，if()/case when()+count()获取播放完的数量。

保留三位小数：round()

按完播率降序排序：order by desc。

duration存在于表2中因此需要用两张表。

```sql
select a.video_id,round(sum(if(timestampdiff(second,start_time,end_time)≥duration,1,0))/count(start_time),3) as avg_comp_plar_rate
from tb_user_video_log a
left join tb_user_info b
on a.video_id = b.video_id
where year(start_time) = 2021
group by a.video_id
order by avg_comp_plar_rate desc;
```

错误分析：count—sum，>—≥

if可以换成case when

本题中如果用case when：

case when（end_time-start_time > duration ）then 1 else 0 end

其他代码亮点总结：

```sql
SELECT video_id, ROUND(AVG(IF(
TIMESTAMPDIFF(SECOND, start_time, end_time)>=duration, 1, 0
)), 3) as avg_comp_play_rate
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
WHERE YEAR(start_time)=2021
GROUP BY video_id
ORDER BY avg_comp_play_rate DESC;
```

使用了using()

```sql
SELECT video_id, ROUND(AVG(IF(
TIMESTAMPDIFF(SECOND, start_time, end_time)>=duration, 1, 0
)), 3) as avg_comp_play_rate
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
WHERE YEAR(start_time)=2021
GROUP BY video_id
ORDER BY avg_comp_play_rate DESC;
```

使用了avg()函数

avg=sum/count

```sql
select video_id,ifnull(cpr,0)
from(select a.video_id,com_play/play cpr
from(select video_id,count(video_id) play
from
(select uid,video_id,start_time,end_time,duration
from `tb_user_video_log` 
join `tb_video_info` using(video_id)) t1
group by video_id) a
left join
(select video_id,count(`video_id`) com_play
from(select uid,video_id,start_time,end_time,duration
from `tb_user_video_log` 
join `tb_video_info` using(video_id)) t1
where timestampdiff(second,start_time,end_time) >= duration
group by video_id) b
on a.video_id = b.video_id) t1;
```

## 二、**问题**：计算各类视频的平均播放进度，将进度大于60%的类别输出。

**注**：

- 播放进度=播放时长÷视频时长*100%，当播放时长大于视频时长时，播放进度均记为100%。
- 结果保留两位小数，并按播放进度倒序排序。

**输出示例**：

示例数据的输出结果如下：

![Untitled](../../attachments/3f1dc21d-74b0-4685-900b-b480042c731e/Untitled.png)

解释：

影视类视频2001被用户101、102、103看过，播放进度分别为：30秒（100%）、21秒（70%）、30秒（100%），平均播放进度为90.00%（保留两位小数）；

美食类视频2002被用户102、103看过，播放进度分别为：30秒（50%）、60秒（100%），平均播放进度为75.00%（保留两位小数）；

问题拆解：

计算各类视频的平均播放进度，将进度大于60%的类别输出。

各类视频:group by tag

平均播放进度：播放时长/视频时长

播放时长：sum(if(timestampdiff(second,start_time,end_time) > duration,1,timestampdiff(second,start_time,end_time)))

视频时长：duartion

平均播放进度：sum(if(timestampdiff(second,start_time,end_time) > duration,1,timestampdiff(second,start_time,end_time)))/sum(duration) as avg_play_progress

60%：concat(,’%’)

自己的思路：

```sql
SELECT tag,concat(round(avg_play_progress,2),'%') AS avg
FROM
(SELECT tag,sum(IF(TIMESTAMPDIFF(SECOND,start_time,end_time) >duration,1,TIMESTAMPDIFF(SECOND,start_time,end_time)))/sum(duration)*100 AS avg_play_progress
FROM tb_user_video_log a
LEFT JOIN tb_video_info b
ON a.video_id = b.video_id
GROUP BY tag
ORDER BY avg_play_progress desc) a
WHERE avg_play_progress > 0.6;
```

其他代码亮点总结：

```sql
SELECT tag, CONCAT(avg_play_progress, "%") as avg_play_progress
FROM (
SELECT tag,
ROUND(AVG(
IF(TIMESTAMPDIFF(SECOND, start_time, end_time) > duration, 1,
TIMESTAMPDIFF(SECOND, start_time, end_time) / duration)
) * 100, 2) as avg_play_progress
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
GROUP BY tag
HAVING avg_play_progress > 60
ORDER BY avg_play_progress DESC
) as t_progress;
```

思路：首先在子查询中获取未加%的avg并排好序，随后再通过concat函数连接。

avg的使用，using（video_id）

聚合函数优于having语句执行。

```sql
select tag,concat(round(avg(case when TIMESTAMPDIFF(second, start_time, end_time)<=duration
then TIMESTAMPDIFF(second, start_time, end_time)/duration
else 1 end)*100,2),'%') as AVG_play_progress
from tb_user_video_log vid
join tb_video_info info
on vid.video_id=info.video_id 
group by tag
having SUBSTRING_INDEX(AVG_play_progress,"%",1)>60
order by AVG_play_progress desc
```

end_time - start_time差过1分钟的话，它的进制是100，不是60。而timestampdiff(second,start_time,end_time)进制得到的是60。比如start_time是2021-09-01 10:00:00，end_time是2021-09-01 10:01:06，timestampdiff(second,start_time,end_time) 计算得到的是66，而end_time - start_time得到的是106

substring_index(s, delimiter, number)：

返回从字符串 s 的第 number 个出现的分隔符 delimiter 之后的子串。
如果 number 是正数，返回第 number 个字符左边的字符串。
如果 number 是负数，返回第(number 的绝对值(从右边数))个字符右边的字符串。

```
SELECT SUBSTRING_INDEX('a*b','*',1) -- a
SELECT SUBSTRING_INDEX('a*b','*',-1)    -- b
SELECT SUBSTRING_INDEX(SUBSTRING_INDEX('a*b*c*d*e','*',3),'*',-1)    -- c
```

```sql
select tag,concat(100*avg_play_progress,'%') avg_play_progress
from
(select tag,
round(avg(timestampdiff(second,start_time,end_time)/duration),2) avg_play_progress
from `tb_user_video_log`
join `tb_video_info`using(video_id)
group by 1
having avg_play_progress > 0.6
order by 2 desc) t1
```

## 三、**问题**：统计在有用户互动的最近一个月（按包含当天在内的近30天算，比如10月31日的近30天为10.2~10.31之间的数据）中，每类视频的转发量和转发率（保留3位小数）。

![Untitled](../../attachments/d4dc71dc-ab40-446c-9fc0-d97cd186b5ff/Untitled.png)

**注**：转发率＝转发量÷播放量。结果按转发率降序排序。

**输出示例**：

示例数据的输出结果如下

![Untitled](../../attachments/cd067594-fcb5-4e9c-b9eb-f99b1487b51a/Untitled.png)

解释：

由表tb_user_video_log的数据可得，数据转储当天为2021年10月1日。近30天内，影视类视频2001共有3次播放记录，被转发2次，转发率为0.667；美食类视频2002共有2次播放记录，1次被转发，转发率为0.500。

问题拆解：

统计在有用户互动的最近一个月（按包含当天在内的近30天算，比如10月31日的近30天为10.2~10.31之间的数据）中，每类视频的转发量和转发率（保留3位小数）

有用户互动：有播放量，所有视频

最近一个月：视频的最大日期-30天max（start_time）-

每类视频：group by tag

每类视频在有用户互动的最近一个月（并不是对于各类视频计算最大值，而是整体的日期最大值）

转发率=转发量/播放量

转发量：count（case when if_retweet = 1 then 1 else 0 end）

播放量：count(*)

```sql
SELECT b.tag, SUM(if_retweet) retweet_cnt, ROUND(SUM(if_retweet)/COUNT(*), 3) retweet_rate
FROM tb_user_video_log a
LEFT JOIN tb_video_info b
ON a.video_id = b.video_id
WHERE DATEDIFF(DATE((select max(start_time) FROM tb_user_video_log)), DATE(a.start_time)) <= 29
GROUP BY b.tag
ORDER BY retweet_rate desc；
```

先将播放量和转发率确定下来，如果没有聚合函数，就通过where进行条件过滤。

其他代码亮点：

```sql
SELECT tag, SUM(if_retweet) as retweet_cnt,
ROUND(SUM(if_retweet) / COUNT(1), 3) as retweet_rate
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
WHERE DATE(start_time) > (
SELECT DATE_SUB(MAX(DATE(start_time)), INTERVAL 30 DAY)
FROM tb_user_video_log
)
GROUP BY tag
ORDER BY retweet_rate DESC;
```

DATE_SUB() 函数从日期减去指定的时间间隔。

DATE_SUB(date,INTERVAL expr type)

[MySQL DATE_SUB() 函数](https://www.runoob.com/sql/func-date-sub.html)

```sql
SELECT tag, SUM(if_retweet), ROUND(SUM(if_retweet)/ COUNT(*),3) retweet_rate
FROM tb_user_video_log,tb_video_info
WHERE tb_user_video_log.video_id=tb_video_info.video_id
AND TIMESTAMPDIFF(DAY, start_time, (SELECT MAX(start_time) FROM tb_user_video_log)) < 30
GROUP BY tag
ORDER BY retweet_rate DESC;
```

timestampdiff

因为having子句默认的数据源默认是指传进来的数据，就是分组后每个组里的的start_time

## 四、**问题**：计算2021年里每个创作者每月的涨粉率及截止当月的总粉丝量

![Untitled](../../attachments/d02fa98f-1bd4-4207-8515-ec9b92ec06cb/Untitled.png)

**注**：

- 涨粉率=(加粉量 - 掉粉量) / 播放量。结果按创作者ID、总粉丝量升序排序。
- **if_follow-是否关注**为1表示用户观看视频中关注了视频创作者，为0表示此次互动前后关注状态未发生变化，为2表示本次观看过程中取消了关注。

**输出示例**：

示例数据的输出结果如下

![Untitled](../../attachments/be183127-b61a-4004-bb3d-cec7462f1f82/Untitled.png)

解释：
示例数据中表tb_user_video_log里只有视频2001和2002的播放记录，都来自创作者901，播放时间在2021年9月和10月；其中9月里加粉量为1，掉粉量为0，播放量为2，因此涨粉率为0.500（保留3位小数）；其中10月里加粉量为2，掉份量为1，播放量为4，因此涨粉率为0.250，截止当前总粉丝数为2。

题目拆解：

计算2021年里每个创作者每月的涨粉率及截止当月的总粉丝量

2021年：year()

每个创作者每月：group by author month

涨粉率：

round(sum(CASE WHEN if_follow=1 THEN 1
WHEN if_follow=2 THEN -1
ELSE 0 END)/count(author),3) fans_growth_rate

总粉丝量：sum(if_follow = 1)

sum(sum(CASE WHEN if_follow=1 THEN 1
WHEN if_follow=2 THEN -1
ELSE 0 END)) over(PARTITION BY author ORDER BY date_format(start_time,'%Y-%m')) total_fans

截止当月？

涨粉率不会

其他代码分析：

```sql
SELECT
author,
date_format(start_time,'%Y-%m') month,
round(sum(case when if_follow=1 then 1
when if_follow=2 then -1
else 0 end)/count(author),3) fans_growth_rate,
sum(sum(case when if_follow=1 then 1
when if_follow=2 then -1
else 0 end)) over(partition by author order by date_format(start_time,'%Y-%m')) total_fans
FROM tb_user_video_log log
left join tb_video_info info on log.video_id=info.video_id
where year(start_time)=2021
group by author,month
order by author,total_fans;
```

使用窗口函数的时候要注意：

1. author是大类，月份是累加单位，所以partition by author, order by date
2. 两层sum是因为第一个sum是针对每一个月内进行计算，第二个sum是为了每一个author在不同月份的累加。

窗口函数的目的在于要计算截止当月的总粉丝数。

不能直接写partition by author order by month的原因在于month是别名，原表里没有。

date_format()

```sql
select author, month, round(fans_add_cnt / play_cnt, 3) as fans_growth_rate,
sum(fans_add_cnt) over(partition by author order by month) as total_fans
from (
select author,
DATE_FORMAT(start_time, "%Y-%m") as month,
sum(if(if_follow=2, -1, if_follow)) as fans_add_cnt,
count(1) as play_cnt
from tb_user_video_log
join tb_video_info USING(video_id)
where YEAR(start_time) = 2021
group by author, month
) as t_author_monthly_fans_play_cnt
order by author, total_fans;
```

```sql
with t1 as
(select date_format(start_time,'%y-%m') monthe,author,
case when if_follow =1 then 1
when if_follow = 2 then -1 
else 0 
end if_follow_c
from `tb_user_video_log`
join tb_video_info using(video_id)) ,

t2 as(select author,monthe,sum(if_follow_c)/count(if_follow_c) rate,sum(if_follow_c) fans
from t1
group by monthe,author)

select author,monthe,rate,sum(fans) over(order by monthe)
from t2
```

## 五、**问题**：统计2021年国庆头3天每类视频每天的近一周总点赞量和一周内最大单天转发量，结果按视频类别降序、日期升序排序。假设数据库中数据足够多，至少每个类别下国庆头3天及之前一周的每天都有播放记录。（统计每类视频，2021年10月1号到3号，这三天，每天往前7天的总点赞量，以及7天内【单天转发量】的最大值）

![Untitled](../../attachments/4ad95b71-b5eb-435a-9fc7-2c24bd5355c2/Untitled.png)

![Untitled](../../attachments/0fb2bdb8-4114-4e5e-9ac1-129eb0b9e7fc/Untitled.png)

**输出示例**：

示例数据的输出结果如下

![Untitled](../../attachments/356e0d8c-4d51-4adf-8a8e-99a23e1ffcc4/Untitled.png)

解释：
由表tb_user_video_log里的数据可得只有旅游类视频的播放，2021年9月25到10月3日每天的点赞量和转发量如下：

![Untitled](../../attachments/219329c8-da07-4d81-bc7a-d2d538978c77/Untitled.png)

因此国庆头3天（10.01~10.03）里10.01的近7天（9.25~10.01）总点赞量为5次，单天最大转发量为2次（9月25那天最大）；同理可得10.02和10.03的两个指标。

问题拆解：

统计2021年国庆头3天每类视频每天的近一周总点赞量和一周内最大单天转发量，结果按视频类别降序、日期升序排序。假设数据库中数据足够多，至少每个类别下国庆头3天及之前一周的每天都有播放记录。

统计每类视频，2021年10月1号到3号，这三天，每天往前7天的总点赞量，以及7天内【单天转发量】的最大值。

**整体的解题思路，首先查询每个tag每天的点赞量，再使用窗口函数进行框架限定查询。**

```sql
SELECT
*
FROM (
SELECT
tag,
dt,
SUM(like_cnt) OVER w sum_like_cnt_7d,
MAX(retweet_cnt) OVER w sum_retweet_cnt_7d
FROM (
SELECT
tag,
DATE(start_time) dt,
SUM(if_like) like_cnt,
SUM(if_retweet) retweet_cnt
FROM tb_video_info
LEFT JOIN tb_user_video_log USING(video_id)
WHERE DATE(start_time) BETWEEN '2021-09-25' AND '2021-10-03'
group by 1,2) t1
WINDOW w AS (PARTITION BY tag ORDER BY dt DESC ROWS BETWEEN CURRENT ROW AND 6 FOLLOWING)
) t2
GROUP BY 1, 2
HAVING dt BETWEEN '2021-10-01' AND '2021-10-03'
ORDER BY 1 , 2
```

窗口函数中的desc代表往前7天

开窗函数进行滑动统计时，起点或终点必须非空（在用between current row and 6 following

的时候是这样,如果用between 6 preceding and current row就不会出现这种情况）可能是以and后面的为基准进行判断？

```sql
SELECT
*
FROM
(
SELECT
tag,
dt,
sum(like_cnt) over (
PARTITION BY tag
ORDER BY
dt ROWS BETWEEN 6 preceding
AND current ROW
) AS sum_like_cnt_7d,
max(retweet_cnt) over (
PARTITION BY tag
ORDER BY
dt ROWS BETWEEN 6 preceding
AND current ROW
) AS max_retweet_cnt_7d
FROM
(
SELECT
tag,
DATE(start_time) AS dt,
sum(if_like) AS like_cnt,
sum(if_retweet) AS retweet_cnt
FROM
tb_user_video_log t
JOIN tb_video_info v USING(video_id)
WHERE
DATE(start_time) <= '2021-10-03'
AND DATE(start_time) >= '2021-09-25'
GROUP BY
tag,
dt
) a /* 获取9.25到10.3这段时间每一天的like_cnt和retweet_cnt */
GROUP BY
tag,
dt
ORDER BY
tag DESC,
dt
) b
WHERE
dt IN('2021-10-01', '2021-10-02', '2021-10-03');
```

主要是将窗口函数全部写完，没有省略同时运用了where进行筛选。

```sql
WITH t1 AS (
SELECT  tag,DATE_FORMAT(start_time,'%Y-%m-%d') dt,
SUM(SUM(if_like))OVER(PARTITION BY tag ORDER BY DATE_FORMAT(start_time,'%Y-%m-%d') rows 6 preceding) AS sum_like_cnt_7d	,
MAX(SUM(if_retweet))OVER(PARTITION BY tag ORDER BY DATE_FORMAT(start_time,'%Y-%m-%d') rows 6 preceding) AS 	max_retweet_cnt_7d
FROM tb_user_video_log JOIN tb_video_info USING(video_id)
WHERE DATEDIFF('2021-10-03',DATE_FORMAT(start_time,'%Y-%m-%d'))<9
GROUP BY  dt,tag
)
SELECT * FROM t1 WHERE dt BETWEEN '2021-10-01' AND '2021-10-03' ORDER BY tag DESC,dt ASC;
```

主要用了with as，同时对一周进行限制的方法不同，这样做不需要考虑窗口函数的起点和终点问题。

```sql
select t2.*
from (select t1.tag,t1.d
,sum(t1.if_like_sum)over(partition by t1.tag order by t1.d rows 6 preceding)
,max(t1.if_retweet_sum)over(partition by t1.tag order by t1.d rows 6 preceding)
from (select tag,date(start_time) d
,sum(if_like) if_like_sum
,sum(if_retweet) if_retweet_sum
from tb_user_video_log tvl,tb_video_info tvi
where tvl.video_id=tvi.video_id
group by tag,d) as t1
) as t2
where t2.d between '2021-10-01' and '2021-10-03'
order by t2.tag desc,t2.d
```

主要是采用了不一样的连接方式。

```sql
with t1 as (select tag,date(start_time) dt,
sum(if_retweet) retweet_cnt,
sum(if_like) like_cnt
from `tb_user_video_log`
join `tb_video_info` using(video_id)
group by 1,2
order by dt desc),

t2 as
(select tag,dt,
sum(like_cnt) over(partition by tag order by dt desc rows between current row and 6 following) sum_like,
max(retweet_cnt) over(partition by tag order by dt desc rows between current row and 6 following) max_retweet
from t1 
group by 1,2)

select * from t2
where dt between '2021-10-01' and '2021-10-03'
```

## 六、问题：找出近一个月发布的视频中热度最高的top3视频。

![Untitled](../../attachments/18e35c84-1701-4f20-9568-5aa4feb3e7f5/Untitled.png)

![Untitled](../../attachments/ca8609c2-2d9d-46c7-bfc3-e4a5a790cfe3/Untitled.png)

**注**：

- 热度=(a*视频完播率+b*点赞数+c*评论数+d*转发数)*新鲜度；
- 新鲜度=1/(最近无播放天数+1)；
- 当前配置的参数a,b,c,d分别为100、5、3、2。
- 最近播放日期以**end_time-结束观看时间**为准，假设为T，则最近一个月按[T-29, T]闭区间统计。
- 结果中热度保留为**整数**，并按热度**降序**排序。

![Untitled](../../attachments/6ca7f0c7-374c-42f0-b56c-7b71d3d4d004/Untitled.png)

解释：
最近播放日期为2021-10-03，记作当天日期；近一个月（2021-09-04及之后）发布的视频有2001、2002、2003、2004，不过2004暂时还没有播放记录；
视频2001完播率1.0（被播放次数4次，完成播放4次），被点赞3次，评论1次，转发2次，最近无播放天数为0，因此热度为：(100*1.0+5*3+3*1+2*2)/(0+1)=122
同理，视频2003完播率0，被点赞数1，评论和转发均为0，最近无播放天数为3，因此热度为：(100*0+5*1+3*0+2*0)/(3+1)=1（1.2保留为整数）。

问题拆解：找出近一个月发布的视频中热度最高的top3视频。

时间条件：date between ’2021-09-04‘ and ’2021-10-03‘

热度：a*视频完播率+b*点赞数+c*评论数+d*转发数*新鲜度

完播率：avg(if (timestampdiff(second,start_time,end_time)≥ duration,  1,0))
点赞数：sum（if if_like）
评论数：sum(if_comment_id is not null, 1,0)
转发数：sum(if_retweet)
新鲜度：2021-10-03 - date（max（end_time）
1/datediff(’2021-10-03’,max(end_time)) + 1
最近没有播放天数为最近end天数和max天数之差。

其他代码分析：

```sql
SELECT video_id,
ROUND((100 * comp_play_rate + 5 * like_cnt + 3 * comment_cnt + 2 * retweet_cnt)
/ (TIMESTAMPDIFF(DAY, recently_end_date, cur_date) + 1), 0) as hot_index
FROM (
SELECT video_id,
AVG(IF(
TIMESTAMPDIFF(SECOND, start_time, end_time)>=duration, 1, 0
)) as comp_play_rate,
SUM(if_like) as like_cnt,
COUNT(comment_id) as comment_cnt,
SUM(if_retweet) as retweet_cnt,
MAX(DATE(end_time)) as recently_end_date,  -- 最近被播放日期
MAX(DATE(release_time)) as release_date,  -- 发布日期
MAX(cur_date) as cur_date  -- 非分组列，加MAX避免语法错误
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
LEFT JOIN (
SELECT MAX(DATE(end_time)) as cur_date FROM tb_user_video_log
) as t_max_date ON 1
GROUP BY video_id
HAVING TIMESTAMPDIFF(DAY, release_date, cur_date) < 30
) as t_video_info
ORDER BY hot_index DESC
LIMIT 3;
```

本题中，主要需要注意新鲜度以及最近一个月的的度量。
on 1的意思就是直接附加到左表的最右位置，不需要任何匹配条件。
本体主要思路是先匠所需要的具体参数查询出来，再通过select子句的方式进行汇总整合。

```sql
SELECT
    video_id,
    ROUND((100 * finished_rate + 
           5 * like_cnt +
           3 * comment_cnt +
           2 * retweet_cnt) / (no_play_record_day_cnt + 1), 0) hot_index # 仔细查看指标定义，尤其是【新鲜度】
FROM (
        SELECT
            i.video_id,
            # 播放率：计算的是每个video_id在近一个月的播放率平均值。
            AVG(TIMESTAMPDIFF(second, start_time, end_time) >= duration) finished_rate, 
            SUM(if_like) like_cnt,
            COUNT(comment_id) comment_cnt, # COUNT会自动过滤空值。
            SUM(if_retweet) retweet_cnt,
            # 没有播放日的计算：从当天开始，到该视频的最后一个日期。
            # 【当天】：所有播放日期中的最大日期
            #【视频的最后播放日期】：按video_id聚合的维度下的最大日期，
						# 注意题目要求以【end-time】为准。
            DATEDIFF(DATE((SELECT MAX(end_time) FROM tb_user_video_log)), 
                     MAX(DATE(end_time))) no_play_record_day_cnt 
				# 注意这里先要取出日期，再取最大值。
        FROM tb_video_info i
        JOIN tb_user_video_log USING(video_id)
        # 【近一个月内发布】的日期筛选
        #【近】：表示从当天开始，即所有播放日期中的最大日期
        # 【一个月内】：表示从当天开始，前推29天 --- 日期前推是【n-1】
        WHERE DATEDIFF(DATE((SELECT MAX(end_time) FROM tb_user_video_log)), DATE(release_time)) <= 29
        GROUP BY 1) t
ORDER BY 2 DESC 
LIMIT 3
```

SELECT MAX(end_time) FROM tb_user_video_log) 是整个表内最大的日期，相当于当前日期，而MAX（date(end_time)）是聚合后每个视频的最后播放日期。当播放次数为0时，最近无播放天数=当前日期-发布日期； 当播放次数不为0时，最近无播放天数=当前日期-最近一次播放日期
date后面加select语句时要有两对括号。
在用不等式进行筛选的时候可以不加if的原因在于不等式返回结果是0/1。

```sql
select t1.video_id
,round(
((sum(case when timestampdiff(second,start_time,end_time)>=duration then 1 else 0 end ))/count(*)*100
+sum(if_like)*5
+count(comment_id)*3
+sum(if_retweet)*2)
*
1/(DATEDIFF((select date(max(end_time)) from tb_user_video_log),date(max(end_time)))+1)
) as hot_index
from tb_user_video_log t1,tb_video_info t2
where t1.video_id=t2.video_id
and DATEDIFF(DATE((SELECT MAX(end_time) FROM tb_user_video_log)),DATE(release_time)) <= 29
group by t1.video_id
order by hot_index desc
limiT 3
```

不需要嵌套子查询。

```sql
WITH t1 AS
(SELECT video_id,
AVG(IF(TIMESTAMPDIFF(SECOND,start_time,end_time)>= duration,1,0)) com_play_rate,
sum(if_like) like_cnt,
sum(if_retweet) retweet_cnt,
count(comment_id) comment_cnt,
max(end_time) id_max_time
FROM tb_user_video_log
JOIN tb_video_info USING(video_id)
WHERE TIMESTAMPDIFF(DAY,start_time,(SELECT max(end_time) FROM tb_user_video_log)) <=29
GROUP BY video_id),

t2 AS
(SELECT max(end_time) m_t
FROM tb_user_video_log),

t3 AS
(SELECT t1.*,TIMESTAMPDIFF(DAY,id_max_time,t2.m_t) no_play
FROM t1,t2)

SELECT video_id,100*com_play_rate+5*like_cnt+3*comment_cnt+2*retweet_cnt/(no_play+1) hot_index
FROM t3
```

## 百度信息流

### 一、统计2021年11月每天的人均浏览文章时长（秒数），结果保留1位小数，并按时长由短到长排序。

![Untitled](../../attachments/ee01ebb8-409a-435b-a07e-2e2defec8c31/Untitled.png)

**场景逻辑说明**：**artical_id-文章ID**代表用户浏览的文章的ID，**artical_id-文章ID**为**0**表示用户在非文章内容页（比如App内的列表页、活动页等）。

![Untitled](../../attachments/c91f3c70-0a80-41a3-bd27-17496db5a500/Untitled.png)

解释：
11月1日有2个人浏览文章，总共浏览时长为31+24+11=66秒，人均浏览33秒；
11月2日有2个人浏览文章，总共时长为50+23=73秒，人均时长为36.5秒。

问题拆解：

统计2021年11月每天的人均浏览文章时长（秒数），结果保留1位小数，并按时长由短到长排序。

2021年11月：where date（in_time）= ‘2021-11’
每天的人均浏览文章时长：group by date(in_time) dt
round(avg(timestampdiff(second,in_time,out_time/)) ,0) avg_viiew_len_sec
人均浏览文章时长错误写法。
order by avg_viiew_len_sec

其他代码分析

```sql
select
date(in_time) dt,
round(sum(timestampdiff(second,in_time,out_time)) / count(distinct uid),1) avg_lensec
from tb_user_log
where date_format(in_time,"%Y-%m") = "2021-11" and artical_id  != 0
group by dt
order by avg_lensec
```

注意人均浏览文章时长的写法以及date_format函数的使用。

```sql
SELECT dt, ROUND(SUM(view_len_sec) / COUNT(DISTINCT uid), 1) as avg_view_len_sec
FROM (
SELECT uid, DATE(in_time) as dt,
TIMESTAMPDIFF(SECOND, in_time, out_time) as view_len_sec
FROM tb_user_log
WHERE artical_id != 0 AND DATE_FORMAT(in_time, "%Y%m") = "202111"
) as t_uid_len
GROUP BY dt
ORDER BY avg_view_len_sec;
```

使用子查询可以使逻辑清晰一些，dateformat函数可以自定义格式。

### 2、统计每篇文章同一时刻最大在看人数，如果同一时刻有进入也有离开时，先记录用户数增加再记录减少，结果按最大人数降序。

![Untitled](../../attachments/802d9b22-53aa-4aec-b486-ec766b0ab837/Untitled.png)

**场景逻辑说明**：**artical_id-文章ID**代表用户浏览的文章的ID，**artical_id-文章ID**为**0**表示用户在非文章内容页（比如App内的列表页、活动页等）。

![Untitled](../../attachments/0fba5a44-ff83-48f7-9e97-f5542d2c754d/Untitled.png)

解释：10点0分10秒时，有3个用户正在浏览文章9001；11点01分0秒时，有2个用户正在浏览文章9002。

题目拆解：

统计每篇文章同一时刻最大在看人数，如果同一时刻有进入也有离开时，先记录用户数增加再记录减少，结果按最大人数降序。

其他代码分析：

[利用SUM窗口函数找到同一时刻内的最大计数_牛客博客](https://blog.nowcoder.net/n/18b5596467a643e58e0acd23cf3fae5b?f=comment)

```sql
SELECT
artical_id,
MAX(instant_viewer_cnt) max_uv
FROM (
SELECT
artical_id,
SUM(diff) OVER(PARTITION BY artical_id ORDER BY dt, diff DESC) instant_viewer_cnt
FROM (
SELECT
artical_id, in_time dt, 1 diff
FROM tb_user_log
WHERE artical_id != 0
UNION ALL
SELECT
artical_id, out_time dt, -1 diff
FROM tb_user_log
WHERE artical_id != 0) t1
) t2
GROUP BY 1
ORDER BY 2 DESC
```

通过编码以及sum窗口函数实现瞬时的最大计数。
通过diff desc实现先增加后减少。

```sql
WITH t1 AS
(SELECT artical_id,in_time,
SUM(uv)OVER(PARTITION BY artical_id ORDER BY in_time,uv DESC) uv_cnt
FROM (SELECT uid,artical_id,in_time,1 AS uv FROM tb_user_log
UNION ALL
SELECT uid,artical_id,out_time,-1 AS uv FROM tb_user_log) as uv_table
WHERE artical_id<>0
)
SELECT artical_id,MAX(uv_cnt) max_uv FROM t1
GROUP BY artical_id
ORDER BY max_uv DESC;
```

with as

### 3、统计2021年11月每天新用户的次日留存率（保留2位小数）

![Untitled](../../attachments/e58506a9-3ed9-49ca-95b6-f008bd3bef52/Untitled.png)

**注**：

- 次日留存率为当天新增的用户数中第二天又活跃了的用户数占比。
- 如果**in_time-进入时间**和**out_time-离开时间**跨天了，在两天里都记为该用户活跃过，结果按日期升序。

![Untitled](../../attachments/2659e55c-d220-4333-a655-047b02576525/Untitled.png)

解释：
11.01有3个用户活跃101、102、103，均为新用户，在11.02只有101、103两个又活跃了，因此11.01的次日留存率为0.67；
11.02有104一位新用户，在11.03又活跃了，因此11.02的次日留存率为1.00；
11.03有105一位新用户，在11.04未活跃，因此11.03的次日留存率为0.00；
11.04没有新用户，不输出。

其他代码：

```sql
select t1.dt,round(count(t2.uid)/count(t1.uid),2) uv_rate
from (select uid
,min(date(in_time)) dt
from tb_user_log
group by uid) as t1  -- 每天新用户表
left join (select uid , date(in_time) dt
from tb_user_log
union
select uid , date(out_time)
from tb_user_log) as t2 -- 用户活跃表
on t1.uid=t2.uid
and t1.dt=date_sub(t2.dt,INTERVAL 1 day)
where date_format(t1.dt,'%Y-%m') = '2021-11'
group by t1.dt
order by t1.dt
```

流程：

1. 先查询出每个用户第一次登陆时间（最小登陆时间）--每天新用户表
2. 因为涉及到跨天活跃，所以要进行并集操作，将登录时间和登出时间取并集，这里union会去重--用户活跃表
3. 将每天新用户表和用户活跃表左连接，只有是同一用户并且该用户第2天依旧登陆才会保留整个记录，否则右表记录为空
4. 得到每天新用户第二天是否登陆表后,开始计算每天的次日留存率：根据日期分组计算，次日活跃用户个数/当天新用户个数

注意date_sub函数、union的用法。

```sql
with base as 
(select uid,dt,count(*) over(partition by uid order by dt) as times
from 
(select uid , left(in_time,10) as dt
from tb_user_log
UNION
select uid , left(out_time,10) as dt
from tb_user_log
order by dt,uid)   tmp
order by dt,uid)

select today.dt ,
       round(count(tommorw.dt)/ count(*),2)  
 from 
 base today left join base tommorw
 on today.uid=tommorw.uid and tommorw.dt=TIMESTAMPADD(day,1,today.dt)
 where today.times=1 and today.dt like '2021-11%'
 group by dt
 order by dt
```

1：先将跨天的日期表生成，这种简单的行相加就用union函数就可以，其中union all不去重 而union则会自动过滤重复的行 

2：如何判断新客户，可以理解以前没有出现过，所以可以统计累计出现次数，之前的题目可以学习到 sum+ over（order by）可以求累计和 

3：一般看留存率的题目都可以使用左连接，这样第二天的数据如果缺少就会是null值，非常的常用 4： 一个常用技巧，使用

`with xxxx as  （select xxxx）`

语句可以保存临时select语句，反复运用某个临时表时可以加快速度，节省大量代码长度
timestampadd

### 4.统计活跃间隔对用户分级后，各活跃等级用户占比，结果保留两位小数，且按占比降序排序。

![Untitled](../../attachments/e8f57baf-f680-4854-9ae2-6ce813fd868a/Untitled.png)

**问题**：统计活跃间隔对用户分级后，各活跃等级用户占比，结果保留两位小数，且按占比降序排序。

**注**：

- 用户等级标准简化为：忠实用户(近7天活跃过且非新晋用户)、新晋用户(近7天新增)、沉睡用户(近7天未活跃但更早前活跃过)、流失用户(近30天未活跃但更早前活跃过)。
- 假设**今天**就是数据中所有日期的最大值。
- 近7天表示包含当天T的近7天，即闭区间[T-6, T]。

![Untitled](../../attachments/24b49f41-71e6-4207-b04c-f3f3037c20d9/Untitled.png)

解释：

今天日期为2021.11.04，根据用户分级标准，**用户行为日志表tb_user_log**中忠实用户有：109、108、104；新晋用户有105、102；沉睡用户有103；流失用户有101；共7个用户，因此他们的比例分别为0.43、0.29、0.14、0.14。

其他代码分析

```sql
SELECT user_grade, ROUND(COUNT(uid) / MAX(user_cnt), 2) as ratio
FROM (
    SELECT uid, user_cnt,
        CASE
            WHEN last_dt_diff >= 30 THEN "流失用户"
            WHEN last_dt_diff >= 7 THEN "沉睡用户"
            WHEN first_dt_diff < 7 THEN "新晋用户"
            ELSE "忠实用户"
        END as user_grade
    FROM (
        SELECT uid, user_cnt,
            TIMESTAMPDIFF(DAY,first_dt,cur_dt) as first_dt_diff, 
            TIMESTAMPDIFF(DAY,last_dt,cur_dt) as last_dt_diff
        FROM (
            SELECT uid, MIN(DATE(in_time)) as first_dt,
                MAX(DATE(out_time)) as last_dt
            FROM tb_user_log
            GROUP BY uid
        ) as t_uid_first_last
        LEFT JOIN (
            SELECT MAX(DATE(out_time)) as cur_dt,
                COUNT(DISTINCT uid) as user_cnt
            FROM tb_user_log
        ) as t_overall_info ON 1
    ) as t_user_info
) as t_user_grade
GROUP BY user_grade
ORDER BY ratio DESC;
```

获取每个用户的最早登录时间、最晚登录时间、现在的时间以及用户的个数

获取用户第一次登录时间与现在的时间差、用户最后一次登录时间与现在的时间差

获取每个用户的类型

获取各级活跃用户占比

```sql
select grade ,round(
    count(*)/(select count(distinct uid) from tb_user_log),2) as ration
from 
(
    select case when gap<7 and times!=1 then "忠实用户"
            when gap<7 and times=1 then "新晋用户"
            when gap>=7 and gap<30 then "沉睡用户"
            when gap>=30 then "流失用户" end as grade,
            uid
from(
select uid,min(gap) as gap,max(times) as times
from(
select uid,
     timestampdiff(day,in_time,(select max(in_time) from tb_user_log))
       as gap,
   count(*) over(partition by uid order by in_time) as times
from tb_user_log) tmp
GROUP by uid)  base
) info
GROUP by grade
order by ration desc,grade
```

获取每个用户的登录次数以及距离现在的登录时间（多久没有登录）

获取每个用户最晚的登录时间以及最多登录次数

获取每个用户的类型

获取各级活跃用户占比

```sql
WITH today AS(
SELECT MAX(DATE(in_time)) FROM tb_user_log #今天的日期
)

SELECT 
  user_grade,
  ROUND(COUNT(uid) / (SELECT COUNT(DISTINCT uid) FROM tb_user_log), 2) 
ratio
FROM (
  SELECT 
    uid,
    CASE 
      WHEN MAX(DATE(in_time)) BETWEEN DATE_SUB((SELECT * FROM today), INTERVAL 6 DAY)
                              AND
                              (SELECT * FROM today) #最后活跃在近七天(T-6)
           AND
           MIN(DATE(in_time)) < DATE_SUB((SELECT * FROM today), INTERVAL 6 DAY) #非新晋用户：注册日期在近七天前
           THEN '忠实用户'
      WHEN MIN(DATE(in_time)) BETWEEN DATE_SUB((SELECT * FROM today), INTERVAL 6 DAY) 
                                      AND #新晋用户：首次登陆日期在近七天（T-6）之内
                                      (SELECT * FROM today) THEN '新晋用户'
      WHEN MAX(DATE(in_time)) BETWEEN DATE_SUB((SELECT * FROM today), INTERVAL 29 DAY) 
                              AND #沉睡用户：最后活跃时间在7天之前（T-7），30天之内（T-29）
                              DATE_SUB((SELECT * FROM today), INTERVAL 7 DAY) THEN '沉睡用户'
      ELSE '流失用户'
    END user_grade
  FROM tb_user_log
  GROUP BY 1
) t
GROUP BY 1
ORDER BY 2 DESC
```

### 5.统计每天的日活数及新用户占比

![Untitled](../../attachments/8a4bfdcc-d50e-45d6-b569-a627ac2f57fb/Untitled.png)

**问题**：统计每天的日活数及新用户占比

**注**：

- 新用户占比=当天的新用户数÷当天活跃用户数（日活数）。
- 如果**in_time-进入时间**和**out_time-离开时间**跨天了，在两天里都记为该用户活跃过。
- 新用户占比保留2位小数，结果按日期升序排序。

![Untitled](../../attachments/8ac55ef8-260c-422b-b112-77054d6ce786/Untitled.png)

解释：
2021年10月31日有2个用户活跃，都为新用户，新用户占比1.00；
2021年11月1日有3个用户活跃，其中1个新用户，新用户占比0.33；

```sql
select a.dt,dau,round(ct/dau,2) 
from
(select count(distinct uid) dau,date(in_time) dt 
from `tb_user_log` a
group by dt)a
left join
(select count(uid) ct,date(in_time) dt,out_time from
(select uid,in_time,out_time,count(*) over(partition by uid order by in_time ) times
from `tb_user_log`)a
where times = 1
group by dt)b
on a.dt=b.dt;
```

自己写的

```sql
with t1 as
(select distinct uid,date(in_time) dt,min(date(in_time)) over(partition by `uid`) new_dt from tb_user_log
union 
select distinct uid,date(out_time) dt,min(date(in_time)) over(partition by uid) new_dt from `tb_user_log`)

select dt,count(*) dau,round(sum(if(dt=new_dt,1,0))/count(*),2) uv_new_ratio
from t1
group by dt
order by dt ;
```

先建立一张拥有基本信息的用户活跃基础表

通过dt=new_dt筛选获取新用户

```sql
select a.dt,count(distinct a.uid) dau,round(count(distinct b.uid)/count(distinct a.uid),2)
from 
        (select uid,date(in_time) dt
        from tb_user_log
        union all
        select uid,date(out_time) dt
        from tb_user_log
        group by uid,dt
         ) a
left join
         (select uid,min(date(in_time)) dt
          from tb_user_log
          group by uid
         ) b
on a.uid=b.uid and a.dt=b.dt
group by a.dt
order by a.dt;
```

```sql
select date,count(uid) as dau,
    round( sum(if(times=1,1,0))/count(uid) ,2)
from
(select *,count(*) over (partition by uid order by date ) as times
from
(select uid,left(in_time,10) as date
from tb_user_log
union 
SELECT uid,left(out_time,10) as date
from tb_user_log) tmp) base
GROUP by date
order by date
```

```sql
with t1 as(		# 用户登录表，记录了用户 id 和登录时间，对每天的登录用户进行了去重
    select uid,date(in_time) dt
    from tb_user_log
    union		# union 实现去重，union all 不去重
    select uid,date(out_time) dt
    from tb_user_log
),
t2 as (		# 对每个用户的登录日期进行排序，注册日期的序号是 1
    select
        uid,dt,
        row_number() over(partition by uid order by dt) rn
    from t1
)
# 获得答案
select
    dt,
    count(uid) dau,
    round(sum(if(rn=1,1,0))/count(uid),2) uv_new_ration
from t2
group by dt
order by dt;
```

日活就是每天访问的不同用户数，所以我们首先要得到一张登录表，登录表记录了每天登录的用户，并按天对用户进行了去重，也就是下面的 t1。而要统计新用户的占比，我们就需要识别每天登录用户中哪些用户是新用户（即第一次登录）。一个可行的思路是，使用窗口函数对每个用户的登录日期进行排序得到下面的 t2。统计的时候进行判断，如果统计当天该用户的序号为 1，则表示用户今天是第一次登录，即为新用户。

```sql
with t1 as(
    select uid,date(in_time) dt
    from tb_user_log
    union
    select uid,date(out_time) dt
    from tb_user_log
),
t2 as (		# 得到用户注册表
    select
        uid,min(dt) reg_dt
    from t1
    group by uid
)
select
    dt,
    count(t1.uid) dau,
    round(count(t2.uid)/count(t1.uid),2) uv_new_ration
from t1 left join t2 on t1.uid=t2.uid and t1.dt=t2.reg_dt
group by dt
order by dt;
```

同样的思路得到用户登录表 t1。每个用户的注册日期肯定在登录表中是最小的，因此用 min 函数可以得到用户登录表即下面的 t2。最后在求解答案的时候，用 t1 left join t2，关联的字段是 uid 以及日期，由于使用了 left join，t1 中每个用户所有的登录日期都得到了保留，count 计数即可得到 dau，而 t2 表中不是当天注册的用户 uid 和 reg_dt 都为null，同样使用 count 计数就能得到当天的新用户。

### 6.计算每个用户2021年7月以来每月获得的金币数（该活动到10月底结束，11月1日开始的签到不再获得金币）。结果按月份、ID升序排序。

![Untitled](../../attachments/37575a32-2fe6-4222-b63d-e1d99f2f409f/Untitled.png)

**场景逻辑说明**：

- **artical_id-文章ID**代表用户浏览的文章的ID，特殊情况**artical_id-文章ID**为**0**表示用户在非文章内容页（比如App内的列表页、活动页等）。注意：只有artical_id为0时sign_in值才有效。
- 从2021年7月7日0点开始，用户每天签到可以领1金币，并可以开始累积签到天数，连续签到的第3、7天分别可额外领2、6金币。
- 每连续签到7天后重新累积签到天数（即重置签到天数：连续第8天签到时记为新的一轮签到的第一天，领1金币）

**问题**：计算每个用户2021年7月以来每月获得的金币数（该活动到10月底结束，11月1日开始的签到不再获得金币）。结果按月份、ID升序排序。

**注**：如果签到记录的in_time-进入时间和out_time-离开时间跨天了，也只记作in_time对应的日期签到了。

![Untitled](../../attachments/31a6efc3-3423-484a-abeb-fdb78923b8d9/Untitled.png)

解释：
101在活动期内连续签到了7天，因此获得1*7+2+6=15金币；
102在10.01~10.03连续签到3天获得5金币
10.04断签了，10.05~10.06连续签到2天获得2金币，共得到7金币。

```sql
WITH t1 AS( -- t1表筛选出活动期间内的数据，并且为了防止一天有多次签到活动，distinct 去重
	SELECT
		DISTINCT uid,
		DATE(in_time) dt,
		DENSE_RANK() over(PARTITION BY uid ORDER BY DATE(in_time)) rn -- 编号
	FROM
		tb_user_log
	WHERE
		DATE(in_time) BETWEEN '2021-07-07' AND '2021-10-31' AND artical_id = 0 AND sign_in = 1
),
t2 AS (
	SELECT
	*,
	DATE_SUB(dt,INTERVAL rn day) dt_tmp, 
	case DENSE_RANK() over(PARTITION BY DATE_SUB(dt,INTERVAL rn day),uid ORDER BY dt )%7 -- 再次编号
		WHEN 3 THEN 3
		WHEN 0 THEN 7
		ELSE 1
	END as day_coin -- 用户当天签到时应该获得的金币数
	FROM
	t1
)
	SELECT
		uid,DATE_FORMAT(dt,'%Y%m') `month`, sum(day_coin) coin  -- 总金币数
	FROM
		t2
	GROUP BY
		uid,DATE_FORMAT(dt,'%Y%m')
	ORDER BY
		DATE_FORMAT(dt,'%Y%m'),uid;
```

```sql
select t2.uid,DATE_FORMAT(t2.dt,'%Y%m') month,sum(t2.coin) coin FROM
(select *,row_number() over(PARTITION BY t1.uid,t1.dt2 order by t1.dt) ranking2,
case 
when row_number() over(PARTITION BY t1.uid,t1.dt2 order by t1.dt)%7=3 then 3
when row_number() over(PARTITION BY t1.uid,t1.dt2 order by t1.dt)%7=0 then 7
else 1 end coin 
FROM
(SELECT DISTINCT uid,date(in_time) dt,
row_number() over (partition by uid order by date(in_time)) ranking,
date(in_time)-(row_number() over (partition by uid order by date(in_time))) dt2
FROM tb_user_log
where date(in_time) between '2021-07-07' and '2021-10-31'
and artical_id=0
and sign_in=1)t1
)t2
group by t2.uid,DATE_FORMAT(t2.dt,'%Y%m')
order by t2.uid,DATE_FORMAT(t2.dt,'%Y%m')
;
```

```sql
select uid,date_format(sign_dt,"%Y%m") as mon,sum(coin)
from
(select uid,TIMESTAMPADD(day,-diff+1,sign_dt) as start_dt,
       case (DENSE_RANK() over(partition by uid ,TIMESTAMPADD(day,-diff+1,sign_dt)
                        order by sign_dt))%7  when 3 then 3
                                                 when 0 then 7
                                                 else 1 end as coin,
      sign_dt
from
(select uid,DATE_FORMAT(in_time,"%Y%m%d") as sign_dt,
       DENSE_RANK() over(partition by uid order by DATE_FORMAT(in_time,"%Y%m%d"))
       as diff
from tb_user_log
where DATE_FORMAT(in_time,"%Y%m%d") between "20210707" and "20211031"
      and artical_id=0 and sign_in=1) tmp) base
group by uid,date_format(sign_dt,"%Y%m")
order by mon,uid;
```

## （电商）京东

### 1.请计算商城中2021年每月的GMV，输出GMV大于10w的每月GMV，值保留到整数。

![Untitled](../../attachments/6c63b996-0dba-4c9b-9806-a681a4d9ddd5/Untitled.png)

**场景逻辑说明**：

- 用户将购物车中多件商品一起下单时，订单总表会生成一个订单（但此时未付款，**status-订单状态**为**0**，表示待付款）；
- 当用户支付完成时，在订单总表修改对应订单记录的**status-订单状态**为**1**，表示已付款；
- 若用户退货退款，在订单总表生成一条交易总金额为负值的记录（表示退款金额，订单号为退款单号，**status-订单状态**为2表示已退款）。

**问题**：请计算商城中2021年每月的GMV，输出GMV大于10w的每月GMV，值保留到整数。

**注**：GMV为已付款订单和未付款订单两者之和。结果按GMV升序排序。

![Untitled](../../attachments/bbb4d329-16e5-407c-bac5-dece51e33fcc/Untitled.png)

解释：
2021年10月有3笔已付款的订单，1笔未付款订单，总交易金额为109800；2021年11月有2笔已付款订单，1笔未付款订单，
总交易金额为111900（还有1笔退款订单由于已计算了付款的订单金额，无需计算在GMV中）。

```sql
SELECT date_format(event_time,'%Y-%m') `month`,
       sum(total_amount) GMV
from tb_order_overall
where (status != 2) and year(event_time) = 2021
group by `month`
having GMV > 100000
order by GMV;
```

```sql
select date_format(event_time,'%Y-%m') month1,
sum(total_amount) gmv
from tb_order_overall
where status != 2
and year(event_time) = 2021
group by month1
having sum(total_amount) > 100000
order by sum(total_amount);
```

### 2.请统计2021年10月每个有展示记录的退货率不大于0.5的商品各项指标

![Untitled](../../attachments/6ccb5d6b-1d26-4ec5-ada2-4c125b510d03/Untitled.png)

**注**：

- 商品点展比=点击数÷展示数；
- 加购率=加购数÷点击数；
- 成单率=付款数÷加购数；退货率=退款数÷付款数，
- 当分母为0时整体结果记为0，结果中各项指标保留3位小数，并按商品ID升序排序。

![Untitled](../../attachments/10936441-b548-4fd4-8588-83ddc1c265a9/Untitled.png)

解释：
在2021年10月商品8001被展示了6次，点击了5次，加购了4次，付款了3次，退款了1次，因此点击率为5/6=0.833，加购率为4/5=0.800，
成单率为3/4=0.750，退货率为1/3=0.333（保留3位小数）；

```sql
with t1 as(select product_id,count(product_id) show_cnt,
sum(if_click) click_cnt,
sum(if_cart) cart_cnt,
sum(if_payment) payment_cnt,
sum(if_refund) refund_cnt
from `tb_user_event`
where month(event_time) = 10
group by product_id)
select product_id,
round(click_cnt/show_cnt,3) ctr,
round(cart_cnt/click_cnt,3) cart_rate,
round(payment_cnt/cart_cnt,3) payment_rate,
round(refund_cnt/payment_cnt,3) refund_rate
from t1
where payment_cnt = 0 or refund_cnt/payment_cnt <= 0.5
group by product_id;
```

```sql
select product_id, round(click_cnt/show_cnt, 3) as ctr,
    round(IF(click_cnt>0, cart_cnt/click_cnt, 0), 3) as cart_rate,
    round(IF(cart_cnt>0, payment_cnt/cart_cnt, 0), 3) as payment_rate,
    round(IF(payment_cnt>0, refund_cnt/payment_cnt, 0), 3) as refund_rate
from (
    select product_id, COUNT(1) as show_cnt,
        sum(if_click) as click_cnt,
        sum(if_cart) as cart_cnt,
        sum(if_payment) as payment_cnt,
        sum(if_refund) as refund_cnt
    from tb_user_event
    where DATE_FORMAT(event_time, '%Y%m') = '202110'
    group by product_id
) as t_product_index_cnt
where payment_cnt = 0 or refund_cnt/payment_cnt <= 0.5
order by product_id;
```

### 3.请计算2021年10月以来店铺901中商品毛利率大于24.9%的商品信息及店铺整体毛利率。

![Untitled](../../attachments/90ff0b7a-c47b-4881-afc1-24e10ab2382c/Untitled.png)

![Untitled](../../attachments/c94570ab-d70c-4290-9913-8c1b02266acf/Untitled.png)

![Untitled](../../attachments/9f783641-1428-4f50-9a8f-f5676025ddaf/Untitled.png)

**场景逻辑说明**：

- 用户将购物车中多件商品一起下单时，订单总表会生成一个订单（但此时未付款，**status-订单状态**为**0**表示待付款），在订单明细表生成该订单中每个商品的信息；
- 当用户支付完成时，在订单总表修改对应订单记录的**status-订单状态**为**1**表示已付款；
- 若用户退货退款，在订单总表生成一条交易总金额为负值的记录（表示退款金额，订单号为退款单号，**status-订单状态**为2表示已退款）。

**问题**：请计算2021年10月以来店铺901中商品毛利率大于24.9%的商品信息及店铺整体毛利率。

**注**：商品毛利率=(1-进价/平均单件售价)*100%；

店铺毛利率=(1-总进价成本/总销售收入)*100%。

结果先输出店铺毛利率，再按商品ID升序输出各商品毛利率，均保留1位小数。

![Untitled](../../attachments/b965982c-6eaf-45a0-ba02-06a4f71227f0/Untitled.png)

解释：
店铺901有两件商品8001和8003；8001售出了3件，销售总额为25500，进价总额为18000，毛利率为1-18000/25500=29.4%，8003售出了1件，售价为18000，进价为12000，毛利率为33.3%；
店铺卖出的这4件商品总销售额为43500，总进价为30000，毛利率为1-30000/43500=31.0%

```sql
with t1 as(select a.product_id,in_price,price,event_time,total_amount,cnt from `tb_product_info` a
 join `tb_order_detail`b
on a.product_id = b.product_id
 join `tb_order_overall`c
on b.order_id = c.order_id
where shop_id = 901 
and date(event_time) >= '2021-10-01'),

select '店铺汇总' product_id,concat(round((1-sum(in_price*cnt)/sum(price*cnt))*100,1),'%') profit_rate 
from t1
union
select product_id,concat(round((1-in_price/price)*100,1),'%') profit_rate
from t1
group by product_id;
```

```sql
with t1 as
(select product_id,price,cnt,in_price
from
`tb_order_detail`
join `tb_product_info` using(product_id)
join `tb_order_overall` using(order_id)
where shop_id = 901 and date(event_time) >= '2021-10-01'),
t2 as
(select ifnull(product_id,'店铺汇总') as product_id,
round(100*(1-sum(in_price*cnt)/sum(price*cnt)),1) profit_rate
from t1
group by product_id
with rollup
having profit_rate > 24.9
or product_id is null
order by product_id)
select product_id,concat(profit_rate,'%') profit_rate
from t2;
```

### 4.请统计零食类商品中复购率top3高的商品。

![Untitled](../../attachments/759caf66-b1e7-44f8-9aa2-3a985145b5c9/Untitled.png)

![Untitled](../../attachments/df8dd26a-a990-4e12-949e-7ecf6da69011/Untitled.png)

![Untitled](../../attachments/43d242ae-2de4-474c-b5ac-0673e1f9cf9f/Untitled.png)

**场景逻辑说明**：

- 用户将购物车中多件商品一起下单时，订单总表会生成一个订单（但此时未付款， **status-订单状态-订单状态**为**0**表示待付款），在订单明细表生成该订单中每个商品的信息；
- 当用户支付完成时，在订单总表修改对应订单记录的**status-订单状态-订单状态**为**1**表示已付款；
- 若用户退货退款，在订单总表生成一条交易总金额为负值的记录（表示退款金额，订单号为退款单号，订单状态为**2表示**已退款）。

**问题**：请统计零食类商品中复购率top3高的商品。

**注**：复购率指用户在一段时间内对某商品的重复购买比例，复购率越大，则反映出消费者对品牌的忠诚度就越高，也叫回头率

此处我们定义：某商品复购率 = 近90天内购买它至少两次的人数 ÷ 购买它的总人数

近90天指包含最大日期（记为当天）在内的近90天。结果中复购率保留3位小数，并按复购率倒序、商品ID升序排序

![Untitled](../../attachments/17a226f5-d6be-41ab-a226-ea6da765b3f9/Untitled.png)

解释：
商品8001、8002、8003都是零食类商品，8001只被用户102购买了两次，复购率1.000；
商品8002被101购买了两次，被105购买了1次，复购率0.500；
商品8003被102购买两次，被101和105各购买1次，复购率为0.333。

```sql
with t1 as 
(select order_id,uid,product_id,tag,event_time
from tb_order_detail a
join tb_product_info using(product_id)
join tb_order_overall using(order_id)
where tag = '零食'
and event_time >=(
select date_sub(max(event_time),interval 89 DAY)
from `tb_order_overall`)
order by event_time),

t2 as
(select product_id,uid,if(count(product_id)>1,1,0) repurchase
from t1
group by product_id,uid)

select product_id,sum(repurchase)/count(repurchase) repurchase_rate
from t2
group by product_id
order by repurchase_rate desc,product_id
limit 3;
```

```sql
SELECT product_id,
ROUND(SUM(repurchase) / COUNT(repurchase), 3) as repurchase_rate
FROM (
SELECT uid, product_id, IF(COUNT(event_time)>1, 1, 0) as repurchase
FROM tb_order_detail
JOIN tb_order_overall USING(order_id)
JOIN tb_product_info USING(product_id)
WHERE tag="零食" AND event_time >= (
SELECT DATE_SUB(MAX(event_time), INTERVAL 89 DAY)
FROM tb_order_overall
)
GROUP BY uid, product_id
) as t_uid_product_info
GROUP BY product_id
ORDER BY repurchase_rate DESC, product_id
LIMIT 3;
```

```sql
SELECT 
  product_id,
  ROUND(SUM(IF(buy_times >= 2, 1, 0)) / COUNT(*), 3) repurchase_rate 
        -- if(buy_times>=2,1,0)购买次数如果>=2,则算复购人数
FROM
  (SELECT 
    pi.product_id,
    uid,
    COUNT(*) buy_times -- 某个商品客户购买次数
  FROM
    tb_product_info pi
    LEFT JOIN tb_order_detail od 
      ON pi.product_id = od.product_id 
    LEFT JOIN tb_order_overall oo 
      ON od.order_id = oo.order_id 
  WHERE tag = '零食' -- 零食类商品
    AND DATEDIFF(
      (SELECT 
        MAX(DATE(event_time)) max_time 
      FROM
        tb_order_overall),
      DATE(event_time)
    ) <= 89 -- 近90天
    AND STATUS = 1 -- 有购买的
  GROUP BY pi.product_id,
    uid) tb 
GROUP BY product_id -- 按商品ID进行分组
ORDER BY repurchase_rate DESC,
  product_id -- 按复购率倒序，商品ID升序
LIMIT 3 -- TOP3
```

### 5.请计算2021年10月商城里所有新用户的首单平均交易金额（客单价）和平均获客成本（保留一位小数）。

![Untitled](../../attachments/17889964-ba05-4a95-9d68-efdc41106e41/Untitled.png)

![Untitled](../../attachments/7506514d-7c08-4831-b177-21a5fc650d4d/Untitled.png)

![Untitled](../../attachments/84423f1e-d686-402b-91dc-15b9437a40e4/Untitled.png)

**注**：订单的优惠金额 = 订单明细里的{该订单各商品单价×数量之和} - 订单总表里的{订单总金额} 。

![Untitled](../../attachments/c8ad9eba-a970-4752-8829-221764f18dc9/Untitled.png)

解释：
2021年10月有3个新用户，102的首单为301002，订单金额为235，商品总金额为85+180=265，优惠金额为30；
101的首单为301003，订单金额为300，商品总金额为140+180=320，优惠金额为20；
104的首单为301005，订单金额为160，商品总金额为180，优惠金额为20；
平均首单客单价为(235+300+160)/3=231.7，平均获客成本为(30+20+20)/3=23.3

```sql
with t1 as
(select uid,order_id,product_id,price,cnt,event_time,total_amount,total_cnt
 from `tb_order_detail`
join `tb_order_overall` 
using(order_id)
where month(event_time) = 10),

t2 as
(select uid,
sum(price*cnt)-total_amount cost,
total_amount amount
from t1
group by uid)

select round(avg(amount),1) avg_amount,round(avg(cost),1) avg_cost
from t2;
```

```sql
SELECT
	round( sum( total_amount / total_cnt ), 1 ) AS avg_amount,
	round(( sum( price * cnt )- sum( total_amount / total_cnt )), 1 ) avg_cost
FROM
	tb_order_overall 
JOIN tb_order_detail  
USING ( order_id ) 
WHERE
	YEAR ( event_time )= 2021 
	AND MONTH ( event_time )= 10 
	AND ( uid, event_time ) IN ( SELECT uid, min( event_time ) FROM tb_order_overall GROUP BY uid );
```

```sql
with t as(
	select
		order_id,
		avg(total_amount) total_amount,
		sum(price*cnt)-avg(total_amount) diff
	from tb_order_overall t1
	left join tb_order_detail t2 using(order_id)
	where month(event_time)='10' and (uid,event_time) in (
		select uid,min(event_time) from tb_order_overall group by uid
	) group by order_id
)
select 
	round(avg(total_amount),1) avg_amount,
	round(avg(diff),1) avg_cost from t;
```

### 6.请计算店铺901在2021年国庆头3天的7日动销率和滞销率，结果保留3位小数，按日期升序排序。

**描述**

![Untitled](../../attachments/af20ec9f-cee1-4df0-9b33-179728bd9689/Untitled.png)

![Untitled](../../attachments/79a9be6a-61bc-4b62-8cb2-87c1f441bb40/Untitled.png)

![Untitled](../../attachments/19235d28-3aa2-41e6-952f-a058a0a4f126/Untitled.png)

**问题**：请计算店铺901在2021年国庆头3天的7日动销率和滞销率，结果保留3位小数，按日期升序排序。

**注**：

- 动销率定义为店铺中一段时间内有销量的商品占当前已上架总商品数的比例（有销量的商品/已上架总商品数)。
- 滞销率定义为店铺中一段时间内没有销量的商品占当前已上架总商品数的比例。（没有销量的商品/已上架总商品数)。
- 只要当天任一店铺有任何商品的销量就输出该天的结果，即使店铺901当天的动销率为0。

![Untitled](../../attachments/8d07eddd-47a2-48dc-88fd-1e71608d6ffb/Untitled.png)

解释：
10月1日的近7日（9月25日---10月1日）店铺901有销量的商品有8002，截止当天在售商品数为3，动销率为0.333，滞销率为0.667；
10月2日的近7日（9月26日---10月2日）店铺901有销量的商品有8002、8003，截止当天在售商品数为3，动销率为0.667，滞销率为0.333；
10月3日的近7日（9月27日---10月3日）店铺901有销量的商品有8002、8003、8001，截止当天店铺901在售商品数为3，动销率为1.000，
滞销率为0.000；

```sql
WITH t1 AS
(SELECT DISTINCT(DATE(event_time)) dt,
(SELECT count(DISTINCT(IF(shop_id != 901,NULL,product_id)))
FROM `tb_order_overall`
JOIN `tb_order_detail` USING(order_id)
JOIN `tb_product_info` USING(product_id)
WHERE TIMESTAMPDIFF(DAY,event_time,t1.event_time) BETWEEN 0 AND 6) cnt,
(SELECT count(DISTINCT product_id)
FROM `tb_product_info`
WHERE shop_id = 901) total_cnt
FROM `tb_order_overall` t1
WHERE DATE(event_time) BETWEEN '2021-10-01' AND '2021-10-03')

SELECT dt,round(cnt/total_cnt,3) AS sale_rate,
round(1-cnt/total_cnt,3) unsale_rate
FROM t1
ORDER BY dt;
```

## 出行场景（滴滴打车）

### 1.请统计2021年国庆7天期间在北京市接单至少3次的司机的平均接单数和平均兼职收入（暂不考虑平台佣金，直接计算完成的订单费用总额），结果保留3位小数。

![Untitled](../../attachments/40bd24bd-fd78-4a7f-9b2c-8f01231e67b2/Untitled.png)

![Untitled](../../attachments/4104bb28-6e37-4df1-92f4-4e12e430b0c4/Untitled.png)

**场景逻辑说明**：

- 用户提交打车请求后，在用户打车记录表生成一条打车记录，**order_id-订单号**设为**null**；
- 当有司机接单时，在打车订单表生成一条订单，填充**order_time-接单时间**及其左边的字段，**start_time-开始计费的上车时间**及其右边的字段全部为null，并把**order_id-订单号**和**order_time-接单时间**（**end_time-打车结束时间**）写入打车记录表；若一直无司机接单，超时或中途用户主动取消打车，则记录**end_time-打车结束时间**。
- 若乘客上车前，乘客或司机点击取消订单，会将打车订单表对应订单的**finish_time-订单完成时间**填充为取消时间，其余字段设为**null**。
- 当司机接上乘客时，填充订单表中该**start_time-开始计费的上车时间**。
- 当订单完成时填充订单完成时间、里程数、费用；评分设为**null**，在用户给司机打1~5星评价后填充。

**输出示例**：

示例数据的输出结果如下

![Untitled](../../attachments/206c9cdf-79d5-48ee-8ef4-e5194227325b/Untitled.png)

解释：

在2021年国庆期间北京市的订单中，202共接了3单，兼职收入105；203接了4单，兼职收入137；201共接了1单，但取消了； 接单至少3次的司机有202和203，他两人全部总共接单数为7，总收入为242。因此平均接单数为3.500，平均收入为121.000；

```sql
WITH t1 AS
(SELECT city,driver_id,fare
 FROM `tb_get_car_record`
JOIN `tb_get_car_order`
USING(uid)
WHERE start_time IS NOT NULL
AND YEAR(start_time) = 2021
AND city = '北京'
and DATE_FORMAT(order_time,"%Y%m%d") BETWEEN '20211001' AND '20211007')
,
t2 AS
(SELECT city,driver_id,count(driver_id) num,sum(fare) total_fare
FROM t1
GROUP BY driver_id)

SELECT city,round(AVG(num),3) avg_order_num,round(AVG(total_fare),3) avg_income
FROM t2
GROUP BY city;
```

### 2.请找到2021年10月有过取消订单记录的司机，计算他们每人全部已完成的有评分订单的平均评分及总体平均评分，保留1位小数。先按driver_id升序输出，再输出总体情况。

描述

![Untitled](../../attachments/cf343dc9-6e30-405c-9c72-123a2ce3e885/Untitled.png)

![Untitled](../../attachments/b16323e7-6df0-4bad-8d53-91430dbf3cfb/Untitled.png)

**场景逻辑说明**：

- 用户提交打车请求后，在用户打车记录表生成一条打车记录，**order_id-订单号**设为**null**；
- 当有司机接单时，在打车订单表生成一条订单，填充**order_time-接单时间**及其左边的字段，**start_time-开始计费的上车时间**及其右边的字段全部为**null**，并把**order_id-订单号**和**order_time-接单时间**（**end_time-打车结束时间**）写入打车记录表；若一直无司机接单，超时或中途用户主动取消打车，则记录**end_time-打车结束时间**。
- 若乘客上车前，乘客或司机点击取消订单，会将打车订单表对应订单的**finish_time-订单完成时间**填充为取消时间，其余字段设为**null**。
- 当司机接上乘客时，填充订单表中该**start_time-开始计费的上车时间**。
- 当订单完成时填充订单完成时间、里程数、费用；评分设为**null**，在用户给司机打1~5星评价后填充。

**问题**：请找到2021年10月有过取消订单记录的司机，计算他们每人全部已完成的有评分订单的平均评分及总体平均评分，保留1位小数。先按driver_id升序输出，再输出总体情况。

输出示例:

示例数据的输出结果如下

![Untitled](../../attachments/ef28f76f-bb5b-45c2-853e-4792c2daf9c9/Untitled.png)

解释：

2021年国庆有未完成订单的司机有202和203；202的所有订单评分有：5、4、4，平均分为4.3；203的所有订单评分有：5、5、4、5，平均评分为4.8；总体平均评分为(5+4+4+5+5+4+5)/7=4.6

```sql
WITH t1 AS
(SELECT driver_id
FROM `tb_get_car_record`
JOIN `tb_get_car_order`
USING(uid)
WHERE date_format(order_time,'%Y%m') = '202110'
AND start_time IS NULL)

SELECT driver_id,AVG(grade) avg_grade
FROM `tb_get_car_order`
WHERE driver_id IN t1
GROUP BY driver_id
UNION
SELECT '总体' driver_id,AVG(grade) avg_grade
FROM `tb_get_car_order`
WHERE driver_id IN t1;

SELECT driver_id,round(AVG(grade),1) avg_grade
FROM `tb_get_car_order`
WHERE driver_id IN 
(SELECT driver_id
FROM `tb_get_car_record`
JOIN `tb_get_car_order`
USING(uid)
WHERE date_format(order_time,'%Y%m') = '202110'
AND start_time IS NULL)
GROUP BY driver_id
UNION
SELECT '总体' driver_id,round(AVG(grade),1) avg_grade
FROM `tb_get_car_order`
WHERE driver_id IN
(SELECT driver_id
FROM `tb_get_car_record`
JOIN `tb_get_car_order`
USING(uid)
WHERE date_format(order_time,'%Y%m') = '202110'
AND start_time IS NULL);

```

```sql
SELECT IFNULL(driver_id, "总体") as driver_id,
    ROUND(AVG(grade), 1) as avg_grade
FROM tb_get_car_order
WHERE driver_id in (
    SELECT driver_id
    FROM tb_get_car_order
    WHERE DATE_FORMAT(order_time, "%Y-%m")='2021-10' AND ISNULL(fare)
) AND NOT ISNULL(grade)
GROUP BY driver_id
WITH ROLLUP;
```

```sql
SELECT ifnull(driver_id,'总体') driver_id,
round(AVG(grade),1) avg_grade
FROM `tb_get_car_order`
WHERE driver_id IN
(SELECT driver_id
FROM `tb_get_car_order`
WHERE DATE_FORMAT(order_time, "%Y-%m")='2021-10'
AND fare IS NULL)
AND grade IS NOT NULL
GROUP BY driver_id
WITH ROLLUP;
```

### 3.请统计每个城市中评分最高的司机平均评分、日均接单量和日均行驶里程数。

![Untitled](../../attachments/cb4145d7-d6d1-469f-abd0-f70888b11b40/Untitled.png)

![Untitled](../../attachments/04bd33ce-7b02-4fa3-8d1c-a7e62fa5b386/Untitled.png)

**场景逻辑说明**：

- 用户提交打车请求后，在用户打车记录表生成一条打车记录，**order_id-订单号**设为null；
- 当有司机接单时，在打车订单表生成一条订单，填充**order_time-接单时间**及其左边的字段，**start_time-开始计费的上车时间**及其右边的字段全部为null，并把**order_id-订单号**和**order_time-接单时间**（**end_time-打车结束时间**）写入打车记录表；若一直无司机接单，超时或中途用户主动取消打车，则记录**end_time-打车结束时间**。
- 若乘客上车前，乘客或司机点击取消订单，会将打车订单表对应订单的f**inish_time-订单完成时间**填充为取消时间，其余字段设为**null**。
- 当司机接上乘客时，填充订单表中该**start_time-开始计费的上车时间**。
- 当订单完成时填充订单完成时间、里程数、费用；评分设为**null**，在用户给司机打1~5星评价后填充。

**注**：有多个司机评分并列最高时，都输出。
平均评分和日均接单量保留1位小数，
日均行驶里程数保留3位小数，按日均接单数升序排序。

```python
select city,driver_id,avg_order_num,
avg_mileage
from
(select city,driver_id,round(avg_grade,1) avg_grade,
round(order_num/work_days,1) avg_order_num,
round(total_mileage/work_days,3) avg_mileage,
rank() over(partition by city order by avg_grade desc) rk
FROM
(select driver_id,city,
avg(grade) avg_grade,
count(distinct date(order_time)) work_days,
count(order_time) order_num,
sum(mileage) total_mileage
from `tb_get_car_record`
join `tb_get_car_order` using(order_id)
group by driver_id,city)
a
) b
where rk = 1 
order by avg_order_num;
```

```python
with t1 as 
(select city,driver_id,
avg(grade) avg_grade,
count(order_id) ct_o,
count(distinct(date(order_time))) work_days,
sum(mileage) total_mileage
from `tb_get_car_order`
join `tb_get_car_record` using(order_id)
group by city,`driver_id`)

 select city,driver_id,round(avg_grade,1) avg_grade,
round(ct_o/work_days,1) avg_order_num,
round(total_mileage/work_days,3) avg_mileage
 from t1
 order by avg_grade desc
 limit 1;
```

### 4.请统计国庆头3天里，每天的近7日日均订单完成量和日均订单取消量，按日期升序排序。结果保留2位小数。

![Untitled](../../attachments/05b87143-964b-441d-91e2-c33284d328d4/Untitled.png)

 

解释：

2021年9月25到10月3日每天的订单完成量为：2、1、1、1、1、2、2、3、1；每天的订单取消量为：0、1、0、0、0、0、0、1、1；因此10.1到10.3期间的近7日订单完成量分别为10、11、11，因此日均订单完成量为：1.43、1.57、1.57；近7日订单取消量分别为1、2、2，因此日均订单取消量为0.14、0.29、0.29；

```python
SELECT dt,
round(sum(finish) over(ORDER BY dt ROWS 6 preceding)/7,2) finish_num,
round(sum(cancel) over(ORDER BY dt ROWS 6 preceding)/7,2) cancel_num
FROM
(SELECT DATE(order_time) dt,sum(CASE WHEN start_time IS NOT NULL THEN 1 ELSE 0 END) finish,
sum(CASE WHEN start_time IS NULL THEN 1 ELSE 0 END ) cancel
FROM tb_get_car_order
GROUP BY dt) t1
ORDER BY dt
LIMIT 6,9
```

```sql
select *
from(select dt,
       round(sum(finish_num)over(order by dt rows 6 preceding)/7,2) as finish_num_7d,
       round(sum(cancel_num)over(order by dt rows 6 preceding)/7,2) as cancel_num_7d
     from(select date(order_time) dt,
            sum(case when start_time is not null then 1 else 0 end) as finish_num,
            sum(case when start_time is null then 1 else 0 end) as cancel_num
          from tb_get_car_order
          group by date(order_time)
          order by dt) t ) a 
where dt between '2021-10-01' and '2021-10-03'
```

```sql
select dt,round(finish_num/7,2) finish_num_7d,
round(cancel_num/7,2) cancel_num_7d
from
(select distinct date(order_time) dt,
(select sum(if(start_time is null,0,1)) 
from tb_get_car_order
where timestampdiff(day,date(order_time),dt) between 0 and 6
)  finish_num,
(select sum(if(start_time is null,1,0)) 
from tb_get_car_order
where timestampdiff(day,date(order_time),dt) between 0 and 6
)  cancel_num
from 
tb_get_car_order t1
where 
date(order_time) between '2021-10-01' and '2021-10-03')t2
```

```python
sum(finish) over(order by dt range interval 6 day preceding)
天数的问题
```

### 5.统计周一到周五各时段的叫车量、平均等待接单时间和平均调度时间。全部以**event_time-开始打车时间**为时段划分依据，平均等待接单时间和平均调度时间均保留1位小数，平均调度时间仅计算完成了的订单，结果按叫车量升序排序。

**注**：

- 不同时段定义：早高峰 [07:00:00 , 09:00:00)、工作时间 [09:00:00 , 17:00:00）、晚高峰 [17:00:00 , 20:00:00）、休息时间 [20:00:00 , 07:00:00）
- 时间区间左闭右开（即7:00:00算作早高峰，而9:00:00不算做早高峰）
- 从开始打车到司机接单为等待接单时间，从司机接单到上车为调度时间。

**输出示例**：

示例数据的输出结果如下：

解释：订单9017打车开始于11点整，属于工作时间，等待时间30秒，调度时间为1分40秒，示例数据中工作时间打车订单就一个，平均等待时间0.5分钟，平均调度时间1.7分钟。

```python
SELECT period, COUNT(1) as get_car_num,
    ROUND(AVG(wait_time/60), 1) as avg_wait_time,
    ROUND(AVG(dispatch_time/60), 1) as avg_dispatch_time
FROM (
    SELECT event_time,
        CASE
            WHEN HOUR(event_time) IN (7, 8) THEN '早高峰'
            WHEN HOUR(event_time) BETWEEN 9 AND 16 THEN '工作时间'
            WHEN HOUR(event_time) IN (17, 18, 19) THEN '晚高峰'
            ELSE '休息时间'
        END as period,
        TIMESTAMPDIFF(SECOND, event_time, end_time) as wait_time,
        TIMESTAMPDIFF(SECOND, order_time, start_time) as dispatch_time
    FROM tb_get_car_record
    JOIN tb_get_car_order USING(order_id)
    WHERE DAYOFWEEK(event_time) BETWEEN 2 AND 6
) as t_wait_dispatch_time
GROUP BY period
ORDER BY get_car_num;
```

```python
select period,count(*) get_car_num, ROUND(AVG(wait_time),1) avg_wait_time,
    ROUND(AVG(dispatch_time),1) avg_dispatch_time
from (
  select a.order_id
  ,TIMESTAMPDIFF(SECOND,event_time,order_time)/60 wait_time
  ,TIMESTAMPDIFF(SECOND,order_time,start_time)/60 dispatch_time
  ,CASE WHEN DATE_FORMAT(event_time,'%H-%i-%s') >= '07-00-00' AND DATE_FORMAT(event_time,'%H-%i-%s') < '09-00-00' THEN '早高峰'
                WHEN DATE_FORMAT(event_time,'%H-%i-%s') >= '09-00-00' AND DATE_FORMAT(event_time,'%H-%i-%s') < '17-00-00' THEN '工作时间'
                WHEN DATE_FORMAT(event_time,'%H-%i-%s') >= '17-00-00' AND DATE_FORMAT(event_time,'%H-%i-%s') < '20-00-00' THEN '晚高峰'
                ELSE '休息时间'
                end period
  from tb_get_car_record a
  inner join tb_get_car_order b
  on a.order_id=b.order_id
  where date_format(event_time,'%W') not in ('Saturday','Sunday')
) as t
group by period
ORDER BY get_car_num
```

```python
with t1 as
(select order_id,
timestampdiff(second,event_time,order_time)/60 wait_time,
timestampdiff(second,order_time,start_time)/60 dispatch_time,
case  
when date_format(event_time,'%H-%i-%s')>= '07-00-00' and date_format(event_time,'%H-%i-%s')< '09-00-00' then '早高峰'
when date_format(event_time,'%H-%i-%s')>= '09-00-00' and date_format(event_time,'%H-%i-%s')< '17-00-00' then '工作时间'
when date_format(event_time,'%H-%i-%s')>= '17-00-00' and date_format(event_time,'%H-%i-%s')< '20-00-00' then '晚高峰'
else '休息时间' end
period
from `tb_get_car_order`
join `tb_get_car_record` using(order_id)
where date_format(event_time,'%w') not in (6,7))
select 
period,
count(*) avg_car_num,
round(avg(wait_time),1) avg_wait_time,
round(avg(dispatch_time),1) avg_dispatch_time
from t1
group by period
order by avg_wait_time;
自己写的，注意时间以及groupby
timestampdiff
dayofweek
date_format()
```

### 6.**请统计各个城市在2021年10月期间，单日中最大的同时等车人数。**

**注**:   等车指从开始打车起，直到取消打车、取消等待或上车前的这段时间里用户的状态。
如果同一时刻有人停止等车，有人开始等车，等车人数记作先增加后减少。
结果按各城市最大等车人数升序排序，相同时按城市升序排序。

**输出示例**：
示例结果如下

![Untitled](../../attachments/5139163e-4575-4311-8191-81adbafc289c/Untitled.png)

解释：由打车订单表可以得知北京2021年10月20日有8条打车记录，108号乘客从08:00:00等到08:03:00，118号乘客从08:00:10等到08:04:50....,由此得知08:02:00秒时刻，共有5人在等车。

```python
select city,max(uv_cnt) max_wait_uv from(select city,sum(uv) over(partition by city order by uv_time,uv desc) uv_cnt
FROM
(select city,
event_time uv_time,
1 as uv from `tb_get_car_record`
union all
select city,
end_time uv_time,
-1 uv from `tb_get_car_record` where order_id is null
union all
select city,
ifnull(start_time,finish_time) uv_time,
-1 uv from `tb_get_car_order` 
left join `tb_get_car_record` using(order_id)) t
where date_format(uv_time,'%Y%m')='202110') t1
group by city
order by max_wait_uv,city;
```

## **某宝店铺分析（电商模式）**

### 1.请你统计每款的SPU（货号）数量，并按SPU数量降序排序，以上例子的输出结果如下：

![Untitled](../../attachments/e438e0da-11a3-4382-9464-a7fb9bbfc46e/Untitled.png)

```sql
select  `style_id`,count(item_id) spu_num
from product_tb
group by style_id
order by spu_num desc;
```

### 2.请你统计实际总销售额与客单价（人均付费，总收入/总用户数，结果保留两位小数），以上例子的输出结果如下：

![Untitled](../../attachments/849a0cad-97ad-400d-9b1f-de4f911d7050/Untitled.png)

```sql
select sum(sales_price) sales_total,
round(sum(sales_price)/count(distinct user_id),2) per_trans 
from sales_tb
where date_format(sales_date,'%Y%m') = 202111;
```

### 3.请你统计折扣率（GMV/吊牌金额，GMV指的是成交金额），以上例子的输出结果如下（折扣率保留两位小数）：

![Untitled](../../attachments/b0cd09f2-24bb-4d06-b633-ff4ade9f4823/Untitled.png)

```sql
select round(sum(sales_price)/sum(tag_price*sales_num)*100,2) 'discount_rate(%)'
from product_tb a
left join sales_tb b
on a.item_id = b.item_id;
```

### 4.请你统计每款的动销率（pin_rate，有销售的SKU数量/在售SKU数量）与售罄率（sell-through_rate，GMV/备货值，备货值=吊牌价*库存数），按style_id升序排序，以上例子的输出结果如下：

![Untitled](../../attachments/065d5df6-e36e-4000-9aab-cce02124fbab/Untitled.png)

```sql
select style_id,
    round(100*sum(num)/ (sum(inventory)-sum(num)),2) as 'pin_rate(%)',
    round(100*sum(item_GMV)/ sum(inventory*tag_price),2) as 'sell-through_rate(%)'
from product_tb a
join 
(select item_id,
    sum(sales_num) as num,
    sum(sales_price) as item_GMV
 from sales_tb
 group by item_id) as b
on a.item_id=b.item_id
group by style_id
order by style_id
直接做连接做计算会导致有重复购买记录的商品的inventory多次计算，计算结果会变小。 要将两个表的计算分开进行。
```

### 5.请你统计连续2天及以上在该店铺购物的用户及其对应的次数（若有多个用户，按user_id升序排序），以上例子的输出结果如下：

![Untitled](../../attachments/4503c352-b4d8-4bf7-9734-27ff687f6718/Untitled.png)

```sql
with t1 as
(SELECT DISTINCT sales_date,user_id,
DENSE_RANK()OVER(PARTITION BY user_id ORDER BY sales_date)rk 
FROM sales_tb)
select user_id,count(1) days_count
from t1
group by user_id,DATE_SUB(sales_date,INTERVAL rk DAY) 
having count(*) >=2;
```

group by 也可以判断连续

## 牛客网

### 1.请你统计每个科目的转换率（sign_rate(%)，转化率=报名人数/浏览人数，结果保留两位小数）。

```sql
select a.course_id,course_name,
concat(round(100*sum(if(if_sign=1,1,0))/sum(if(if_vw=1,1,0)),2),'%') 'sign_rate(%)'
from
course_tb a
join behavior_tb b
on a.course_id = b.course_id
group by course_id,course_name
order by course_id;
```

```sql
SELECT course_id,course_name,ROUND(SUM(if_sign)*100/SUM(if_vw),2) 'sign_rate(%)'
FROM behavior_tb JOIN course_tb USING(course_id) GROUP BY course_id,course_name ORDER BY course_id;
```

### 2.请你统计直播开始时（19：00），各科目的在线人数，以上例子的输出结果为（按照course_id升序排序）

```sql
select course_id,course_name,count(distinct user_id) online_num
from attend_tb
join course_tb
using(course_id)
where date_format(in_datetime,'%H%i') <= 1900
and  date_format(out_datetime,'%H%i') > 1900
group by course_id,course_name;
```

```sql
select a.course_id,
       b.course_name, 
       count(distinct user_id) online_num
from attend_tb a
left join course_tb b
on a.course_id = b.course_id
where '19:00' between DATE_FORMAT(in_datetime,'%H:%i') and DATE_FORMAT(out_datetime,'%H:%i')
group by a.course_id,b.course_name
order by a.course_id
```

```sql
select course_id,
course_name,max(sums) as online_num 
from 
( select *, 
sum(tag) over(PARTITION BY course_id order by times rows unbounded preceding) as sums 
from 
(select user_id,course_id,in_datetime as times,'1' as tag from attend_tb 
union 
select user_id,course_id,out_datetime as times,'-1' as tag from attend_tb order by times) as t 
left outer join course_tb using(course_id) 
where time(times)<='19:00:00')as t2 
group by course_id,course_name;
```

### 3.请你统计每个科目的平均观看时长（观看时长定义为离开直播间的时间与进入直播间的时间之差，单位是分钟），输出结果按平均观看时长降序排序，结果保留两位小数

![Untitled](../../attachments/83faf3f0-9a80-401e-95f8-c164a1845fce/Untitled.png)

```sql
select course_name,round(avg(timestampdiff(minute,in_datetime,out_datetime)),2) avg_len
from course_tb
join attend_tb using(course_id)
group by course_name
order by avg_len desc
```

### 4.请你统计每个科目的出勤率（attend_rate(%)，结果保留两位小数），出勤率=出勤（在线时长10分钟及以上）人数 / 报名人数，输出结果按course_id升序排序，以上数据的输出结果如下：

![Untitled](../../attachments/8ecdba1b-5162-4a03-b016-feea2250d88a/Untitled.png)

```sql
with t1 as
(select course_id,
count(distinct case when timestampdiff(minute,in_datetime,out_datetime)>=10 then user_id else null end) cc
from attend_tb
group by course_id),

t2 as
(select course_id,course_name from course_tb),

t3 as
(select course_id,sum(if_sign) num from `behavior_tb`
group by course_id)

select course_id,course_name,100*t1.cc/t3.num attend_rate
from t1
join t2 using(course_id)
join t3 using(course_id)
order by course_id;
```

### 5.请你统计每个科目最大同时在线人数（按course_id排序），以上数据的输出结果如下：

![Untitled](../../attachments/cbe6ccbc-7292-4a92-ae51-1bbcb7482cc2/Untitled.png)

```sql
with t1 as
(select course_id,course_name ,
in_datetime dt,
1 as line 
from attend_tb
join course_tb
using(course_id)
union all
select course_id,course_name ,
out_datetime dt,
-1 as line 
from attend_tb
join course_tb
using(course_id)),
t2 as
(select course_id,course_name,
sum(line) over(partition by course_id order by dt,line desc) num
from t1)
select course_id,course_name,max(num) max_num
from t2
group by course_id,course_name
order by max_num desc;
```

## 知乎

### 1.请你统计11月份日人均回答量（回答问题数量/答题人数），按回答日期排序，结果保留两位小数，以上例子的输出结果如下：

![Untitled](../../attachments/fcff32e6-45c3-4714-84c1-35d175c7492b/Untitled.png)

```sql
select answer_date,
round(count(author_id)/count(distinct author_id),2) per_num
FROM
answer_tb
where month(answer_date) = 11
group by answer_date
order by answer_date;
```

### 2.回答字数大于等于100字的认为是高质量回答，请你统计某乎问答高质量的回答中用户属于1-2级、3-4级、5-6级的数量分别是多少，按数量降序排列，以上例子的输出结果如下：

![Untitled](../../attachments/9798e9bd-d69e-4e84-93f9-87f27b401011/Untitled.png)

```sql
select level_cut,count( author_id) num
from
(select author_id,
case when author_level = 1 or author_level = 2 then '1-2级'
	when author_level =3 or author_level =4 then '3-4级'
	else '5-6级' end level_cut
from answer_tb
join author_tb
using(author_id)
where char_len >= 100) t1
group by level_cut
order by num desc;
```

```sql
select 
case when author_level in (1,2) then '1-2级'
	when author_level in (3,4) then '3-4级'
	else '5-6级' end level_cut
	,count( author_id) num
from answer_tb
join author_tb
using(author_id)
where char_len >= 100
group by level_cut;
```

### 3.请你统计11月份单日回答问题数大于等于3个的所有用户信息（author_date表示回答日期、author_id表示创作者id，answer_cnt表示回答问题个数），以上例子的输出结果如下：

![Untitled](../../attachments/4f5ef745-6c48-4405-9524-f2821540d834/Untitled.png)

注：若有多条数据符合条件，按answer_date、author_id升序排序。

```sql
select answer_date,author_id,count(issue_id) answer_cnt
from answer_tb
group by answer_date,author_id
having answer_cnt>=3;
```

### 4.请你统计回答过教育类问题的用户里有多少用户回答过职场类问题，以上例子的输出结果如下：

![Untitled](../../attachments/bafa8d16-4410-4cd6-adbc-1d58605c5ab6/Untitled.png)

```sql
select count(author_id) num
from issue_tb
join answer_tb
using(issue_id)
where issue_type = 'Career' 
and author_id in
(select author_id
from issue_tb
join answer_tb
using(issue_id)
where issue_type = 'Education');
```

### 5.请你统计最大连续回答问题的天数大于等于3天的用户及其等级（若有多条符合条件的数据，按author_id升序排序），以上例子的输出结果如下：

![Untitled](../../attachments/eaed67b4-673e-4d16-bf32-9a32910baaa6/Untitled.png)

```sql
with t1 as
(select author_id,answer_date,max(author_level) au
from author_tb
join answer_tb using(author_id)
group by author_id,answer_date
order by author_id)
 
select author_id,max(au) author_level,
count(answer_date) days_cnt
from t1
group by author_id
having days_cnt >=3
```

```sql
select a.author_id,b.author_level,a.days_cnt FROM
(select t1.author_id,
count(distinct t1.answer_date) days_cnt
from 
(
select t.author_id,
t.answer_date,
t.answer_date-t.ranking dt
FROM
(
select author_id,
answer_date,
dense_rank() over (PARTITION BY author_id order by answer_date) ranking
from answer_tb
)t
)t1
GROUP BY t1.author_id,t1.dt
having count(distinct t1.answer_date)>=3)a
LEFT JOIN author_tb b
on a.author_id=b.author_id
order by a.author_id;
```

## 董旭阳

### 1、员工考勤记录：统计2021年1月的员工缺勤记录。

```sql
SELECT c.calendar_date,e.emp_name,a.clock_in,a.clock_out ,
CASE 
WHEN a.clock_out IS NULL THEN '缺勤'
WHEN extract(HOUR FROM a.clock_in)>=9 THEN '迟到'
ELSE '早退'
END '考勤状态'
FROM calendar c
CROSS JOIN employee e
LEFT JOIN attendance a
ON (a.check_date=c.calendar_date AND a.emp_id = e.emp_id)
WHERE c.calendar_year = 2021
AND c.calendar_month = 1
AND c.is_work_day = 'Y'
AND (a.id IS NULL -- attendance记录为空，肯定是缺席
	OR a.clock_out IS NULL -- 没有签退
	OR a.clock_in IS NULL
	OR extract(HOUR FROM a.clock_in)>=9
	OR extract(HOUR FROM a.clock_out)<18 );
```

统计缺勤记录，先找到全勤记录，然后再left join 现在的attendance记录，再对attandance进行筛选。

### 2、发放礼品：

公司即将成立20周年，打算给全体员工发放一个周年庆礼品。
发放礼品的规则如下
截至2020年入职年限不满10年的员工，男性员工的礼,品为手表一块，女性员工的礼品为化妆品一套
截至2020年入职年限满10年不满15年的员工，男性员工的礼品为手机一部，女性员工的礼品为项链一条
截至2020入职年限满15年的员工，不论男女礼品统一为电脑一台。

```sql
SELECT emp_name,sex,hire_date,
CASE 
WHEN extract(YEAR FROM hire_date)>2011 AND sex = '男' THEN '手表'
WHEN extract(YEAR FROM hire_date)>2011 AND sex = '女' THEN '化妆品'
WHEN extract(YEAR FROM hire_date)>2006 AND sex = '男' THEN '手机'
WHEN extract(YEAR FROM hire_date)>2006 AND sex = '男' THEN '项链'
ELSE '电脑' 
END '礼品' 
FROM employee;
```

### 用sql实现数据透视表

![Untitled](../../attachments/1fd58240-b39c-4ccf-8a93-99103a851a33/Untitled.png)

```sql
SELECT coalesce(product,'--') '产品',
	   coalesce(channel,'--') '渠道',
	    sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '1月',
	   sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '2月',
	   sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '3月',
	   sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '4月',
	   sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '5月',
	   sum(CASE extract(MONTH FROM saledate) WHEN 1 THEN amount END) '6月',
	   sum(amount) '合计'  	   
FROM sales_data a
GROUP BY product,channel
WITH ROLLUP;
```

### 行业转换

![Untitled](../../attachments/e7dfb2cd-8f65-4537-ab57-f2364f183bcf/Untitled.png)

```sql
SELECT sname '姓名',
sum(CASE cname WHEN '语文' THEN grade END) '语文',
sum(CASE cname WHEN '数学' THEN grade END) '数学',
sum(CASE cname WHEN '英语' THEN grade END) '英语',
sum(grade) '总分'
FROM t_score
GROUP BY sname;
```

### 畅销商品分析

![Untitled](../../attachments/53eb9d09-ac3d-4016-af05-f08bbe91fad8/Untitled.png)

### 自建商品销售占比

![Untitled](../../attachments/c7c56f60-e44e-405f-b5a8-5b3ef90e7b18/Untitled.png)

```sql
SELECT seller_id,sum(CASE source_type WHEN 1 THEN order_cnt ELSE 0 END)/sum(order_cnt) ratio
FROM t4
GROUP BY seller_id;
```

### 累计销售额

![Untitled](../../attachments/7816018a-b772-40cd-8e86-8b5ef38400af/Untitled.png)

```sql
SELECT s.user_id,s.first_day,sum(t3.amount) FROM
(SELECT user_id,min(sell_day) first_day
 FROM t3
 GROUP BY user_id)s
 JOIN t3
 ON t3.user_id = s.user_id
 AND (t3.sell_day BETWEEN s.first_day AND s.first_day + INTERVAL '30' DAY)
 GROUP BY s.user_id,s.first_day
```

### 直播间的人气

![Untitled](../../attachments/3d45a207-d25e-4473-9f72-d2a38df1fe62/Untitled.png)

```sql
SELECT t1.author_id,t1.live_id,coalesce(sum(t2.watching_duration/t1.live_duration),0) acu
FROM t1 
LEFT JOIN t2
USING(live_id)
GROUP BY t1.author_id,t1.live_id;
```

[[Notion导出/trash/summary/SQL/instagram 用户分析|instagram 用户分析]]