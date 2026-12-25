# 第 1 章 · Shell概述

> [!note] 🎯 **本章导读**：本章介绍 Shell 的概念、Linux 提供的 Shell 解析器以及 Ubuntu 默认的 bash。

### 1）Linux提供的Shell解析器有

```bash
atguigu@ubuntu:~$ cat /etc/shells
# /etc/shells: valid login shells
/bin/sh
/bin/bash
/usr/bin/bash
/bin/rbash
/usr/bin/rbash
/usr/bin/sh
/bin/dash
/usr/bin/dash
```

### 2）Ubuntu默认的解析器是bash

```bash
atguigu@ubuntu:~$ echo $SHELL
/bin/bash
```