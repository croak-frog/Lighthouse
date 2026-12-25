# 第 7 章 · read命令

> [!note] 🎯 **本章导读**：本章讲解 read 命令的作用、基本语法和案例实操。

## 7.1 作用

读取终端输入到指定变量中

## 7.2 基本语法

read  （选项）  （参数）

### 1）选项：

-p：指定读取值时的提示符。

-t：指定读取值时等待的时间（秒）如果-t不加表示一直等待。

### 2）参数

变量：指定读取值的变量名。

## 7.3 案例实操

提示7秒内，读取控制台输入的名称。

```bash
atguigu@ubuntu:~$ vim read.sh
```

写入以下内容。

```bash
#!/bin/bash

read -t 7 -p "Enter your name in 7 seconds :"  NAME
echo $NAME
```

保存退出。

```bash
atguigu@ubuntu:~$ chmod 777 read.sh
atguigu@ubuntu:~$ ./read.sh
Enter your name in 7 seconds : atguigu
atguigu
```