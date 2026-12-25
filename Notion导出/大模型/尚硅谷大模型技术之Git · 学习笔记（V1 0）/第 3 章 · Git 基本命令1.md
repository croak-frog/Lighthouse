# 第 3 章 · Git 基本命令1

> [!note] 🎯 **本章导读**：本章讲解 Git 基本命令：命令总览、全局用户签名、初始化本地仓库、查看状态、添加暂存区和提交本地仓库。

```bash
1、Git的使用（使用客户端演示）
1.1 Git的基本命令 (使用的是master分支)
1.2 Git中如何创建分支(branch)
1.3 Gitee如何与本地的Git进行交互

2、开发工具中使用Git (PyCharm、VSCode、IDEA...)
2.1 在开发工具中如何本地使用git(基本指令、创建分支)
2.2 使用开发工具如何与Gitee进行交互
```

## 3.1 命令总览

| 命令名称 | 作用 |
| --- | --- |
| git config --global user.name 用户名 | 设置用户签名 |
| git config --global user.email 邮箱 | 设置用户邮箱 |
| git init | 初始化本地库 |
| git status | 查看本地库状态 |
| git add 文件名 | 添加到暂存区 |
| git commit -m “提交日志说明” 文件名 | 提交到本地库 |
| git reflog | 查看历史记录 |
| git reset –hard 版本号 | 版本穿梭 |

## 3.2 设置全局用户签名

签名的作用是区分不同操作者身份。

### 3.2.1 基本语法

```bash
git config --global user.name 用户名
git config --global user.email 邮箱
```

### 3.2.2 使用举例  全局范围的签名设置：

```bash
git config --global user.name shkstart
git config --global user.email shkstart@126.com

cat ~/.gitconfig
# cat linux中查看文本的命令  ~ 家 [你当前用户的家]/ .gitconfig
```

### 3.2.3 说明

- Git首次安装必须设置一下用户签名，否则无法提交代码。
- 签名的作用是区分不同操作者身份。
- 用户的签名信息在每一个版本的提交信息中能够看到，以此确认本次提交是谁做的。
- 设置完以后，会在C:\Users\当前用户目录下生成.gitconfig，内部包含name和email信息。
- 如果命令中没有添加global，则是设置局部签名，会在本地.git目录下保存

注意：这里设置的用户签名和将来登录GitHub（或其他代码托管中心）的账号没有任何关系。

## 3.3 初始化本地仓库

### 3.3.1 基本语法

```bash
git init
```

### 3.3.2 使用举例

![git-5b5ac1d6081f.png](../../attachments/508c88c5-a81e-4bc2-a458-0d7831aa00bf/git-5b5ac1d6081f.png)

### 1）结果查看

![git-ba39d4e82d34.webp](../../attachments/19dce026-35d2-43f6-ab1c-3d5c2dbf74cb/git-ba39d4e82d34.webp)

提示：只有在有.git目录的工作空间中，才可以执行git命令！

## 3.4 查看本地仓库状态

### 3.4.1 基本语法

```bash
git status
```

### 3.4.2 使用举例

### 1）首次查看（工作区没有文件）

![git-61b642a03802.png](../../attachments/84d2b5d8-e95b-4fec-8602-0527594a92b7/git-61b642a03802.png)

On branch master：在master默认主干分支

No commits yet：还没有任何本地提交

### 2）新增文件

![git-38b21f0712aa.png](../../attachments/4aa53370-9ad0-4f50-83e3-0de71963c92f/git-38b21f0712aa.png)

![git-505dd9a7430b.webp](../../attachments/b347d613-88d1-4bed-b1df-3707afcda351/git-505dd9a7430b.webp)

### 3）再次查看

此时，检测到未追踪文件。此文件还没有纳入本地库，无法被git管理。

![git-e2b7bdc91658.png](../../attachments/2c40b142-cc3d-4189-9c96-7ab1d7e33102/git-e2b7bdc91658.png)

## 3.5 添加至暂存区

### 3.5.1 基本语法

```bash
# 添加项目中所有文件
git add .

# 添加指定文件
git add 文件名

这样就能将工作区的文件添加到暂存区
```

### 3.5.2 使用举例

![git-c5838ff276f0.png](../../attachments/fa108689-c9bc-4661-8222-8b3faca9ce63/git-c5838ff276f0.png)

查看状态：检测到暂存区有新文件（绿色）

![git-1dd239866df3.png](../../attachments/44a76d68-11ef-4e96-bc23-ac653b72791f/git-1dd239866df3.png)

补充：在执行完add操作后，如果想撤回，可以使用git reset 文件名的方式。

## 3.6 提交本地仓库

### 3.6.1 基本语法

```bash
# -m：是message的意思，后面跟的是版本描述信息
git commit -m "日志信息" 文件名
此指令将暂存区指定名称的文件提交到本地库
```

### 3.6.2 使用举例

![git-7f46e5f31de3.png](../../attachments/ad099734-00b1-4c53-ae4f-f1de637d7fcc/git-7f46e5f31de3.png)

### 3.6.3 说明

- -m 后的字符串表示提交代码的相关说明。
- 如果指令后提供了文件名，则仅会将指定的文件提交。如果不提供文件名，则会提交所有的文件提交。
- 提交完以后最后会看到一个提交的版本。比如100644。
- 继续查看状态，发现此时没有文件需要提交，暂存区为空

![git-6d8d9cb2ac3b.png](../../attachments/432418fd-2db1-4f04-b618-fdc654d98fa6/git-6d8d9cb2ac3b.png)

## 3.7 小结

### 3.7.1 Git目录

目录中存储了很多配置信息、日志信息和文件版本信息等

![git-b1d4fbf58236.webp](../../attachments/9f6868d3-217e-4178-a95e-eb0dd59c1d6b/git-b1d4fbf58236.webp)

### 3.7.2 概念：工作区-暂存区-本地库

- .git隐藏文件夹，我们就称为本地版本库，简称本地库(Repository)
- .git文件夹下有个index文件，我们就称为暂存区(Stage)，一个临时保存修改文件的地方
- .git文件夹所在的demo1目录，称为工作区，主要用于存放开发的代码

### 3.7.3 三种状态：

- 红色：代表在工作区，尚未添加到暂存区！
- 绿色：代表当前文件已经添加到了暂存区，但是尚未添加到本地库！
- 暂存区空了，代表在所有文件已经添加到本地库。