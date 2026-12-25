# instagram 用户分析

项目描述：用户分析是追踪用户如何参与和与我们的数字产品（软件或移动应用程序）互动的过程，旨在为营销、产品和开发团队提供业务洞察。这些洞察力将被业务各团队用于推出新的营销活动、决定为应用程序开发哪些功能、通过衡量用户参与度来跟踪应用程序的成功，并在帮助业务增长的同时改进用户体验。您正在与Instagram的产品团队合作，产品经理要求您就管理团队提出的问题提供洞察力。

您需要提供详细的报告，回答以下问题：

A) 营销：营销团队希望推出一些活动，并需要您提供以下帮助：

1. 奖励最忠诚的用户：即使用平台时间最长的用户。您的任务：从所提供的数据库中找出Instagram的5名最古老的用户。
2. 提醒不活跃用户开始发布内容：通过发送宣传邮件鼓励他们发布第一张照片。您的任务：找出那些在Instagram上从未发布过一张照片的用户。
3. 宣布竞赛获胜者：团队发起了一项竞赛，获得在一张照片上获得最多点赞的用户将成为竞赛的获胜者，现在他们希望宣布获胜者。您的任务：确定竞赛的获胜者，并向团队提供他们的详细信息。
4. 哈希标签研究：一家合作品牌想知道在发布内容时使用哪些哈希标签能够吸引最多的用户。您的任务：确定并建议平台上使用最多的前5个常用哈希标签。
5. 推出广告活动：团队想知道哪一天是启动广告活动的最佳时机。您的任务：大多数用户在一周的哪一天注册？提供何时安排广告活动的洞察力。

B) 投资者指标：我们的投资者想知道Instagram是否表现良好，并且是否会变得像Facebook一样过时，他们希望从以下几个方面评估该应用：

1. 用户参与度：用户是否仍然活跃并在Instagram上发布内容，还是他们发布的帖子较少。您的任务：提供平均每个用户在Instagram上发布帖子的次数。还要提供Instagram上的总照片数/总用户数。
2. 机器人和虚假账户：投资者想知道平台是否充斥着虚假和假账户。您的任务：提供关于在该网站上对每张照片点赞的用户（机器人）的数据（因为普通用户无法做到这一点）。

项目目的：
Instagram推出新的营销活动、决定为应用程序开发哪些功能、通过衡量用户参与度来跟踪应用程序的成功，并在帮助业务增长的同时改进用户体验。

项目内容：
配合营销团队基于用户使用时间的长短、活跃程度确定用户类型进行精准营销
确定启动广告活动的具体日期、识别用户常用标签类型
统计用户参与度、确定僵尸账户的占比

项目业绩

找出并奖励Instagram最忠诚用的5名用户，发送促销邮件促进不活跃用户参与。

提供常用的前5个标签，以帮助合作品牌达到更多用户。

推荐最佳广告投放日期。

计算平均用户每天发布帖子的次数，衡量用户活跃度。

提供Instagram的总照片数和总用户数，展示平台规模。

识别可能的机器人和虚假账户，保持平台真实性。

```sql
/*We want to reward our users who have been around the longest.  
Find the 5 oldest users.*/
查找最忠实的用户
SELECT * FROM users
ORDER BY created_at
LIMIT 5;

/*What day of the week do most users register on?
We need to figure out when to schedule an ad campgain*/
哪一天是启动广告的最佳日期。大多数用户在一周中的哪一天注册？
SELECT date_format(created_at,'%W') AS 'day of the week', COUNT(*) AS 'total registration'
FROM users
GROUP BY 1
ORDER BY 2 DESC;

/*version 2*/
SELECT 
    DAYNAME(created_at) AS day,
    COUNT(*) AS total
FROM users
GROUP BY day
ORDER BY total DESC
LIMIT 2;

/*We want to target our inactive users with an email campaign.
Find the users who have never posted a photo*/
找到从未在 Instagram 上发布过照片的用户
SELECT username
FROM users
LEFT JOIN photos ON users.id = photos.user_id
WHERE photos.id IS NULL;

/*We're running a new contest to see who can get the most likes on a single photo.
WHO WON??!!*/
宣布比赛获胜者：团队发起了一场比赛，在单张照片上获得最多赞的用户将赢得比赛，现在他们希望宣布获胜者。您的任务：确定比赛的获胜者并向团队提供他们的详细信息
SELECT users.username,photos.id,photos.image_url,COUNT(*) AS Total_Likes
FROM likes
JOIN photos ON photos.id = likes.photo_id
JOIN users ON users.id = likes.user_id
GROUP BY photos.id
ORDER BY Total_Likes DESC
LIMIT 1;

/*version 2*/
SELECT 
    username,
    photos.id,
    photos.image_url, 
    COUNT(*) AS total
FROM photos
INNER JOIN likes
    ON likes.photo_id = photos.id
INNER JOIN users
    ON photos.user_id = users.id
GROUP BY photos.id
ORDER BY total DESC
LIMIT 1;

/*Our Investors want to know...
How many times does the average user post?*/
/*total number of photos/total number of users*/
用户参与度：用户是否仍然活跃并在 Instagram 上发帖，或者他们发帖的次数减少了。您的任务：提供平均用户在 Instagram 上发帖的次数。
SELECT ROUND((SELECT COUNT(*)FROM photos)/(SELECT COUNT(*) FROM users),2);

/*user ranking by postings higher to lower*/
每个用户发贴次数排序
SELECT users.username,COUNT(photos.image_url)
FROM users
JOIN photos ON users.id = photos.user_id
GROUP BY users.id
ORDER BY 2 DESC;

/*Total Posts by users (longer versionof SELECT COUNT(*)FROM photos) */
共发了多少
SELECT SUM(user_posts.total_posts_per_user)
FROM (SELECT users.username,COUNT(photos.image_url) AS total_posts_per_user
		FROM users
		JOIN photos ON users.id = photos.user_id
		GROUP BY users.id) AS user_posts;

/*total numbers of users who have posted at least one time */
多少用户发帖
SELECT COUNT(DISTINCT(users.id)) AS total_number_of_users_with_posts
FROM users
JOIN photos ON users.id = photos.user_id;

/*A brand wants to know which hashtags to use in a post
What are the top 5 most commonly used hashtags?*/
标签研究：合作伙伴品牌想知道在帖子中使用哪些标签才能覆盖平台上的最多人。您的任务：识别并建议平台上最常用的 5 个主题标签
SELECT tag_name, COUNT(tag_name) AS total
FROM tags
JOIN photo_tags ON tags.id = photo_tags.tag_id
GROUP BY tags.id
ORDER BY total DESC;

/*We have a small problem with bots on our site...
Find users who have liked every single photo on the site*/
投资者想知道该平台是否挤满了虚假帐户您的任务：提供喜欢网站上每张照片的用户（机器人）的数据
SELECT users.id,username, COUNT(users.id) As total_likes_by_user
FROM users
JOIN likes ON users.id = likes.user_id
GROUP BY users.id
HAVING total_likes_by_user = (SELECT COUNT(*) FROM photos);

/*We also have a problem with celebrities
Find users who have never commented on a photo*/
从不评论的机器人的数据
SELECT username,comment_text
FROM users
LEFT JOIN comments ON users.id = comments.user_id
GROUP BY users.id
HAVING comment_text IS NULL;

SELECT COUNT(*) FROM
(SELECT username,comment_text
	FROM users
	LEFT JOIN comments ON users.id = comments.user_id
	GROUP BY users.id
	HAVING comment_text IS NULL) AS total_number_of_users_without_comments;

/*Mega Challenges
Are we overrun with bots and celebrity accounts?
Find the percentage of our users who have either never commented on a photo or have commented on every photo*/
从不评论的机器人或每一张都评论的机器人的占比
SELECT tableA.total_A AS 'Number Of Users who never commented',
		(tableA.total_A/(SELECT COUNT(*) FROM users))*100 AS '%',
		tableB.total_B AS 'Number of Users who likes every photos',
		(tableB.total_B/(SELECT COUNT(*) FROM users))*100 AS '%'
FROM
	(
		SELECT COUNT(*) AS total_A FROM
			(SELECT username,comment_text
				FROM users
				LEFT JOIN comments ON users.id = comments.user_id
				GROUP BY users.id
				HAVING comment_text IS NULL) AS total_number_of_users_without_comments
	) AS tableA
	JOIN
	(
		SELECT COUNT(*) AS total_B FROM
			(SELECT users.id,username, COUNT(users.id) As total_likes_by_user
				FROM users
				JOIN likes ON users.id = likes.user_id
				GROUP BY users.id
				HAVING total_likes_by_user = (SELECT COUNT(*) FROM photos)) AS total_number_users_likes_every_photos
	)AS tableB;

/*Find users who have ever commented on a photo*/
评论过照片的人的数据
SELECT username,comment_text
FROM users
LEFT JOIN comments ON users.id = comments.user_id
GROUP BY users.id
HAVING comment_text IS NOT NULL;

SELECT COUNT(*) FROM
(SELECT username,comment_text
	FROM users
	LEFT JOIN comments ON users.id = comments.user_id
	GROUP BY users.id
	HAVING comment_text IS NOT NULL) AS total_number_users_with_comments;

/*Are we overrun with bots and celebrity accounts?
Find the percentage of our users who have either never commented on a photo or have commented on photos before*/
从不评论的机器人和之前评论过人的占比
SELECT tableA.total_A AS 'Number Of Users who never commented',
		(tableA.total_A/(SELECT COUNT(*) FROM users))*100 AS '%',
		tableB.total_B AS 'Number of Users who commented on photos',
		(tableB.total_B/(SELECT COUNT(*) FROM users))*100 AS '%'
FROM
	(
		SELECT COUNT(*) AS total_A FROM
			(SELECT username,comment_text
				FROM users
				LEFT JOIN comments ON users.id = comments.user_id
				GROUP BY users.id
				HAVING comment_text IS NULL) AS total_number_of_users_without_comments
	) AS tableA
	JOIN
	(
		SELECT COUNT(*) AS total_B FROM
			(SELECT username,comment_text
				FROM users
				LEFT JOIN comments ON users.id = comments.user_id
				GROUP BY users.id
				HAVING comment_text IS NOT NULL) AS total_number_users_with_comments
	)AS tableB
```