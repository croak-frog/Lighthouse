# 第 9 章 · Shell工具

> [!note] 🎯 **本章导读**：本章讲解 Shell 工具 cut 和 awk 的用法。

## 9.1 cut

cut的工作就是“剪”，具体的说就是在文件中负责剪切数据用的。cut 命令从文件的每一行剪切字节、字符和字段并将这些字节、字符和字段输出。

### 1）基本用法

cut  [选项参数]  filename

说明：默认分隔符是制表符

### 2）选项参数说明

选项参数	功能

-f	列号，提取第几列

-d	分隔符，按照指定分隔符分割列，默认是制表符“\t”(只能是一个字符)

### 3）案例实操

### （1）数据准备

```bash
atguigu@ubuntu:~$ vim cut.txt
dong shen
guan zhen
wo  wo1
lai  lai1
le  le1
```

### （2）切割cut.txt第一列

```bash
atguigu@ubuntu:~$ cut -d " " -f 1 cut.txt
dong
guan
wo
lai
le
```

### （3）切割cut.txt第二、三列

```bash
atguigu@ubuntu:~$ cut -d " " -f 2,3 cut.txt
shen
zhen
 wo1
 lai1
 le1
```

### （4）在cut.txt文件中切割出guan

```bash
atguigu@ubuntu:~$  cat cut.txt |grep guan |cut -d " " -f 1
guan
```

### （5）选取系统PATH变量值，第2个“：”开始后的所有路径：

```bash
atguigu@ubuntu:~$ echo $PATH
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin

atguigu@ubuntu:~$ echo $PATH |cut -d ":" -f 3-
/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin
```

### （6）切割ifconfig 后打印的IP地址

```bash
atguigu@ubuntu:~$ ifconfig ens33 |grep netmask |cut -d "i" -f 2 |cut -d " " -f 2
192.168.10.150
```

注意：ifconfig命令需要单独下载一个包：net-tools

## 9.2 awk

一个强大的文本分析工具，把文件逐行的读入，以空格为默认分隔符将每行切片，切开的部分再进行分析处理。

### 1）基本用法

awk  [选项参数]  '/pattern1/{action1}  /pattern2/{action2}...'  filename

pattern：表示awk在数据中查找的内容，就是匹配模式。

action：在找到匹配内容时所执行的一系列命令。

### 2）选项参数说明

选项参数	功能

-F	指定输入文件的分隔符

-v	赋值一个用户定义变量

### 3）案例实操

### （1）数据准备

```bash
atguigu@ubuntu:~$ cp /etc/passwd ./
```

passwd数据的含义

用户名:密码(加密过后的):用户id:组id:注释:用户家目录:shell解析器

### （2）搜索passwd文件以root关键字开头的所有行，并输出该行的第7列。

```bash
atguigu@ubuntu:~$ awk -F : '/^root/{print $7}' passwd

/bin/bash
```

### （3）搜索passwd文件以root关键字开头的所有行，并输出该行的第1列和第7列，中间以“，”号分割。

```bash
atguigu@ubuntu:~$ awk -F : '/^root/{print $1","$7}' passwd
root,/bin/bash
```

注意：只有匹配了pattern的行才会执行action。

### （4）只显示/etc/passwd的第一列和第七列，以逗号分割，且在所有行前面添加列名user，shell在最后一行添加"atguigu，/bin/zuishuai"。

```bash
atguigu@ubuntu:~$ awk -F : 'BEGIN{print "user, shell"} {print $1","$7} END{print "atguigu,/bin/zuishuai"}' passwd
user, shell
daemon,/usr/sbin/nologin
bin,/usr/sbin/nologin
。。。
sunwukong,/bin/bash
atguigu,/bin/zuishuai
```

注意：BEGIN 在所有数据读取行之前执行；END 在所有数据执行之后执行。

### （5）将passwd文件中的用户id增加数值1并输出

```bash
atguigu@ubuntu:~$ awk -v i=1 -F : '{print $3+i}' passwd
1
2
3
4
...
...
1003
```

### 4）awk的内置变量

变量	说明

FILENAME	文件名

NR	行号

NF	切割后列的个数

### 5）案例实操

### （1）统计passwd文件名，每行的行号，每行的列数

```bash
atguigu@ubuntu:~$ awk -F : '{print "filename:" FILENAME  ",linenum:" NR ",col:" NF}' passwd
filename:passwd,linenum:1,col:7
filename:passwd,linenum:2,col:7
filename:passwd,linenum:3,col:7
。。。
```

### （2）查询ifconfig命令输出结果中的空行所在的行号

```bash
atguigu@ubuntu:~$ ifconfig |awk '/^$/{print NR}'
9
18
```

### （3）切割IP

```bash
atguigu@ubuntu:~$ ifconfig ens33 |awk -F " " '/inet /{print $2}'
192.168.10.150
```