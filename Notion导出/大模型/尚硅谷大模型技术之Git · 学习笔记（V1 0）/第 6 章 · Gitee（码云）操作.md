# 第 6 章 · Gitee（码云）操作

> [!note] 🎯 **本章导读**：本章介绍 Gitee 代码托管服务，讲解账号注册、本地项目初始化、远程仓库创建以及 push/pull/clone 等远程操作。

Git中存在两种类型的仓库，即本地仓库和远程仓库。前面执行的命令操作都是针对的本地仓库，本章节我们会学习远程仓库的一些操作，具体包括：

- 查看远程仓库
- 添加远程仓库
- 从远程仓库克隆
- 从远程仓库中抓取(fetch)与拉取(pull)
- 推送到远程仓库

## 6.1 Git 代码托管服务

那么我们如何搭建Git远程仓库呢？我们可以借助互联网上提供的一些代码托管服务来实现，其中比较常用的有GitHub、码云、GitLab等。

- gitHub（ 地址：https://github.com/ ）

是一个面向开源及私有软件项目的托管平台，因为只支持Git 作为唯一的版本库格式进行托管，故名gitHub

- 码云（地址： https://gitee.com/ ）

是国内的一个代码托管平台，由于服务器在国内，所以相比于GitHub，码云速度会更快

- GitLab （地址： https://about.gitlab.com/ ）

是一个用于仓库管理系统的开源项目，使用Git作为代码管理工具，并在此基础上搭建起来的web服务

## 6.2 Gitee简介

### 1）Gitee是什么？

gitee是一个git项目托管网站，主要提供基于git的版本托管服务

### 2）Gitee能干嘛？

目前我们使用到的 Git 命令都是在本地执行，如果你想通过 Git 分享你的代码或者与其他开发人员合作，你就需要将数据放到一台其他开发人员能够连接的服务器上。

### 3）去哪登录？

[https://gitee.com/](https://gitee.com/)

## 6.3 Gitee帐号注册和登录

### 1）进入码云官网地址：https://gitee.com/，点击注册Gitee

![git-37191ced5bb5.webp](../../attachments/f6fd27bd-916b-4fc8-8d23-af41b26fc0e6/git-37191ced5bb5.webp)

### 2）输入个人信息，进行注册即可。

![git-91e7be4d7dc0.webp](../../attachments/ef86ff72-d911-4d37-b94b-76d4831bffae/git-91e7be4d7dc0.webp)

### 3）帐号注册成功以后，会提示绑定邮箱，绑定成功以后，就可以通过邮箱进行登录了。

![git-daea95057773.webp](../../attachments/31c33050-944c-4a9a-a33e-cd8c233c156e/git-daea95057773.webp)

### 4）直接登录：

![git-fac66a9d2e8e.webp](../../attachments/c8577110-a117-48a7-9874-c2bd29c0a351/git-fac66a9d2e8e.webp)

注意：在这里可以绑定邮箱，记得要公开我的邮箱地址，后续在IDE中通过邮箱登录。

### 5）登录以后，就可以看到码云官网首页了。

![git-456f8c29ec83.webp](../../attachments/0af79250-302e-497f-81de-6afbb862cb5f/git-456f8c29ec83.webp)

## 6.4 本地项目创建并初始化

6.4 - 6.6小节的整体流程：

![git-afd546f46ca0.webp](../../attachments/b257b781-2685-4b68-b1d2-8e8da77b42cd/git-afd546f46ca0.webp)

接下来的几步操作在前面的3.2 - 3.6 小节已经操作过。这里省略详细步骤，只列出核心步骤如下：

### 1）创建项目

```yaml
E:\250716_大模型\07_尚硅谷大模型技术之Git\3.代码\project-2
```

### 2）初始化本地库

```bash
#在项目当前目录下，执行命令
git init
生成.git文件夹，它就是本地库。注意，隐含文件夹。
```

### 3）设置项目账号

```bash
全局账号：~/.gitconfig
局部账号：.git/config
git config user.name "xxxxx"
git config user.email "xxxxxx@163.com"
```

说明：全局和局部同时存在，局部生效。没有配置局部，全局生效。简言之，局部优先。

### 4）编辑并提交数据

```bash
使用 vim xxx.txt编辑文本数据
使用 git add xxx.txt，将文件添加至暂存区
使用 git commit -m “xxxx” 将文件提交到本地库
```

具体细节参考3.4 - 3.6小节

## 6.5 创建远程仓库

### 1）登录gitee

![git-4d0bdbaa7ef6.webp](../../attachments/4f063333-243d-4e90-b3fb-0e27f6153d06/git-4d0bdbaa7ef6.webp)

### 2）新建仓库

![git-2feaa287eb81.webp](../../attachments/75a54f02-0bee-4f68-956f-2762f62c8f73/git-2feaa287eb81.webp)

### 3）指定开源

![git-d5377fd001e8.webp](../../attachments/1d920b21-cb46-4cff-916e-db6e6417dd91/git-d5377fd001e8.webp)

### 4）复制仓库地址

![git-6448d46e3394.webp](../../attachments/c0575f07-263e-4aee-9cf1-86bdd7114dfc/git-6448d46e3394.webp)

## 6.6 远程仓库操作

| 命令名称 | 作用 |
| --- | --- |
| git remote -v | 查看当前所有远程地址别名 |
| git remote add 别名 远程地址 | 起别名 |
| git push 别名 分支(本地分支名) | 推送本地分支上的内容到远程仓库 |
| git clone 远程地址 | 将远程仓库的内容克隆到本地 |
| git pull 远程库地址别名 远程分支名 | 将远程仓库对于分支最新内容拉下来后与当前本地分支直接合并 |

### 6.6.1 创建远程仓库别名

### 1）基本语法

```bash
# 查看当前所有远程地址别名
git remote -v
# 添加一个远程仓库的别名
git remote add 别名 远程地址
说明：一般别名使用origin 或 ori 等。使用git remote add 别名 远程地址之后，本地仓库就和远程仓库建立了关联关系。
```

### 2）使用举例

![git-2146fedbfbc1.png](../../attachments/48d3e32c-cf6e-45c6-84b1-0f14ce2ed9a9/git-2146fedbfbc1.png)

这个地址在创建完远程仓库后生成的链接，如图所示红框中：

![git-1d44330ee1e7.webp](../../attachments/c61f6d4c-a6ce-4873-8e49-fb738cad4bad/git-1d44330ee1e7.webp)

### 6.6.2 推送本地分支到远程仓库

### 1）基本语法

```bash
git push 别名 分支
```

### 2）使用举例

![git-8034469f6c09.png](../../attachments/0c7fb297-c683-4fd3-a415-46cefbb82d4f/git-8034469f6c09.png)

注意：第一次需要输入码云的用户名和密码。如果三次输入错误，账号有可能会被锁定。此时发现已将我们master分支上的内容推送到Gitee创建的远程仓库。

![git-e12913ded700.webp](../../attachments/2da4f19e-83f5-4a8c-a8c4-d4a9e72a7bbd/git-e12913ded700.webp)

### 6.6.3 克隆远程仓库到本地

前提：这里新注册一个gitee的账号，在全站搜索前面一个账户的项目，并进行clone。

![git-26c7e721bf95.webp](../../attachments/a7aec3bd-1408-4733-b07f-ad36e601d4d6/git-26c7e721bf95.webp)

![git-527d3b267a08.webp](../../attachments/5f536b35-bac7-43f8-9135-91f774733992/git-527d3b267a08.webp)

接着在本地新建一个目录，使用Git Bash工具编辑指令，接收clone下来的项目。

### 1）基本语法

```bash
git clone 远程地址 项目名
说明：如果项目名省略，则默认使用远程地址中的项目名
```

### 2）使用举例

- 创建新文件夹，执行

![git-c84344e38548.png](../../attachments/7f370aac-ccb0-467a-b0eb-e4f7481ff7fa/git-c84344e38548.png)

- 这个地址为远程仓库地址，克隆结果：初始化本地仓库

![git-38171cabbe4a.webp](../../attachments/5fc3a118-9248-49cd-94bd-722ee91043e5/git-38171cabbe4a.webp)

- 使用cd git-demo1指令，进入git-demo1目录，此时才进入了master分支，可以进一步执行git相关指令。

![git-94e1d794f29f.png](../../attachments/a09d84bf-a2b8-4fe1-8a77-2b2cae6c4bf1/git-94e1d794f29f.png)

可以进一步看看.git下的config文件包含的内容。

### 6.6.4 本地设置用户签名-修改代码-提交

### 1）正常没有这步，但是考虑到学习的小伙伴，基本都是在自己电脑上演示，所以导致不同的两个用户的“windows凭据”是相同的，会看不到后续的效果。所以在操作6.6.4 2）之前，新增操作：

![git-54d81365336e.webp](../../attachments/6ded5bfc-6285-46f8-8bd5-9b0d64476e0b/git-54d81365336e.webp)

![git-508c92cad619.webp](../../attachments/51425a65-fda4-412b-ac0c-fa06d2c51342/git-508c92cad619.webp)

![git-5919595661eb.webp](../../attachments/9f94104b-9c02-4f18-bf42-7e83b7a89b1f/git-5919595661eb.webp)

### 2）设置用户签名

签名的作用是区分不同操作者身份。用户的签名信息在每一个版本的提交信息中能够看到，以此确认本次提交是谁做的。

![git-ac86ba9b3b19.webp](../../attachments/62e2322f-cd6b-43cc-91f5-64d5b5ae9b76/git-ac86ba9b3b19.webp)

相关信息会更新到本地的.git。

注意：这里设置用户签名和将来登录GitHub（或其他代码托管中心）的账号没有任何关系。

### 3）编辑文件

![git-6fab24e200c0.webp](../../attachments/fde8b5bf-b159-4c38-a6bc-793519036c95/git-6fab24e200c0.webp)

### 4）添加到暂存区，以及提交

![git-ca7b573e90bf.webp](../../attachments/7cb08bf2-b531-44a1-9eb1-2d34df86fd5f/git-ca7b573e90bf.webp)

### 5）推送代码到远程

![git-e7727853ef43.webp](../../attachments/b9909ebf-6cc4-4b7a-a26e-21ad23af7c18/git-e7727853ef43.webp)

推送的过程中，需要输入当前用户的账号和密码。上图我们看到提交失败了。因为当前用户没有权限。

![git-50b4aef92c32.webp](../../attachments/3a19f058-a8ed-4052-9adf-e24f95c4f695/git-50b4aef92c32.webp)

怎么办呢？看下述操作

### 6.6.5 邀请加入团队

### 1）点击管理

针对某个具体的项目，选择管理

![git-e6b14b7c5ee2.webp](../../attachments/6b5c9f32-cc1f-42f3-b25f-2ca7a916d26c/git-e6b14b7c5ee2.webp)

### 2）选择仓库成员管理

![git-2853b7d80f55.webp](../../attachments/78a50f81-d3ea-4276-9aeb-cfb8f7123914/git-2853b7d80f55.webp)

这里选择开发者。

### 3）选择邀请用户

![git-368d3d8043f7.webp](../../attachments/6cd62507-7c86-4476-b312-57e1488cb2b4/git-368d3d8043f7.webp)

### 4）有多种方式可以添加

下面演示直接添加

![git-3ed22ad9a99b.webp](../../attachments/b57cd5f5-f793-40d1-801e-9032f8d38263/git-3ed22ad9a99b.webp)

直接输入用户名称添加

![git-902cce4bc842.webp](../../attachments/d13973aa-5181-408d-84b8-c02fa27003a6/git-902cce4bc842.webp)

指定权限，提交

![git-0e0341be80a0.webp](../../attachments/5ba033ec-a715-4b95-bdc0-15fb4ce3e2dd/git-0e0341be80a0.webp)

被邀请的用户在Gitee账户的私信确认以后，就可以了。

![git-346467d9afa8.webp](../../attachments/43136a30-39cd-4d1e-9cf8-c63f715a5f93/git-346467d9afa8.webp)

此时，在管理员账户列表，就可以看到新添加的成员了。

![git-ecc66216438c.webp](../../attachments/8455cbf6-3d0b-411c-a176-3590b5ddebf0/git-ecc66216438c.webp)

### 5）测试功能

方式1：使用Git Bash进行pull操作

```bash
git push origin master
```

方式2：使用atguiguwz登录码云，修改文件

- 第1步：修改

![git-5c40afcd731d.webp](../../attachments/f9a2e145-bdd9-4d5c-b33b-4752b1569d72/git-5c40afcd731d.webp)

- 第2步：atguiguwz提交文件
- 第3步：使用另外用户登录，发现文件已经更新

![git-18f57e5a2a15.webp](../../attachments/97b53141-8441-4ee5-9371-8b0e4d2665fa/git-18f57e5a2a15.webp)

### 6.6.6 拉取远程库内容

### 1）基本语法

```bash
git pull 远程库地址别名 远程分支名
```

### 2）使用举例

![git-4399f36053ed.webp](../../attachments/e431d693-be28-4f52-8834-c650ca029dc5/git-4399f36053ed.webp)

注意：拉取之前，记得类似6.6.4 1步骤一样，清除下本地的“windows凭据”。