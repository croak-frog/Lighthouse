# 第 5 章 · Git分支操作

> [!note] 🎯 **本章导读**：本章讲解分支的概念与好处，以及分支的创建、切换、合并、删除等操作和小练习。

系统上线了，但是产品经理又提了新的需求，评估一下工期要两个月，但是同时系统正在上线运行，时不时还要修改bug，如何管理几个版本？

![git-2fa3ffca0f8d.webp](../../attachments/cf20bcd6-412e-44b8-8305-edfdf9524d02/git-2fa3ffca0f8d.webp)

## 5.1 什么是分支

几乎所有的版本控制系统都以某种形式支持分支。 使用分支意味着你可以把你的工作从开发主线上分离开来，以免影响开发主线。

### 5.1.1 Git 的master分支的理解：

master分支并不是一个特殊分支，它跟其它分支没有区别。 之所以几乎每一个仓库都有 master 分支，是因为git init 命令默认创建它，并且大多数人都懒得去改动它，是默认分支。

![git-7041527cf9eb.webp](../../attachments/643fcb52-1d3f-45cb-8b54-ce023f094d61/git-7041527cf9eb.webp)

### 5.1.2 实际开发的场景：

在版本控制过程中，同时推进多个任务，为每个任务创建一个单独分支。每个程序员在自己的分支里写代码，开发完成后提交。小组长负责合并分支到主干master、测试、发布新版本。

![git-ff18fb9f7b19.webp](../../attachments/468585bd-35f5-4f5b-ac67-9f44d9b38666/git-ff18fb9f7b19.webp)

使用分支意味着程序员可以把自己的工作从开发主线上分离开来，开发自己分支的时候，不会影响主线分支的运行。

对于初学者而言，分支可以简单理解为副本，一个分支就是一个单独的副本。

## 5.2 分支的好处

- 同时并行推进多个功能开发，提高开发效率。
- 各个分支在开发过程中，如果某一个分支开发失败，不会对其他分支有任何影响。失败的分支删除重新开始即可。

## 5.3 分支的操作

| 命令名称 | 作用 |
| --- | --- |
| git branch -v | 查看分支 |
| git branch 分支名 | 创建分支 |
| git checkout 分支名 | 切换分支 |
| git merge 分支名 | 把指定的分支合并到当前分支上 |

### 5.3.1 查看分支

### 1）基本语法

```bash
git branch -v
```

### 2）使用举例

![git-49eb574296fb.png](../../attachments/2acc456c-2764-45c5-8bc9-f73c0db0946e/git-49eb574296fb.png)

此时只有一个分支。

### 5.3.2 创建分支

### 1）基本语法

```bash
git branch 分支名
```

### 2）使用举例

![git-c65105821c13.png](../../attachments/83fcbec9-000c-4500-97b0-dc8ac4783e94/git-c65105821c13.png)

说明：因为hot-fix分支是从master分支拷贝过来的，所有后面的id是相同的。

### 5.3.3 修改master分支

### 1）在master分支上做修改

![git-eda80344493d.png](../../attachments/62bb48a0-56b9-4861-ac06-7934948499f9/git-eda80344493d.png)

### 2）添加暂存区

![git-2db3e27f5357.png](../../attachments/c3cc94f2-5b5b-472a-8837-24fd281d95a2/git-2db3e27f5357.png)

### 3）提交本地库

![git-a0fd8185ec0b.png](../../attachments/2881c2ee-b519-4078-a0e2-9592023f541c/git-a0fd8185ec0b.png)

### 4）查看分支

![git-b623e897929f.png](../../attachments/a688b9e9-1733-4f06-b20d-5d8b9bceded9/git-b623e897929f.png)

说明：此时两个分支的id版本不同了。

### 5）查看master分支上的文件内容

![git-a296f31588a0.png](../../attachments/74ecc87f-7bb8-485d-92b5-1192f1c6e8bb/git-a296f31588a0.png)

### 5.3.4 切换分支

### 1）基本语法

```bash
git checkout 分支名
```

### 2）使用举例

- 分支由master改为hot-fix

![git-7b5fd309a60f.png](../../attachments/20f0b7cc-3ed5-40dd-b18a-4794cc7c2ddf/git-7b5fd309a60f.png)

- 查看hot-fix分支上的文件内容发现与master分支上的内容不同

![git-ed90937b4e33.png](../../attachments/cecf9cfd-1da0-4d5f-af51-bf1835325871/git-ed90937b4e33.png)

- 创建分支和切换分支图解：

![git-a3afdbf7fd31.webp](../../attachments/ed4a22eb-3b95-4fbe-a720-6a0831321e1c/git-a3afdbf7fd31.webp)

Master、Hot-fix其实都是指向具体版本记录的指针。当前所在的分支，其实是由Head 决定的。

Head 如果指向master，那么我们现在就在Master分支上，Head 如果执行Hot-fix，那么我们现在就在Hot-fix分支上。

所以切换分支的本质就是移动Head指针。

### 5.3.5 修改子分支

### 1）在hot-fix分支上做修改

![git-4c4eeb3f900d.png](../../attachments/581bd1d9-7028-46e5-9891-e80360dd6b4b/git-4c4eeb3f900d.png)

### 2）添加暂存区

![git-edd5cb52336c.png](../../attachments/75a4af52-2069-42d5-9221-e7f437d51a27/git-edd5cb52336c.png)

### 3）提交本地库

![git-d3e7a1e79e72.png](../../attachments/1af0c06e-d263-48ac-bb7a-c40e98eddfbf/git-d3e7a1e79e72.png)

注意：此时master分支和hot-fix分支是独立的两套代码。

### 5.3.6 合并分支

### 1）基本语法

```bash
git merge 分支名
```

说明：在当前分支下，将其它分支的代码合并过来。

### 2）使用举例

- 切换回到master分支

![git-a4194e015da8.png](../../attachments/77efbc18-3100-4a99-b95b-0719e4cb9503/git-a4194e015da8.png)

- 在master分支上合并hot-fix分支

![git-79cf3009d0a5.png](../../attachments/7a996f98-d1e2-4573-a9d2-469bb68d600d/git-79cf3009d0a5.png)

如果master或hot-fix分支只有一个分支修改过，则合并不会出现冲突；如果两个分支都各自修改过同一份文件，则合并会出现冲突。

### 5.3.7 产生冲突

### 1）冲突产生的表现：后面状态为MERGING

![git-6c2f1b9821f6.png](../../attachments/ea8fe979-f3a0-49d7-9859-16691b197500/git-6c2f1b9821f6.png)

### 2）冲突产生的原因：

合并分支时，两个分支在同一个文件的同一个位置有两套完全不同的修改。Git无法替我们决定使用哪一个。必须手工解决新代码内容。

### 3）查看状态（检测到有文件有两处修改）

![git-d5d9c2d07e49.png](../../attachments/ad28a3d9-197d-495b-b751-fd742bf81f21/git-d5d9c2d07e49.png)

### 5.3.8 解决冲突(三步骤)

### 1）步骤1：编辑有冲突的文件

这里手动编辑并处理有冲突的文件。

具体操作：删除特殊符号，决定要使用的内容

特殊符号：<<<<<<< HEAD 当前分支的代码 ======= 合并过来的代码 >>>>>>> hot-fix

![git-a5dc318a1049.png](../../attachments/5e903129-9c24-44aa-9d23-3d04bc027e21/git-a5dc318a1049.png)

编辑冲突的文件，把“>>>>>>>>>”、“<<<<<<”和“========”等这样的行删除，编辑至满意的状态，提交。

### 2）步骤2：添加到暂存区

![git-0f18e11a0c8b.png](../../attachments/a8ba9f4b-1c08-4b5e-bbab-216e610e80e8/git-0f18e11a0c8b.png)

### 3）步骤3：执行提交

![git-bde184c1da62.png](../../attachments/e8773285-78bf-4d4c-8207-d2720022db74/git-bde184c1da62.png)

提交后，发现后面MERGING消失，变为正常。

注意：此时使用git commit命令时不能带文件名。因为我们解决冲突，可能存在于多个文件中，这里就不能也不需要指定具体的文件名了。

### 5.3.9 如何避免冲突

- 各人维护各人的代码分支，要避免多个人在各自分支上修改同一个文件。
- 避免在master分支上写代码。

在一个项目中，配置类和工具类是可能被多人多个子模块共享的，都修改的话，怎么避免冲突？回答：尽量由一个人进行统一的维护。修改好后，其他人来更新即可。

## 5.4 小练习

程序员猴子的Git使用经历：

![git-e9ec477e464f.webp](../../attachments/7001ec85-ce4d-4ad8-81a9-011820621c91/git-e9ec477e464f.webp)

拓展功能：git stash (不常用)

![git-3ef69f2dc4f9.webp](../../attachments/158426f7-3f7d-4ddf-97af-9fe1968a64d9/git-3ef69f2dc4f9.webp)