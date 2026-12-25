# 第 2 章 · Shell脚本入门

> [!note] 🎯 **本章导读**：本章讲解 Shell 脚本格式、第一个 helloworld 脚本，以及脚本的多种执行方式。

## 2.1 脚本格式

脚本以#!/bin/bash开头（指定解析器）。

## 2.2 第一个Shell脚本：helloworld.sh

### 2.2.1 需求

建一个Shell脚本，输出helloworld

### 2.2.2 案例实操：

```bash
atguigu@ubuntu:~$ vim helloworld.sh

在helloworld.sh中输入如下内容

#!/bin/bash
echo "Hello shell!"
```

保存退出。

### 2.2.3 脚本的常用执行方式

### 1）第一种：采用bash或sh+脚本的相对路径或绝对路径（不用赋予脚本+x权限）

### （1）sh+脚本的相对路径。

```bash
atguigu@ubuntu:~$ sh ./helloworld.sh
helloworld
```

### （2）sh+脚本的绝对路径。

```bash
atguigu@ubuntu:~$ sh /home/atguigu/helloworld.sh
helloworld
```

### （3）bash+脚本的相对路径。

```bash
atguigu@ubuntu:~$ bash ./helloworld.sh
helloworld
```

### （4）bash+脚本的绝对路径。

```bash
atguigu@ubuntu:~$ bash /home/atguigu/helloworld.sh
helloworld
```

### 2）第二种：采用输入脚本的绝对路径或相对路径执行脚本（必须具有可执行权限+x）

### （1）首先要赋予helloworld.sh 脚本的+x权限

```bash
atguigu@ubuntu:~$ chmod +x helloworld.sh
```

### （2）执行脚本

① 相对路径。

```bash
atguigu@ubuntu:~$ ./helloworld.sh
helloworld
```

② 绝对路径。

```bash
atguigu@ubuntu:~$ /home/atguigu/helloworld.sh
helloworld
```

注意：第一种执行方法，本质是bash解析器帮你执行脚本，所以脚本本身不需要执行权限。第二种执行方法，本质是脚本需要自己执行，所以需要执行权限。