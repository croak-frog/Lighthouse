# 第 5 章 · APT软件包管理器

> [!note] 🎯 **本章导读**：本章讲解 APT 软件包管理器：更新软件包列表、安装、卸载和搜索软件包。

APT（Advanced Packaging Tools）是Debian及其派生Linux的软件包管理器，可以自动下载，配置，安装二进制或者源代码格式的软件包，因此简化了Unix系统上管理软件的过程。

APT常用命令：

```
用法： apt [选项] 命令

命令行软件包管理器 apt 提供软件包搜索，管理和信息查询等功能。
它提供的功能与其他 APT 工具相同（像 apt-get 和 apt-cache），
但是默认情况下被设置得更适合交互。

常用命令：
  list - 根据名称列出软件包
  search - 搜索软件包描述
  show - 显示软件包细节
```

install - 安装软件包

```bash
  reinstall - 重新安装软件包
```

remove - 移除软件包

```bash
  autoremove - 卸载所有自动安装且不再使用的软件包
```

update - 更新可用软件包列表

```bash
  upgrade - 通过 安装/升级 软件来更新系统
  full-upgrade - 通过 卸载/安装/升级 来更新系统
  edit-sources - 编辑软件源信息文件
  satisfy - 使系统满足依赖关系字符串
```

### 1）更新可用软件包列表

```bash
zxf@ubuntu:~/桌面$ sudo apt update
```

### 2）使用APT安装软件包

```bash
# net-tools是一个网络相关的工具包，比如提供ifconfig命令查看ip
zxf@ubuntu:~/桌面$ sudo apt install net-tools
```

常用参数：-y 不确认直接安装

### 3）使用APT卸载软件包

```bash
zxf@ubuntu:~/桌面$ sudo apt remove net-tools
```

常用参数：-y 不确认直接卸载

### 4）使用APT搜索软件包

```bash
zxf@ubuntu:~/桌面$ sudo apt search net-tools
```