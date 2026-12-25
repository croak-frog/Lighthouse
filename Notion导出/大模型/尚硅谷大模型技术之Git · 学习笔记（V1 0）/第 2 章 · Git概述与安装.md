# 第 2 章 · Git概述与安装

> [!note] 🎯 **本章导读**：本章介绍 Git 的定位与简史，并讲解 Git 的安装、配置和测试过程。

## 2.1 Git介绍

Git是一个免费的、开源的分布式版本控制系统，可以快速高效地处理从小型到大型的各种项目。

Git易于学习，占地面积小，性能极快。 它具有廉价的本地库，方便的暂存区域和多个工作流分支等特性。其性能优于CVS、Subversion(svn)、Perforce和ClearCase等版本控制工具。

官网地址： [https://git-scm.com/](https://git-scm.com/)

使用文档地址：https://git-scm.com/docs

## 2.2 Git简史

![git-bb542c926614.webp](../../attachments/581ba334-3562-4959-b4b9-b6e0b7ad0942/git-bb542c926614.webp)

![git-835a9477eec3.webp](../../attachments/c260b9d4-c6e7-4b9c-b6c0-976d31e79c3d/git-835a9477eec3.webp)

2018年10月，微软以75亿美元收购GitHub交易已完成。（对比：2009年，Oracle收购 SUN花了74亿）

## 2.3 安装过程

Git下载地址：https://git-scm.com/downloads

这里我们安装 git 2.40.0 版本

具体步骤：

### 1）查看GNU协议，可以直接点击下一步。

![git-7fb01011dadd.webp](../../attachments/e56a1905-167c-4078-bdbd-b01b043ed020/git-7fb01011dadd.webp)

### 2）选择Git安装位置，要求是非中文并且没有空格的目录，然后下一步。

![git-0ce175c6d350.webp](../../attachments/6d6840ed-68c4-49b1-b363-0e47accb4f9c/git-0ce175c6d350.webp)

### 3）Git选项配置，推荐默认设置，然后下一步。

![git-a7a509763d3a.webp](../../attachments/252045e2-56fc-4591-b430-fe89b6ab32f8/git-a7a509763d3a.webp)

### 4）Git安装目录名，不用修改，直接点击下一步。

![git-24a1bdbb5fe9.webp](../../attachments/a25073b7-ce7c-41a6-bb17-8e3976cc5d37/git-24a1bdbb5fe9.webp)

### 5）Git的默认编辑器，建议使用默认的Vim编辑器，然后点击下一步。

![git-2a5e2c437d6c.webp](../../attachments/65efd0eb-75b5-4970-b0c0-177641a7c511/git-2a5e2c437d6c.webp)

### 6）默认分支名设置，选择让Git决定，分支名默认为master，下一步。

![git-49528bd032f8.webp](../../attachments/e32b1032-ecb6-4936-b6ff-e6c7956420ea/git-49528bd032f8.webp)

### 7）修改Git的环境变量，选第一个，不修改环境变量，只在Git Bash里使用Git。

![git-69cbc9289881.webp](../../attachments/6a007bea-54b6-4ded-8386-e44081378c57/git-69cbc9289881.webp)

### 8）选择使用Git自带的SSH客户端（bundled OpenSSH），最简单的选择，因为它保证了 SSH客户端与Git版本的兼容性。

![git-216073980923.webp](../../attachments/1f6189c2-b9d7-4d48-ae23-bd663e47fa3f/git-216073980923.webp)

### 9）选择后台客户端连接协议，选默认值OpenSSL，然后下一步。

![git-adff8627bdd4.webp](../../attachments/5277d7bd-2d22-4fc6-9559-e9a3d2f84092/git-adff8627bdd4.webp)

### 10）配置Git文件的行末换行符，选择第一个自动转换，然后继续下一步。

![git-9836834b4228.webp](../../attachments/ed7de1ff-f095-4a79-af0e-f4d5278ba57f/git-9836834b4228.webp)

### 11）选择Git终端类型，选择默认的Git Bash终端，因为支持Linux命令。而Windows cmd不支持Linux命令。然后继续下一步。

![git-2b1e88d2785d.webp](../../attachments/67b84f69-5cca-49d5-b211-0d6a8a565a32/git-2b1e88d2785d.webp)

### 12）选择Git pull合并的模式，选择默认，然后下一步。

![git-451fd26985c0.webp](../../attachments/be2e471c-85b1-4b74-9ce6-396dd3d560ac/git-451fd26985c0.webp)

### 13）选择Git的凭据管理器，选择默认的跨平台的凭据管理器，然后下一步。

![git-44c5883b21b4.webp](../../attachments/d5888a9b-f433-4679-ad2b-47c6da592719/git-44c5883b21b4.webp)

### 14）其他配置，选择默认设置，然后下一步。

![git-5ba82b5a4c62.webp](../../attachments/a6788226-746b-47da-ae11-eb434595bb35/git-5ba82b5a4c62.webp)

### 15）实验室功能，技术还不成熟，有已知的bug，不要勾选，然后点击右下角的Install按钮，开始安装Git。

![git-729dfd85306a.webp](../../attachments/a95cea97-30b7-4c14-b5b3-327ad27e59e2/git-729dfd85306a.webp)

### 16）点击Finsh按钮，Git安装成功！

![git-f4e686a7b541.webp](../../attachments/a8b37740-fbe3-4759-9789-05fb8259708e/git-f4e686a7b541.webp)

## 2.4 测试

右键任意位置，在右键菜单里选择Git Bash Here即可打开Git Bash命令行终端。

![git-edcb966cd529.webp](../../attachments/46d175b1-4607-4398-9555-6ad8ccdd7822/git-edcb966cd529.webp)

在Git Bash终端里输入git --version查看git版本，如图所示，说明Git安装成功。

![git-968208fce487.webp](../../attachments/74c01db2-699d-4cd7-9215-7f0199ae5288/git-968208fce487.webp)