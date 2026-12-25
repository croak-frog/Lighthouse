# 第 7 章 · PyCharm集成Git（本地库）

> [!note] 🎯 **本章导读**：本章讲解 PyCharm 集成 Git（本地库）：定位 Git、初始化、忽略文件、暂存/提交、版本穿梭、分支操作与冲突解决。

说明：前面命令行的方式，需要了解。真正开发的时候，都是在IDE中操作。

前提：创建PyCharm中的一个Python Project：

![git-8ff7c3f0fdc4.webp](../../attachments/153a15e9-080e-4b58-8de0-877ffbc9e44f/git-8ff7c3f0fdc4.webp)

## 7.1 定位Git程序

![git-061bd5c02b33.webp](../../attachments/d36933a6-8e79-49de-9d20-187a82674650/git-061bd5c02b33.webp)

## 7.2 初始化本地库

![git-080338e25a5b.webp](../../attachments/00a9ee6f-d0d6-497e-b115-353f4939007d/git-080338e25a5b.webp)

选择要创建Git本地仓库的工程（选中项目的根目录）

![git-e43d7b2d26f2.webp](../../attachments/cbe881de-40c4-40a2-a538-5fc6b31b821f/git-e43d7b2d26f2.webp)

此时的项目就被初始化了。在物理磁盘当前项目的目录下，会生成.git的文件目录。

## 7.3 配置Git忽略文件

什么是忽略文件？与项目的实际功能无关，不参与服务器上部署运行。把它们忽略掉能够屏蔽IDE工具之间的差异。

Git忽略文件声明在.gitignore文件中（在本地磁盘中查看./.idea/.gitignore），默认右侧的文件都是忽略的。

这个文件的存放位置原则上在哪里都可以，为了便于让~/.gitconfig文件引用，建议放在用户家目录下。

![git-86d79749fafe.webp](../../attachments/cb1f6f3e-f328-4d05-a77b-ca27bc4b622e/git-86d79749fafe.webp)

比如：.idea文件目录、.iml文件等。

![git-b5d0a52a3560.webp](../../attachments/ebebc529-da72-4183-9fee-7e3977a4e1cf/git-b5d0a52a3560.webp)

## 7.4 添加到暂存区

右键点击项目选择Git -> Add将项目添加到暂存区。

![git-a1276b1f96e0.webp](../../attachments/2e72c0e1-039e-48de-bc6a-43fa36d91bd5/git-a1276b1f96e0.webp)

此前红色的代码，此时就变成了绿色。

## 7.5 提交到本地库

![git-61a4f447d34b.webp](../../attachments/0cd0efeb-3e0f-4750-a492-3d8bdbd30bba/git-61a4f447d34b.webp)

此时，勾选的即为要提交的代码。

我们可以选择commit的粒度，可以是整个项目、一个module或者一个文件，都可以。

此外，在PyCharm中不需要每次commit之前进行add操作，因为PyCharm会在commit之前自动给我们add。

## 7.6 切换版本（版本穿梭）

### 1）查看历史版本

![git-a13ce191871b.webp](../../attachments/fe094e72-06cc-4391-a791-c0f285015cae/git-a13ce191871b.webp)

![git-33901da2911d.webp](../../attachments/66b7edfe-3e2d-4594-af2e-d9a598607e0f/git-33901da2911d.webp)

### 2）右键选择要切换的版本，然后在菜单里点击Checkout Revision。

![git-139e36a3931f.webp](../../attachments/c851e66b-2064-4877-8be0-bd38a911791c/git-139e36a3931f.webp)

## 7.7 创建分支

### 1）选择Git，在Repository里面，点击Branches按钮。

![git-b7ecfe909b9a.webp](../../attachments/66b4e482-25e9-46c3-972e-27c7488fe441/git-b7ecfe909b9a.webp)

### 2）在弹出的Git Branches框里，点击New Branch按钮。

![git-ff14b0dde3c7.webp](../../attachments/f17dda99-9963-45cd-951e-f0f8a8cd6ef0/git-ff14b0dde3c7.webp)

### 3）填写分支名称，创建dev01分支。

![git-70201e298836.webp](../../attachments/1f672071-6899-495d-9b76-2ecf30b9b592/git-70201e298836.webp)

说明：如果创建完，就立即切换到分支上去，那就勾选。

### 4）然后看到dev01，说明分支创建成功，并且当前已经切换成dev01分支

![git-fa461c92fd46.webp](../../attachments/d528147e-7a47-4602-be09-c29dd2f939eb/git-fa461c92fd46.webp)

此时dev01分支和master分支上的代码都是相同的。

## 7.8 切换分支

### 1）切换到master分支

![git-164aa229b231.webp](../../attachments/1e35a1fb-0b15-40ae-a0df-a1d99c12c143/git-164aa229b231.webp)

## 7.9 合并分支

### 1）使用dev01分支，修改或添加文件，然后commit。（操作略）

### 2）接着切换到master分支，将dev01分支合并到当前master分支。

![git-fe4c709dd310.webp](../../attachments/fe1645a5-fa79-435f-a66e-f9cdf0a50269/git-fe4c709dd310.webp)

如果代码没有冲突，分支直接合并成功，分支合并成功以后，代码自动提交，无需手动提交本地库。

## 7.10 解决冲突

如果master分支和dev01分支都修改了同一块代码，在合并分支的时候就会发生冲突。如图所示

### 1）master分支：

![git-0ccf3a8ad9be.webp](../../attachments/68961976-69a8-4781-8097-8f02c360a1a3/git-0ccf3a8ad9be.webp)

### 2）dev01分支：

![git-7d79f60691e7.webp](../../attachments/9365946d-a667-43f8-9020-82dd4a343844/git-7d79f60691e7.webp)

### 3）我们现在站在master分支上合并dev01分支，就会发生代码冲突。解决方案：

- 方案1：Accept Yours
- 方案2：Accept Theirs
- 方案3：Merge （下图的选择）

![git-47b2d2182a20.webp](../../attachments/ab42a659-5bf6-436a-bfd0-ee7813072785/git-47b2d2182a20.webp)

### 4）点击Conflicts框里的Merge按钮，进行手动合并代码。

![git-0a3d7a8c8a8d.webp](../../attachments/00a88502-3faf-482e-89bf-4195551fa298/git-0a3d7a8c8a8d.webp)

### 5）手动合并完代码以后，点击右下角的Apply按钮。

![git-f43fbd60f665.webp](../../attachments/6d60104d-7e18-4c8a-beb0-81dca6f6eef4/git-f43fbd60f665.webp)

### 6）代码冲突解决，自动提交本地库，无须再次提交。

![git-f863004e86b8.webp](../../attachments/7d82d771-d5da-406d-9a40-089b914e3cd8/git-f863004e86b8.webp)