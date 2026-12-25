# 第 7 章 · Coze的Windows平台部署

> [!note] 🎯 **本章导读**：Coze 开源版、Coze Studio 的 Windows 本地化部署（Docker、模型配置）及 CozeLoop。

## 1、整体概述

### 1.1 Coze的开源

字节跳动于2025年7月26日开源其AI智能体开发平台Coze（中文名“扣子”），短短48小时内GitHub星标数突破9000+。

最大亮点在于其极致亲民的硬件要求——普通家用电脑（`2核CPU+4GB内存`）即可流畅运行。

**为什么Coze开源是劲爆新闻？**

之前我们在Coze上搭建的智能体只能交付给C端用户，如果交付给B端用户通常都是用Dify、n8n等平台上搭建智能体交付，因为企业用户要求`数据绝对安全`，放在公网上是不能接受的，而Dify恰好是可以私有化部署的。

现在Coze也开源了，意味着以后更多了一种选择，这绝对可以说是一个里程碑式的进步。

**为什么选择开源Coze？**

- 零成本商用：采用Apache 2.0协议，意味着你可以自由地用于商业用途，并进行二次开发
- 全链路开源：覆盖Agent开发（Studio）、测试/运维（Loop）、部署（SDK）
- 硬件平民化：告别动辄16G显存的GPU，普通笔记本即可运行AI工作流

### 1.2 两大核心组件

**两大核心组件：Coze Studio和Coze Loop。**

- 可视化开发工具Coze Studio：提供各类最新大模型和工具、多种开发模式和框架，从开发到部署，为你提供最便捷的 AI Agent 开发环境。github地址：[https://github.com/coze-dev/coze-studio](https://github.com/coze-dev/coze-studio)
- 运维管理工具Coze Loop：用于AI Agent运维和生命周期管理的平台。github地址：[https://github.com/coze-dev/coze-loop](https://github.com/coze-dev/coze-loop)

### 1.3 Coze本地化部署流程

Coze的本地化部署主要依赖Docker，其核心流程可以概括为以下四个阶段。

| 阶段 | 核心任务 | 关键操作/说明 |
| --- | --- | --- |
| 1. 环境准备 | 确保系统满足条件
并安装必要软件 | 确认电脑配置（建议双核CPU+4G内存以上），
安装`Docker`和`Git`。 |
| 2. 获取代码 | 下载Coze Studio开源
代码到本地 | 通过`git clone`命令或直接从GitHub下载ZIP
压缩包的方式获取源码。 |
| 3. 配置模型 | 配置Coze将要使用的
大语言模型 | 这是关键一步，主要有两种选择：**云端API模型**
（如火山方舟）或**本地模型**（如通过Ollama部署）。 |
| 4. 启动服务 | 使用Docker编译并
运行所有服务 | 在项目目录下执行Docker命令，完成后通过
浏览器访问 `http://localhost:8888`即可。 |

## 2、Coze Studio的安装和配置

![a7335debeb06fae32bd8a917320ff25b09425d9fc1bc6c3882c9053accc92f3b.webp](../../attachments/6b4073d9-20d4-45eb-916b-436c56e9c6ab/a7335debeb06fae32bd8a917320ff25b09425d9fc1bc6c3882.webp)

### 步骤1：安装Docker(环境准备)

**Docker是唯一前置依赖**，用于创建隔离运行环境：

1、下载安装包

- Docker官网下载地址：[https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/)
- 国内用户若下载慢，可使用飞书镜像包：[https://ay6exk7fyt.feishu.cn/drive/folder/IccNf2B4JlJOIvd2kWfcpYnRn4l](https://ay6exk7fyt.feishu.cn/drive/folder/IccNf2B4JlJOIvd2kWfcpYnRn4l)

![a3e834fd5ac35f25458dae3f452f57d688cf99f363bb1cffa6fed6c9f5a33aec.webp](../../attachments/9cc8f026-9313-44c6-8986-c022aa9ffffb/a3e834fd5ac35f25458dae3f452f57d688cf99f363bb1cffa6.webp)

2、安装设置

![cb30c82af216e0bb790582da54b9e2340864dd4f3423731f5a2c4303278b0221.webp](../../attachments/16982d8f-3cd1-4615-b9e2-efa622331e83/cb30c82af216e0bb790582da54b9e2340864dd4f3423731f5a.webp)

![f34906e28828212c932d9364b12cbede21c7d6c07fe0afb84090006a4c9a975c.webp](../../attachments/bcc8df3f-814b-46bd-b3b9-a190f87f5195/f34906e28828212c932d9364b12cbede21c7d6c07fe0afb840.webp)

3、安装完成后打开Docker Desktop，确认状态栏显示 **“Running”**  ✅

![fe523a722adfa840339c74df4c27bddfd0f0c10964da79c8af43905473d63cfa.webp](../../attachments/4d292d98-96f3-4f48-a337-8ea2fa133ec0/fe523a722adfa840339c74df4c27bddfd0f0c10964da79c8af.webp)

![7f771f2aad89f4d6419d50b8aa7733a634b478f49e4c60495ac382ace7fd2205.webp](../../attachments/cd85b91e-3b97-4782-be31-3385532ddfb0/7f771f2aad89f4d6419d50b8aa7733a634b478f49e4c60495a.webp)

> 个别首次安装的小伙伴会被windows系统提示需要安装`适用于Linux的Windows子系统`。这里选择确认安装。稍等片刻后会完成安装。
> 

4、配置多个镜像加速器

在安装Coze之前，我们要先进行Docker中镜像网站的设置，因为默认的镜像是国外的网址，访问不到，国内或没有加速器的需要配置docker镜像源，修改方式如下：

![f4bf978d21d29ad85aebce523de9ce1fb35c410c7f06847b4045876a3da817df.webp](../../attachments/c389bba3-c51c-4c18-8407-bd5469cb9033/f4bf978d21d29ad85aebce523de9ce1fb35c410c7f06847b40.webp)

```bash
"registry-mirrors": [  
"https://registry.docker-cn.com",
"https://s4uv0fem.mirror.aliyuncs.com",
"https://docker.1ms.run",
"https://registry.dockermirror.com",
"https://docker.m.daocloud.io",
"https://docker.kubesre.xyz",
"https://docker.mirrors.ustc.edu.cn",
"https://docker.1panel.live",
"https://docker.kejilion.pro",
"https://dockercf.jsdelivr.fyi",
"https://docker.jsdelivr.fyi",
"https://dockertest.jsdelivr.fyi",
"https://hub.littlediary.cn",
"https://proxy.1panel.live",
"https://docker.1panelproxy.com",
"https://image.cloudlayer.icu",
"https://docker.1panel.top",
"https://docker.anye.in",
"https://docker-0.unsee.tech",
"https://hub.rat.dev",
"https://hub3.nat.tf",
"https://docker.1ms.run",
"https://func.ink",
"https://a.ussh.net",
"https://docker.hlmirror.com",
"https://lispy.org",
"https://docker.yomansunter.com",
"https://docker.xuanyuan.me",
"https://docker.mybacc.com",
"https://dytt.online",
"https://docker.xiaogenban1993.com",
"https://dockerpull.cn",
"https://docker.zhai.cm",
"https://dockerhub.websoft9.com",
"https://dockerpull.pw",
"https://docker-mirror.aigc2d.com",
"https://docker.sunzishaokao.com",
"https://docker.melikeme.cn"  
]

```

到这里，Docker已经安装配置好了。

### 步骤2：下载Coze安装包

#### 安装方式1：Github/Gitee

1. 打开Docker Desktop内置终端（右下角Terminal图标）
2. 执行以下命令：

```bash
# 克隆官方仓库代码
git clone https://github.com/coze-dev/coze-studio.git
```

**注意：**由于github下载较慢，大家可以将github上coze-studio镜像下载到gitee平台，然后从gitee平台下载。

1）在gitee平台上：

![75e0347560cd25847afcc0f17f83bf52de1de2b31eed74c0eaca925d8c4f42d4.webp](../../attachments/4938ae05-0fba-4677-b89b-404d82f3551c/75e0347560cd25847afcc0f17f83bf52de1de2b31eed74c0ea.webp)

2）复制Github上的coze-studio地址

![38306fc81d808bfc6c15c61357990c6ae80d9e9eb7864f5bca12e67949eb0ded.webp](../../attachments/f0c44b5c-c688-40f0-a415-a3518d0fd867/38306fc81d808bfc6c15c61357990c6ae80d9e9eb7864f5bca.webp)

粘贴到：

![00f67d55290698871d23aa88f66288b1ef684872c8f05ff8876dc1ea515786b7.webp](../../attachments/12a80f31-5cfb-436f-84bd-25eaee8cccee/00f67d55290698871d23aa88f66288b1ef684872c8f05ff887.webp)

3）下载完成以后，复制gitee上的地址：

![5ce387de19acec2ed07ba2f71ba6c909d939bea8c90ad59c28a8f94c5354b293.webp](../../attachments/297a0e5b-d3ff-4630-bb4b-492336623727/5ce387de19acec2ed07ba2f71ba6c909d939bea8c90ad59c28.webp)

粘贴到docker desktop客户端：

![6e052be08a694f1c81cf78d09c095aa69ec4fb45b605e3974bff855fd98940af.webp](../../attachments/f71285a4-0040-4e01-b360-b25a47751995/6e052be08a694f1c81cf78d09c095aa69ec4fb45b605e3974b.webp)

> 说明：git是一个从代码仓库拉取代码的工具，大家通过以下网址下载，安装一下即可。安装非常简单，安装以后，就可以使用git命令了。如果你没有安装git，请先安装git：[https://git-scm.com/downloads](https://git-scm.com/downloads)
> 

#### 安装方式2：解压zip包

如果你不想安装git，你也可以直接下载github上coze的zip包，如下图：

[https://github.com/coze-dev/coze-studio](https://github.com/coze-dev/coze-studio)

![eb53bcd443c549612e1b4f0ddda9f266476df052f40b7c6a5e2f502833e48dfc.webp](../../attachments/30392be1-947c-43ad-83d5-2f5b1fafa55c/eb53bcd443c549612e1b4f0ddda9f266476df052f40b7c6a5e.webp)

下载后解压到指令目录即可。

### 步骤3：安装并配置模型

首次部署并启动 Coze Studio 开源版本之前，需要在 Coze Studio 项目中配置模型服务。否则，在创建Agent或工作流时将无法正确选择模型。

1、从模板目录复制doubao-seed-1.6模型的模板文件，并粘贴到配置文件目录中。

首先，进入根目录coze-studio下，在地址栏中输入“cmd”并按回车键。

![f18c2c75113bdbb481b9d63861a3ca70b792e1d5e80a85120aa9bcff96d9e70a.webp](../../attachments/f16452b0-8759-40b7-8a7d-1241a2b5afbd/f18c2c75113bdbb481b9d63861a3ca70b792e1d5e80a85120a.webp)

执行命令：

```bash
copy backend\conf\model\template\model_template_ark_doubao-seed-1.6.yaml backend\conf\model\ark_doubao-seed-1.6.yaml
```

2、修改配置文件目录中的模板文件，填入对应的参数

`id`：Coze Studio 中的模型 ID，由开发者自主定义，必须为非零整数，全局唯一。模型上线后请勿修改模型 ID。

`meta.conn_config.api_key`：在线模型服务的 API Key，获取方式见下方获取Key和Model接入点的api_key。

`meta.conn_config.model`：在线模型服务的模型 ID。本例中为 Volcengine Ark doubao-seed-1.6 模型接入点的 Endpoint ID，获取方式见下方获取Key和Model接入点的model。

**配置方案说明：**

模型配置是部署的核心，主要有以下两种方案，根据自己的需求（如网络条件、数据敏感性、成本）进行选择。

| 配置方式 | 优点 | 缺点 | 适用场景 |
| --- | --- | --- | --- |
| 云端API模型 (如火山方舟) | 模型能力强，响应速度快，无需消耗本地计算资源。 | 需要API Key（可能产生费用），需要联网，数据需传输到厂商云端。 | 体验Coze全部功能，需要最先进的模型能力，开发测试环境。 |
| 纯本地模型 (通过Ollama) | `数据完全私密`，离线可用，API调用`免费`。 | 本地硬件要求较高（尤其需要较好GPU），模型性能可能不及顶级云端模型。 | 对数据安全有严格要求，内网环境，希望完全掌控模型的场景。 |

#### 方案1：配置云端API模型（以火山方舟为例）

**1、创建 API Key**

进入火山引擎官网 [https://www.volcengine.com](https://www.volcengine.com) ，打开【控制台】。

![35efb18a014582fda6be77a757e358d28598679790f96e98a2f310dd1f1b46ac.webp](../../attachments/4886891f-5e5e-46d8-8d6f-ed9e0a9f6776/35efb18a014582fda6be77a757e358d28598679790f96e98a2.webp)

搜索并进入【火山方舟】

![bfedc3101285710a4990c127fd66e37f3ad11e51c828b6756bcadc2db5bdd35f.webp](../../attachments/659e1526-f93d-4482-b0c6-17fbc987e9e7/bfedc3101285710a4990c127fd66e37f3ad11e51c828b6756b.webp)

点击【API Key 管理】下的【创建 API Key】，选择【创建】

![dfeaf49fb2124be66e855b7708c44033382bff8207b73532e8a04db2c3f4f601.webp](../../attachments/57311be3-5453-41bc-95cd-2dcfe6b067d0/dfeaf49fb2124be66e855b7708c44033382bff8207b73532e8.webp)

点击小眼睛即可查看 API Key ，复制备用。

![8a503c6e937c9e16d40bd6090057bc18490ac956880eea73b65c0c51a33e833b.webp](../../attachments/5690a777-cb4e-460b-acf8-0ad73b89510e/8a503c6e937c9e16d40bd6090057bc18490ac956880eea73b6.webp)

**2、创建Endpoint**

进入【在线推理】页面，选择【自定义推理接入点】，点击【创建推理接入点】

![fde24780a585ac6558be9cc215786a568764f6b8ddb10403725fb6a7f719ba20.webp](../../attachments/10ba2d82-e0bc-4ea4-8bc1-91711686a283/fde24780a585ac6558be9cc215786a568764f6b8ddb1040372.webp)

输入接入点名称，建议以模型命名，点击【添加模型】

![b260f001c4406aaaecc99cec15d4dd499bd0f779ffe3d6a473374c3153a5ff0c.webp](../../attachments/f2d62c6c-2a8a-49bd-b739-3a2b869110e0/b260f001c4406aaaecc99cec15d4dd499bd0f779ffe3d6a473.webp)

模型目前支持：豆包、DeepSeek、Kimi、Qwen，这里以豆包 1.6 为例，选择后确定。

![c43f66474d030b688e49e3cac91b116105270d95a5b25d417f2d97a1146e03a0.webp](../../attachments/6d19c889-2d35-458a-99a2-3371e2306f07/c43f66474d030b688e49e3cac91b116105270d95a5b25d417f.webp)

![e6a113d141a375fdee81dcc20325f790de83efc0a0ca559ece93417e224449b9.webp](../../attachments/03c375cf-e916-4fa3-a11a-f4e06e37c0f0/e6a113d141a375fdee81dcc20325f790de83efc0a0ca559ece.webp)

勾选协议，点击【开通模型并接入】。

![4afd5f0d182881bbbd65d0036988ba091ecd72f05583438501e93c0dbacde86d.webp](../../attachments/f53eae03-74c8-40ff-b63b-9e0647b6b949/4afd5f0d182881bbbd65d0036988ba091ecd72f05583438501.webp)

补充：如果是模型首次开通需要实名认证，输入个人信息，手机刷脸验证。

复制Endpoint。注意：模型名称下方的 ID 就是Endpoint。

![506834e8dda703ffb0c27a9fc94b595d68cc1f8e61fd81db755ed5d33ad1c495.webp](../../attachments/a1cdec7a-8abf-4361-a4ab-7be86f75fba0/506834e8dda703ffb0c27a9fc94b595d68cc1f8e61fd81db75.webp)

**3、配置 Coze 文件**

找到前面的文件：ark_doubao-seed-1.6.yaml，进行编辑

- id 修改为任意 5 位以上纯数字。

![bab3089bba1e1cd467d8d6d788af22f2099fbc7790db2ca05fa272599eb098d4.webp](../../attachments/2e57493e-0745-4c60-8665-f5284e18e9f4/bab3089bba1e1cd467d8d6d788af22f2099fbc7790db2ca05f.webp)

- 将前面创建的【API Key】和【Endpoint】填入下图位置内，保存并关闭文件。

![88c90b029846ef6e2a98705a522186c2b5acb4593a821c8792c94b780ec0054e.webp](../../attachments/b1487686-e5a8-4b62-93dd-c1a5ea518a2b/88c90b029846ef6e2a98705a522186c2b5acb4593a821c8792.webp)

#### 方案2：配置纯本地模型（通过Ollama）

这种方法可以实现完全离线的私有化部署。

**1、安装Ollama**：首先在本地安装Ollama，它是一个用于在本地运行大模型的工具。

**2、拉取模型**：通过Ollama拉取你想要的模型，例如在命令行中执行 `ollama pull qwen2.5:7b`来下载一个开源模型。

**3、配置Coze**：在Coze项目目录下，找到Ollama的配置文件模板model_template_ollama.yaml，

![c1c82c864637af4f4f039b7a7d103f207376533faa9c342db97d0acb659aee4d.webp](../../attachments/8af97226-0f24-4942-9593-634d68a35a48/c1c82c864637af4f4f039b7a7d103f207376533faa9c342db9.webp)

将其复制并重命名为model_ollama.yaml，保存到 backend/conf/model/ 目录下：

![53ee60a752a5f16b46ceeddd2aa62cd2ab8a1c8eea0363a2b679c9e261e3e7cf.webp](../../attachments/71e45802-ba26-4c77-9079-9804165146ec/53ee60a752a5f16b46ceeddd2aa62cd2ab8a1c8eea0363a2b6.webp)

修改其中的 base_url为Ollama的服务地址（通常是 `http://host.docker.internal:11434`），并指定你拉取的 model 名称。

![09eafbf05544ae91944e377e0b3633cdef98e51817eba246189c3d3553fa06d1.webp](../../attachments/d182b007-b61e-44c3-a5d7-d22b8ac714fb/09eafbf05544ae91944e377e0b3633cdef98e51817eba24618.webp)

### 步骤4：安装并启动Coze

下图中有一个名叫docker的目录，我们要进入到这个项目文件夹中，进行安装。

![efe7c9eee8af632cacd2a3636b01a8ac759ddb01404a1b5abe8fa14fbdd8e0c6.webp](../../attachments/0caf4de2-d736-4dc9-9353-3b9719d5d5af/efe7c9eee8af632cacd2a3636b01a8ac759ddb01404a1b5abe.webp)

在当前目录下，测试如下：

**1、输入docker，点击回车键后，返回下图这样的结果，表明安装是成功的，没有任何问题。**

![e2a862337e51ec4a2c942f4681a70891b9c5dbf03997d3b7267cf96ce8ad0107.webp](../../attachments/d973f59f-59a6-4b65-a285-584ad5ac067c/e2a862337e51ec4a2c942f4681a70891b9c5dbf03997d3b726.webp)

**2、环境变量配置**

执行如下命令，重命名环境配置文件：

```bash
copy .env.example .env   #或执行：cp .env.example .env
```

![240729d9b7cc27e463e782e2c5f8f584750d0b3171e6239a0045f6d19e4fdcf7.webp](../../attachments/d543891c-f527-40be-81c9-cf7ddac8ad56/240729d9b7cc27e463e782e2c5f8f584750d0b3171e6239a00.webp)

**3、在Docker里启动Coze**

首次启动可能需要5-10分钟（依赖网络速度），运行一下这条命令：

```bash
docker compose --profile '*' up -d
```

![d0f22e20e060e3fd8c0eb78bd520ceadec76e9ec5d2f87c74a2d48799e558262.webp](../../attachments/2970029e-67f6-4e58-b440-e7efa57c4363/d0f22e20e060e3fd8c0eb78bd520ceadec76e9ec5d2f87c74a.webp)

> 这个命令的含义是：
> 

> 
> 

> - `docker compose`：使用Docker Compose运行服务
> 

> - `--profile '*'`：启用所有profile配置
> 

> - `up`：启动服务（没有就创建容器，有就重启）
> 

> - `-d`：detached模式，即在后台运行
> 

出现下图表示成功：

![d80317449ecc27ba8796870894da956e2d74d5cce110d4fb718cb79d43b663cf.webp](../../attachments/7d71897e-f696-431a-b543-c3cba3d66ab6/d80317449ecc27ba8796870894da956e2d74d5cce110d4fb71.webp)

**4、安装结束后，查看运行状态**

```bash
docker compose ps
```

打开安装好的docker客户端，正常就可以看到docker启动起来了。

```bash
docker compose ps
```

我们打开安装好的docker客户端，正常就可以看到docker启动起来了。

![380f1f43508f9290875d1386af7c80831f13dc538cb3740b364abfb82d82b8a2.webp](../../attachments/7bd4c55b-5206-4022-9965-bcfaa9d394ba/380f1f43508f9290875d1386af7c80831f13dc538cb3740b36.webp)

### 步骤5：初始化并访问Coze管理界面

安装好后，我们打开浏览器，访问[http://localhost:8888/来打开](http://localhost:8888/来打开) Coze Studio ，可以看到如下界面。

![3bf3418b8c660417abfbd9a435209afc7adfe1e4f6068c09838272f86be75f67.webp](../../attachments/636bbc20-c2bc-4384-b87f-f7ca8506811a/3bf3418b8c660417abfbd9a435209afc7adfe1e4f6068c0983.webp)

登录进去，即可正常使用了

![17609b63bf297c290ec68b8f70185df480f0292aeffef4fe4bfaab09d2dc2bbe.webp](../../attachments/064388f0-a7a5-4e43-a240-1b9553c2bdfc/17609b63bf297c290ec68b8f70185df480f0292aeffef4fe4b.webp)

正常就可以看到docker启动起来了。

> 小遗憾：目前功能较商业版还比较简陋，但未来可期！
> 

## 3、CozeLoop(扣子罗盘)指南

### 3.1 介绍

![00d78ece09f2a49b6d60961a9dc327047a36ffff060d25ce3b642e1f2d26ecf5.webp](../../attachments/5d167a10-84fb-434d-9e97-a0ff515bfda8/00d78ece09f2a49b6d60961a9dc327047a36ffff060d25ce3b.webp)

Coze Loop 是一个面向开发者，专注于 AI Agent 开发与运维的平台级解决方案。 它可以解决 AI Agent 开发过程中面临的各种挑战，提供从开发、调试、评估、到监控的全生命周期管理能力。

### 3.2 部署

**1、前期准备工作**

安装 CozeLoop 开源版之前，确保您的软硬件环境满足以下要求：

- Go：已安装Go SDK，且版本为1.23.4及以上版本。配置GOPATH，同时将${GOPATH}/bin加入到环境变量PATH中，保证安装的二进制工具可找到并运行。
- Docker：提前安装Docker、Docker Compose，并启动 Docker 服务
- 模型：已开通OpenAI或火山方舟等在线模型服务。

**2、克隆仓库**

```bash
git clone https://gitee.com/shkstart/coze-loop.git
```

![b389d089a60a60e93f40e6ead53313e1c5d934b6b7b0338dc706253b476d2905.webp](../../attachments/36e2f8fc-eab4-4b2e-800b-9ffb06c5d364/b389d089a60a60e93f40e6ead53313e1c5d934b6b7b0338dc7.webp)

**3、配置模型**

编辑文件coze-loop/release/deployment/docker-compose/conf/model_config.yaml，修改 api_key 和 model 字段。以火山方舟为例：

- api_key：火山方舟 API Key。（参考Coze Studio中的同步骤情况）
- model：火山方舟模型接入点的 Endpoint ID。（参考Coze Studio中的同步骤情况）

![b4b756e06c65cae04da8942cc99f9094a58db2dc8d0895517ba158deaddb091b.webp](../../attachments/7ebe496b-b98b-4843-8db2-e4f970ce94d9/b4b756e06c65cae04da8942cc99f9094a58db2dc8d0895517b.webp)

**4、启动服务**

![9d0db629f0657222dc5896b475e32ac20fbe3d192b957543cba1dc7facd2d2b0.webp](../../attachments/0309369e-81f2-4d51-ae74-b45a9a026826/9d0db629f0657222dc5896b475e32ac20fbe3d192b957543cb.webp)

在上述目录下，启动服务。但在服务启动之前，需要修改.env和docker-compose.yml文件，将文件内8888端口改为8889，因为前者被coze-studio绑定，不改会启动失败。

更改完成以后，执行启动命名：

```bash
docker compose -f docker-compose.yml --env-file .env --profile "*" up
```

![a65bb16dd21a17f00a1e4ac02c847172252280d59df6fcceb4d9e75be66b8a10.webp](../../attachments/39716f0f-d697-4d97-80b0-da7661cb56ad/a65bb16dd21a17f00a1e4ac02c847172252280d59df6fcceb4.webp)

首次启动需要拉取镜像、构建本地镜像，可能耗时较久，请耐心等待。部署过程中，你会看到以下日志信息。如果回显信息中”提示后端构建完成“，表示 CozeLoop 已成功启动。

**5、访问 CozeLoop 开源版**

通过浏览器访问 Coze Loop 开源版 `http://localhost:8082`。

![f1e968796d4e8dbc020918b4a54e65f042634d6bab43edcf393bd81be45d521c.webp](../../attachments/2a80e456-8008-4071-aa6b-06c7b0dca83c/f1e968796d4e8dbc020918b4a54e65f042634d6bab43edcf39.webp)

![f9642c05e05e41f4be5a5c69f07b3cf017bf8e336de0c5a6282d45f7ce6d0bc5.webp](../../attachments/a557a31a-929b-4ed4-9594-917a0cb67ce9/f9642c05e05e41f4be5a5c69f07b3cf017bf8e336de0c5a628.webp)

### 3.3 使用 Coze Loop

登录 Coze Loop，使用 Playground 的功能。选择模型配置，然后在预览与调试窗口进行对话。

### 3.4 使用 Coze Loop 开源版

1、Prompt 开发：Coze Loop 的 Prompt 开发模块为开发者提供了从编写、调试、优化到版本管理的全流程支持，通过可视化 Playground 实现 Prompt 的实时交互测试，让开发者能够直观比较不同大语言模型的输出效果。

![202cc32dae8e1e4a0795288d8a4cd17cd2769c0398fcb4db4189484073aea893.webp](../../attachments/1b11ce44-216b-437c-8246-3b63450b6c7a/202cc32dae8e1e4a0795288d8a4cd17cd2769c0398fcb4db41.webp)

- 评测：Coze Loop 评测模块为开发者提供系统化的评测能力，能够对 Prompt 和扣子智能体的输出效果进行多维度自动化检测，例如准确性、简洁性和合规性等。
- 观测：Coze Loop 为开发者提供了全链路执行过程的可视化观测能力，完整记录从用户输入到 AI 输出的每个处理环节，包括 Prompt 解析、模型调用和工具执行等关键节点，并自动捕获中间结果和异常状态。
- [Prompt 开发与调试](https://loop.coze.cn/open/docs/cozeloop/create-prompt)：Coze Loop 提供了完整的提示词开发流程。
- [评测](https://loop.coze.cn/open/docs/cozeloop/evaluation-quick-start)：Coze Loop 的评测功能提供标准评测数据管理、自动化评估引擎和综合的实验结果统计。
- [Trace 上报与查询](https://loop.coze.cn/open/docs/cozeloop/trace_integrate)：Coze Loop 支持对平台上创建的 Prompt 调试的 Trace 自动上报，实时追踪每一条 Trace 数据。

![f984cadf779d28fee4be4f9e037f4186afe07fd153eee7e4102f962f4959b9a0.webp](../../attachments/bad9c57d-5028-41ca-8e9c-80f981398ce7/f984cadf779d28fee4be4f9e037f4186afe07fd153eee7e410.webp)

![6199ccc78f18ad0d550c30f665882268ff11937073fc06c0d3cec257cf3491ad.webp](../../attachments/bb7def80-5f10-4639-adf7-855d8e9c9ada/6199ccc78f18ad0d550c30f665882268ff11937073fc06c0d3.webp)

- [开源版使用Coze Loop SDK](https://github.com/coze-dev/coze-loop/wiki/8.-开源版使用-CozeLoop-SDK)：Coze Loop 三个语言的 SDK均适用于商业版和开源版。对于开源版，开发者只需要初始化时修改部分参数配置。

另一个版本：

Prompt调试

- Playground 调试、对比
- Prompt版本管理

评测

- 管理评测集
- 管理评估器
- 管理实验

观测

- SDK上报Trace
- Trace 数据观测

模型

- 支持接入OpenAl、火山方舟等模型