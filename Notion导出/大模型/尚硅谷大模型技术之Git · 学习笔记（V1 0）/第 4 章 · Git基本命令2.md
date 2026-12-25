# 第 4 章 · Git基本命令2

> [!note] 🎯 **本章导读**：本章讲解 Git 基本命令：修改和比较文件、查看历史版本、版本穿梭（回退）和删除文件。

## 4.1 修改文件

这里修改前面创建的hello.txt文件。

### 4.1.1 使用举例

### 1）查看状态：检测到工作区有文件被修改

![git-68de4d906d0a.png](../../attachments/7629ae57-ea5c-46ad-a2a4-c21cd950413b/git-68de4d906d0a.png)

### 2）将修改的文件再次添加暂存区

![git-fc8c850a7860.png](../../attachments/b9313f30-e379-414e-ac0c-f676cafaea8e/git-fc8c850a7860.png)

### 3）查看状态：工作区的修改添加到了暂存区

![git-4811f58ded45.png](../../attachments/64341ae6-89f3-412d-9cc2-8d3d56bdfbec/git-4811f58ded45.png)

### 4）将暂存区文件提交到本地库

![git-b463957e8b5c.png](../../attachments/2fe6929c-af82-459a-b301-738b23f97dfc/git-b463957e8b5c.png)

## 4.2 比较文件

![git-98fe82c435fa.webp](../../attachments/8db7189d-fca8-40ce-a1d6-7d04277180f4/git-98fe82c435fa.webp)

### 1）将工作区中的文件和暂存区进行比较：

```bash
git diff <file>
```

![git-4096891a73f3.webp](../../attachments/e03fb431-26ba-4849-bc8a-c94e8663ba1b/git-4096891a73f3.webp)

提示：减号和加号分别代表两个对比的文件！

### 2）将工作区中的文件和本地库当前版本进行比较：

```bash
 git diff HEAD <file>
```

![git-81fd5fc25db9.webp](../../attachments/09d886eb-4311-409a-b4fb-5afa69ba5c7b/git-81fd5fc25db9.webp)

### 3）查看暂存区和本地库最新提交版本的差别：

```bash
git diff --cached <file>
```

![git-5bbdad09acf6.webp](../../attachments/1a0b3aa5-8916-4810-8b26-a53340284e40/git-5bbdad09acf6.webp)

## 4.3 查看历史版本

### 4.3.1 基本语法

```bash
# 查看版本信息
git reflog
git reflog -n 数量

# 查看版本详细信息 （键盘看q退出日志查看）
git log
```

### 4.3.2 使用举例

![git-36769f7f57e2.png](../../attachments/5a29fb50-a088-4ee7-bc86-1da28aad3c47/git-36769f7f57e2.png)

## 4.4 版本穿梭(回退版本)

### 4.4.1 基本语法

```bash
git reset --hard 版本号
```

### 4.4.2 使用举例

### 1）首先查看当前的历史记录，可以看到当前是在48f4e22这个版本

![git-bd217d28919f.png](../../attachments/f3f67433-2e50-4269-9718-f8f37e3b8524/git-bd217d28919f.png)

### 2）切换到之前版本，8ca80d7版本，也就是我们第一次提交的版本

![git-2e661f79564d.png](../../attachments/183ad395-6a1b-4bd4-bcc5-bfa128136300/git-2e661f79564d.png)

### 3）切换完毕之后，再查看历史记录，当前成功切换到了8ca80d7版本

![git-2f837c18f1d3.png](../../attachments/cf980d44-22fd-4019-bb4a-a2791b9a4937/git-2f837c18f1d3.png)

### 4）然后查看文件hello.txt，发现文件内容已经变化

![git-b7b1daad6915.png](../../attachments/b71ac5f5-02ce-4783-aaee-6dd641c35700/git-b7b1daad6915.png)

说明：Git切换版本，底层其实是移动的HEAD指针。

![git-d0d9247f1cf4.webp](../../attachments/2de1c625-ba97-4fdb-94fe-1b8b62bf44c6/git-d0d9247f1cf4.webp)

## 4.5 删除文件

### 4.5.1 基本语法

```bash
# 删除文件
rm 文件名

# 删除一个已经在本地版本库中的文件（注意：删除后需要提交）
git rm 文件名

# 删除后记录删除操作版本
git commit -m '删除描述'
```

### 4.5.2 使用举例

![git-a7c89cd43b00.webp](../../attachments/f64f6593-4d60-4300-90a6-629a361c7667/git-a7c89cd43b00.webp)

上面删除的只是工作区的文件，需要提交到本地仓库