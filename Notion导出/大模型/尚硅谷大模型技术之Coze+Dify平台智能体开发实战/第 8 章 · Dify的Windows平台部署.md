# 第 8 章 · Dify的Windows平台部署

> [!note] 🎯 **本章导读**：Dify 的 Windows 部署：Docker Desktop 安装、拉取代码、配置与访问。

讲师：尚硅谷宋红康（江湖人称：康师傅）

官网：[www.atguigu.com](http://www.atguigu.com)

douyin账号：是康师傅呀(尚硅谷)

---

## 1. Docker DeskTop安装

### 1.1 下载-安装包

官网：[https://www.docker.com/](https://www.docker.com/)

方式1：选择版本下载：

![477d0880b4c6993bd213ad3fa0e15f2a9eee533c997e1724cc303fba034e4b42.webp](../../attachments/9d7066c8-f57e-4eea-a962-0ef09257d68d/477d0880b4c6993bd213ad3fa0e15f2a9eee533c997e1724cc.webp)

方式2：从视频资料里获取

![7a82d5cb228dd10f7744f51bbbdc58178200b4688564b8af80f226d0d392bdbb.webp](../../attachments/a20fdb9c-81de-4ab6-be1c-1976fedb9ff2/7a82d5cb228dd10f7744f51bbbdc58178200b4688564b8af80.webp)

### 1.2 OK即可

![81cd7f4fcc4db203103391e1e39b9c0e8d624f385d4524d27b357e50917f22b9.webp](../../attachments/0c81f435-64a8-4f78-8f0f-83d9a84c2bd4/81cd7f4fcc4db203103391e1e39b9c0e8d624f385d4524d27b.webp)

### 1.3 等待安装完成

![44b9f0d0a89125ab0fb2e2569330644bf3f01c8c776c5f857ca19d50948c63d3.webp](../../attachments/ef985ab4-ed20-452d-aaa0-a2de636c93b5/44b9f0d0a89125ab0fb2e2569330644bf3f01c8c776c5f857c.webp)

### 1.4 重启电脑

![75639c01de8d2cc5747365baa42ea7dd048fb845271747bcffc4fbec10a0fa25.webp](../../attachments/28332c5e-2687-4f56-8e52-da98a5757510/75639c01de8d2cc5747365baa42ea7dd048fb845271747bcff.webp)

也可以关闭窗口，稍后自行重启。

### 1.5 接受服务协议

**重启后自动弹出**

![8408e44d243f754d0919ffb7dfa02c9a250d68a8bf0ea90a5dc082dc010b3ecf.webp](../../attachments/6a41c4cc-89c4-41af-a472-5e63e617bbe7/8408e44d243f754d0919ffb7dfa02c9a250d68a8bf0ea90a5d.webp)

### 1.6 完成安装

![e63e073fd66c254b7ecac51e350dacc24b6464192123ccbbcd19e3ea2d51e16a.webp](../../attachments/43df7b95-d642-4c1c-9383-e173be1513c1/e63e073fd66c254b7ecac51e350dacc24b6464192123ccbbcd.webp)

### 1.7 允许控制

![f5fdac3054d365c8434f76bf42da78a0464d59027e1dd7d824564ba2e0e2fd91.webp](../../attachments/e7acd6ce-dc2b-46dc-80bc-527871885a39/f5fdac3054d365c8434f76bf42da78a0464d59027e1dd7d824.webp)

### 1.8 不登录使用

![b9762788359dfa3968065edea5726de7f2105c7169f563669d883a32d1030692.webp](../../attachments/a8fb9fe7-c7ef-4eaf-bc63-9b831737bdbe/b9762788359dfa3968065edea5726de7f2105c7169f563669d.webp)

### 1.9 跳过

![ab78174871e1d591305289d57c98f320d71d7aaf2a637ccf8b54e7e6ef79aa91.webp](../../attachments/aee4862c-6ba1-4ab3-939c-3a5e1236b896/ab78174871e1d591305289d57c98f320d71d7aaf2a637ccf8b.webp)

> 个别首次安装的小伙伴会被windows系统提示需要安装`适用于Linux的Windows子系统`。这里选择确认安装。稍等片刻后会完成安装。
> 

### 1.10 安装成功验证

通过win+r调取运行：输入cmd

![e44457153b2b6ed3f3c881dec37d561512481cb1e2899a3dfd0b917937d1ab23.webp](../../attachments/1d9ae7bc-139e-405d-9167-3f3adc3d8913/e44457153b2b6ed3f3c881dec37d561512481cb1e2899a3dfd.webp)

输入：docker。能显示如下内容即可成功

![c475f0790f5e5aa88a09d03912f54dad58c3f6c2f2ad73db9427d4f481e6f9b5.webp](../../attachments/8d347979-450b-4999-a09a-0e5143a210bb/c475f0790f5e5aa88a09d03912f54dad58c3f6c2f2ad73db94.webp)

## 2. 部署dify

### 2.1 拉取dify代码

github地址

> [https://github.com/langgenius/dify](https://github.com/langgenius/dify)
> 

或者使用本地提供给大家的：

![0126cbdda0148e27fe6a7334ada831c1f8fe43998ccc34d2ac39f232e172731e.webp](../../attachments/c69c8fd2-09b1-4a7a-b61d-218623489e2c/0126cbdda0148e27fe6a7334ada831c1f8fe43998ccc34d2ac.webp)

### 2.2 更改信息

> 下面的操作，在git的readme文档中都有。
> 

> 
> 

> [https://github.com/langgenius/dify/blob/main/README_CN.md](https://github.com/langgenius/dify/blob/main/README_CN.md)
> 

> 
> 

> 这里直接操作：
> 

进入dify仓库目录下的docker目录

复制.env.example为.env

![b332b41c41bc10143ae038301b87a3aa78e47465764121bd13744aa24c6c4edb.webp](../../attachments/012aaf97-521c-4177-95bf-b28df65cb503/b332b41c41bc10143ae038301b87a3aa78e47465764121bd13.webp)

然后按需更改.env文件的配置即可。 

> 比如，修改端口号。默认端口号是80。可以修改为8100
> 

![ccd51fba28be00819757da246fc711ae96e1f046ff4a158739190bbd68ec59ae.webp](../../attachments/a0f175e3-ac3b-4747-a5b8-ad0e6c91eb25/ccd51fba28be00819757da246fc711ae96e1f046ff4a158739.webp)

### 2.3 打开终端

如下操作可以在windows的命令行窗口进行，或者在docker客户终端中进行。

比如：在终端中进入docker目录

![fc468399d6a888f28aacfaa0cedce34523ecb0458c834284b9df41de418502f2.webp](../../attachments/3c4a35af-d05e-4c6c-ae74-3b1229d30640/fc468399d6a888f28aacfaa0cedce34523ecb0458c834284b9.webp)

### 2.4 安装

执行以下命令部署dify

```bash
docker compose up -d
```

> 这里注意，大概率会由于网络问题或镜像缺失问题发生报错。可以再次输入命令重新执行。
> 

![dc1977345d4802763f29403de7a4a700f6617e9c86e09cf7ad0f530d469496df.webp](../../attachments/fe3da388-9dc9-4d31-bf35-02031b53bc53/dc1977345d4802763f29403de7a4a700f6617e9c86e09cf7ad.webp)

安装完以后：

![eef57a5706235cdf60e9688c304980687556bae7973fc8c8cb18fdf825a1a7d1.webp](../../attachments/28772db6-5bac-47a8-8ec1-fe0b42c9d9dd/eef57a5706235cdf60e9688c304980687556bae7973fc8c8cb.webp)

再次输入：docker compose up -d

![bb041f055af1d1ba51042fea98c8ece77db469892b0c150134070f6f1a781fb8.webp](../../attachments/444ec7ad-6174-4a69-987d-d92e1b2a1ab0/bb041f055af1d1ba51042fea98c8ece77db469892b0c150134.webp)

### 2.5 访问dify

浏览器访问[localhost](http://localhost)即可

首次访问需要设置用户名密码，略。

使用方式和官方提供的平台是一样的。

![4974dd378700cd29b58ecefb10a35502affe990f53b278e88e4f3ca25dfbb4ab.webp](../../attachments/b240a73f-daec-42ca-8f77-5c347de38410/4974dd378700cd29b58ecefb10a35502affe990f53b278e88e.webp)