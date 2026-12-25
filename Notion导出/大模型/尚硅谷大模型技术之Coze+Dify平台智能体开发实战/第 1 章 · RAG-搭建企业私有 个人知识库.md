# 第 1 章 · RAG-搭建企业私有/个人知识库

> [!note] 🎯 **本章导读**：RAG 原理与执行流程、知识库平台对比，以及用 Cherry Studio、ima、Dify 搭建知识库。

讲师：尚硅谷-宋红康

官网：[尚硅谷](http://www.atguigu.com/)

---

## 1、RAG的理解

### 1.1 什么是RAG

RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合信息检索（Retrieval）与文本生成（Generation）的技术，旨在提升大语言模型在回答专业问题时的准确性和可靠性。

### 1.2 为什么需要RAG

**背景：**

- 大模型的知识冻结
- 大模型幻觉

`举例1：`

随着 LLM 规模扩大，训练成本与周期相应增加。因此，包含最新信息的数据难以融入模型训练过程，无法及时反映最新的信息或动态变化，导致 LLM 难以应对诸如“请推荐当前热门影片”等时间敏感性问题。

`举例2：`

大型语言模型（LLM）的训练依赖于网络上`海量公开的静态数据`，而某些`特定领域`（如企业内部资料、专有技术文档等）的数据通常不会作为公开的训练数据，导致模型在面对这些领域的查询时，可能因缺乏足够的信息而生成不准确甚至虚构的回复。

**解决方案：**

为了解决这一问题，RAG技术通过引入向量数据库（Vector Database）作为外部知识源，将模型缺失的知识以结构化的形式提供。

`举例1：`

LLM在考试的时候面对陌生的领域，答复能力有限，然后就准备放飞自我了，而此时RAG给了一些提示和思路，让LLM懂了开始往这个提示的方向做，最终考试的正确率从60%到了90%！

![3534cc6addff9f0e2d246ce60da8e4eb4155b9363e17e59b5b39c0f9e5b968b5.webp](../../attachments/f9eb39a5-c5ce-408f-bae4-b435abbaaa8b/3534cc6addff9f0e2d246ce60da8e4eb4155b9363e17e59b5b.webp)

`举例2：`

![5c9fa2ea072d776eae304480253b96e5ad7e36db168e4d8ef8dcb5df875bc363.webp](../../attachments/3805ff96-df76-48ac-97f5-48b586341b7c/5c9fa2ea072d776eae304480253b96e5ad7e36db168e4d8ef8.webp)

### 1.3 执行流程

![0c0c861d5ef41d9bc096ca25a0cc17e153bf63d7e49eb574628b0c461667a8e6.webp](../../attachments/74f0cd1c-ce84-48e8-bf06-79ee33f1262c/0c0c861d5ef41d9bc096ca25a0cc17e153bf63d7e49eb57462.webp)

![0ebc4d14b94f8ade5f0d72b416d538676387faf883ccf822c8de349f3b45679a.webp](../../attachments/12cae93d-3f70-421f-a0cd-9a41357dd152/0ebc4d14b94f8ade5f0d72b416d538676387faf883ccf822c8.webp)

> 检索-增强-生成过程：检索可以理解为第10步，增强理解为第13步（这里的提示词包含检索到的数据），生成理解为第15步。
> 

强调一下难点的步骤（蓝色部分）：

![1f64734fb96f55dacec6459e5ad28cab5656c4cf1e02a8bb59cfd48a7c4f4961.webp](../../attachments/40920695-4b72-4681-80f6-b720c2dc20a3/1f64734fb96f55dacec6459e5ad28cab5656c4cf1e02a8bb59.webp)

## 2、知识库的概述

### 2.1 哪些人需要搭建知识库

**小型企业主或创业者：**查阅和分享文件、文档、客户反馈、市场分析，大大提升你的工作效率。

**职场打工人或自由职业者：**无论是写作、设计、开发，还是视频制作，知识库都可以管理大量的素材、创意和客户需求，通过知识库，你可以轻松存储和搜索这些资料，并通过大模型二次创作

**教育工作者或学生：**利用知识库管理教学资源、课程安排、教材资料等，学生则可以将课堂笔记、参考书目和作业整理在一起，随时复习和备考。

**生活中的普通人：**无论是旅行计划、兴趣爱好，还是学习笔记，全部都可以集中在知识库管理。

### 2.2 知识库各个搭建平台对比

很多平台都支持个人知识库的搭建。这里做对比：

#### 2.2.1 核心定位和技术特点

![becb02fd5d5f999f2cab527b53e68a0de83f0e3724640a43601147e28d57428f.webp](../../attachments/c7512f8a-6aff-494b-ac7f-bde7dca8e08d/becb02fd5d5f999f2cab527b53e68a0de83f0e3724640a4360.webp)

#### 2.2.2 核心功能清单对比

![632f5c5854fd72619bca8b103d9e33021587ff7b5a470492c351703603a492ff.webp](../../attachments/4d5feb4e-e381-4bfb-b48f-00f9ee94afc2/632f5c5854fd72619bca8b103d9e33021587ff7b5a470492c3.webp)

#### 2.2.3 部署资源要求

**1、GPU依赖区分**

- 必须GPU：RAGFlow（复杂解析）、AnythingLLM本地模式（大模型推理）
- 无需GPU：Dify（云端推理）、FastGPT（轻量检索）、Cherry Studio（基础对话）

**2、内存与存储门槛**

- 低门槛（≤16GB RAM）：FastGPT、Cherry Studio
- 高门槛（≥32GB RAM）：RAGFlow（ES数据库缓存）、AnythingLLM（向量库+模型）

**3、部署复杂度**

- 简易部署：Cherry Studio（桌面一键安装）、FastGPT（Docker单命令）
- 复杂部署：RAGFlow（多容器协调）、Dify（Kubernetes集群）

#### 2.2.4 典型场景与选型建议

**1. 个人知识管理（轻量级）**

- 需求：快速验证、低预算（开发成本 <= 1周）
- 推荐工具：Cherry Studio /  FastGPT
- 理由：
    - Cherry Studio 支持多模型对话（如 DeepSeek + Ollama），适合整合笔记/文献；
    - FastGPT 快速构建问答库，48 小时内可上线。

**2. 企业级文档解析（高精度需求）**

- 需求：高精度文档分析
- 推荐工具：RAGFlow /  Dify
- 理由：
- 
    - RAGFlow 处理扫描合同/医疗表格，准确率提升 40%；
        - Dify 串联审核流程 + 多模型路由，适合合规报告生成。

**3. 隐私敏感型场景（如法律/金融）**

- 需求：完全私有化、开箱即用
- 推荐工具：AnythingLLM
- 理由：
    - 工作区隔离 + 权限管控，确保部门数据独立；
    - 支持本地向量库（ChromaDB），无需 API 外联。

## 3、Cherry-Studio搭建个人知识库

> 后续我们会重点拿Coze和Dify讲工作流和智能体，所以知识库这里，我们选另外两个非常不错的平台：Cherry-Studio 和腾讯出品的ima
> 

![d6b551ab92f97236d04e70f5d387cde0344121df1e97a58294f7095f65091e64.webp](../../attachments/0aa5edeb-37e2-4046-b509-cb8423724111/d6b551ab92f97236d04e70f5d387cde0344121df1e97a58294.webp)

### 3.1 Cherry-Studio特点

**小白友好**：Cherry Studio 致力于降低技术门槛，零基础用户也能快速上手，让用户专注于工作、学习或者创作。

**一问多答**：支持同一问题通过多个模型同时生成回复，方便用户对比不同模型的表现

![7e2eb66b101367a75e2e15ddf6081e1e990f4b55d943cc755ff5d66290348189.webp](../../attachments/cfcd481f-464c-4a8b-81be-95850f05e778/7e2eb66b101367a75e2e15ddf6081e1e990f4b55d943cc755f.webp)

**高度自定义参数**：除了基础参数调整外，还支持用户填写自定义参数，满足个性化需求。

![c15bc1d63ded07c572d8f050a5c80aa387b5bbac439f35b57adb767d9e8f1d15.webp](../../attachments/c6fe2502-5860-4654-b093-77c8fe7d15c9/c15bc1d63ded07c572d8f050a5c80aa387b5bbac439f35b57a.webp)

**助手市场**：内置千余个行业专用助手，涵盖翻译、编程、写作等领域，同时支持用户自定义助手。

![3e0d57ee54b9df996cfac106eab274121db27a64b4f623515072608aab2785a1.webp](../../attachments/6628a0b1-5d0c-4fcd-ae7b-9c8f330c36da/3e0d57ee54b9df996cfac106eab274121db27a64b4f6235150.webp)

**服务商模型聚合**：支持 OpenAI、Gemini、Anthropic、Azure 等规范的三方服务商接入，兼容性强。

![2d8fa3da52b6a4fe88d15789620da78caa08ff58e3ff7e3ab09855e7b77df331.webp](../../attachments/44aedec2-f63f-4b7c-80c2-aee27821c6b5/2d8fa3da52b6a4fe88d15789620da78caa08ff58e3ff7e3ab0.webp)

**数据安全**：支持全本地场景使用，结合本地大模型，避免数据泄漏风险。

![45372c930fff1d20b0fbfd9e700f3d27bf6aebfca0d6774ca66e3f70c9bac238.webp](../../attachments/a9f999e4-14f9-453d-84e7-df86ef475c55/45372c930fff1d20b0fbfd9e700f3d27bf6aebfca0d6774ca6.webp)

### 3.2 LLM的使用

#### 步骤1：下载与安装客户端工具

Cherry Studio官网：[https://cherry-ai.com/](https://cherry-ai.com/)

![2159aae75cd0b70156f7149d3dd475cb816b82e23300e824509bf6aaa27ce6c8.webp](../../attachments/758028d0-7884-49c1-91c6-f6fa5a87dcc8/2159aae75cd0b70156f7149d3dd475cb816b82e23300e82450.webp)

![256f8592579ad58103d5d2e579aa5b065574f266eb0a0f4f407ae2da4a42eebd.webp](../../attachments/a301d761-1cd6-41e5-b5bd-3be424297dc0/256f8592579ad58103d5d2e579aa5b065574f266eb0a0f4f40.webp)

安装过程：傻瓜式安装，这里省略。

#### 步骤2：硅基流动注册账号

这里的大模型，以硅基流动平台为例说明。

网址：[https://siliconflow.cn/zh-cn/models](https://siliconflow.cn/zh-cn/models)

![1076c8069238509717191c26b3501e866acbc3dfd43ab6be72fe003a5165dbcd.webp](../../attachments/0a995fee-fbc3-4514-a619-63c601d6fc62/1076c8069238509717191c26b3501e866acbc3dfd43ab6be72.webp)

用手机号注册即可，新注册的账号有免费的token可以使用。

#### 步骤3：创建API密钥

![d412802ed5660204bfe4f14913946ba1e78425b2e339b153a0e292c691d361f1.webp](../../attachments/1e47e1b8-b59f-4328-8902-9febea10b39c/d412802ed5660204bfe4f14913946ba1e78425b2e339b153a0.webp)

#### 步骤4：复制API密钥

![482c51634bd8cd748b3d408326d8d51fc30ec5354852940b2ca427812efb53e5.webp](../../attachments/d3e7fbdb-5de4-4610-b1c1-38712eaebd85/482c51634bd8cd748b3d408326d8d51fc30ec5354852940b2c.webp)

#### 步骤5：配置API密钥

![322ca6f84248eb087382070d0dd39c62330831313fc90de1393af192a5f821ab.webp](../../attachments/6c73e65b-20a1-4c04-8bf6-a479131fe0d4/322ca6f84248eb087382070d0dd39c62330831313fc90de139.webp)

![47da04baa082e808fbde02a20ec72dc248dbace005dc012239454c7d949d12cb.webp](../../attachments/6d030072-5695-41a3-8ce1-6d6d90329483/47da04baa082e808fbde02a20ec72dc248dbace005dc012239.webp)

#### 步骤6：选择大语言模型

![41fb6731c22d22cc67fdd723a779bd01b24256d940caf8638253023224e46c7f.webp](../../attachments/2e76acaa-97c5-4a30-b590-db939d30ce06/41fb6731c22d22cc67fdd723a779bd01b24256d940caf86382.webp)

![29f03a658fcd56af6ff34dbee9aea244d0cd08032145eae529e1963d16d9354b.webp](../../attachments/0ea9468e-90e6-412a-9c97-e8b4e4101ffb/29f03a658fcd56af6ff34dbee9aea244d0cd08032145eae529.webp)

### 3.3 知识库的使用

#### 步骤1：添加嵌入模型

根据下图确认名称：

![ba8629fc4085f4db5ac5e641f46f71481b782daf67516495a7bc08c0572b738d.webp](../../attachments/1a942e6c-a10e-4d6c-9a50-34e33410f1ea/ba8629fc4085f4db5ac5e641f46f71481b782daf67516495a7.webp)

回到Cherry Studio添加：

![2ff6254151eb1ab5dfd4f2912a6d575fd7060cc2929ef038af4d35024a180e65.webp](../../attachments/d4d31911-c933-4cb4-b7aa-c731365e30fa/2ff6254151eb1ab5dfd4f2912a6d575fd7060cc2929ef038af.webp)

#### 步骤2：创建知识库

![fce177cf5165384225179de27808452cc39fc96e66b7799301ce84bc93f4dd66.webp](../../attachments/aa37e5f7-c857-4c79-a395-c32d2c16e139/fce177cf5165384225179de27808452cc39fc96e66b7799301.webp)

上面的pro版本的搜索精度更高，但收费。

提供知识库内容：

![9a459d8b0ba010413fb63bbfa7d125d12866e6880987aed86b73fb5aa72820c5.webp](../../attachments/5bef57c9-3af2-4a2a-84fb-fe653ede0ff1/9a459d8b0ba010413fb63bbfa7d125d12866e6880987aed86b.webp)

这里支持不同格式文件、文件夹、网页地址、大段文本内容等方式添加到知识库。

> 注意：上传的文件中如果有手写内容，或者表格或复杂的数据公式，那解析的效果就会较差。
> 

#### 步骤3：支持直接检索

检索：

![f21f4aff492753beba89e84f30154294ed1e11f8b45338e4cea5cf43c5f122cb.webp](../../attachments/60ed384b-f488-4240-85ec-af055da046db/f21f4aff492753beba89e84f30154294ed1e11f8b45338e4ce.webp)

此时的检索，基于RAG（检索增强生成）技术，在数据库中去搜索相应的答案。这里还包括占比得分。

#### 步骤4：基于知识库生成

![cca806e0c500249a8383f7c75a4bc9176a3ea0ca92995764f9601301a734b174.webp](../../attachments/f047e95c-01a6-4c55-a0b7-1d223d72f8c1/cca806e0c500249a8383f7c75a4bc9176a3ea0ca92995764f9.webp)

选中后，提问：

![8b84e3284d77894a41a84a2dd2b37857a0f484bb0f1a245fcae9a7a760e3ca55.webp](../../attachments/ee56632b-5ca9-4d67-8b9c-337a920e1f6b/8b84e3284d77894a41a84a2dd2b37857a0f484bb0f1a245fca.webp)

![2db3e730fa74eb67757f14d948f39f2af09b2ab83a7f2041fb74bccf4e56ef6c.webp](../../attachments/1b4395be-54bf-48b9-93a3-2f69d8abfcf4/2db3e730fa74eb67757f14d948f39f2af09b2ab83a7f2041fb.webp)

#### 补充：增强文档解析能力

如果上传的文件中如果有手写内容，或者表格或复杂的数据公式，那解析的效果就会较差。这里可以提前将文件进行解析处理，然后再上传到个人知识库。

使用工具：Doc2X

网址：[https://doc2x.noedgeai.com/](https://doc2x.noedgeai.com/)

![fee9980f9fd38357a247c2b6f982606e6146c015e4046851df3f699617ad01b1.webp](../../attachments/f9d9a0e4-20b2-45d9-ad72-34d069d18d24/fee9980f9fd38357a247c2b6f982606e6146c015e4046851df.webp)

### 3.4 流程分析

![910b6fa4c6b98adbe3f2212f82ccb08044cfa33cdd062da22510efe2f6edf79e.webp](../../attachments/6bcf244f-3cd3-441b-889b-c750bcf86f53/910b6fa4c6b98adbe3f2212f82ccb08044cfa33cdd062da225.webp)

## 4、ima搭建个人知识库

### 4.1 ima特点

- 支持客户端、小程序、网页等多端同步访问
- 支持腾讯混元大模型、DeepSeek-R1满血版
- 通过微信提问，模型基于知识库生成答案

### 4.2 搭建知识库过程

#### 步骤1：下载-安装

网址：[https://ima.qq.com/](https://ima.qq.com/)

![fe93150d3a37f9c9c23694a1f568eb05541faadeeaeb281731983270a0c239f7.webp](../../attachments/38a9da40-ad7e-4690-b7c2-d30102d5e782/fe93150d3a37f9c9c23694a1f568eb05541faadeeaeb281731.webp)

![93e810aa1c093bfe305cde7b3d0ec9028cef523ec0634667243fe9cc94fc6080.webp](../../attachments/ff6dcfea-8aec-473b-966c-bfaaed8a2ba2/93e810aa1c093bfe305cde7b3d0ec9028cef523ec063466724.webp)

安装好以后，登录一下即可：

![e2b8bcdd65fea912d94b216fd19cd379ea514fbfba6841e1678aee5ba29d1ea5.webp](../../attachments/575774fa-876f-42ae-8b0b-78e21768c3a3/e2b8bcdd65fea912d94b216fd19cd379ea514fbfba6841e167.webp)

#### 步骤2：新建知识库

![0874609f4cfc589687774873b0ab589832c4746d9e58d5323052a96625df875b.webp](../../attachments/bfd89268-6c60-488b-b9b5-7c490686dbc9/0874609f4cfc589687774873b0ab589832c4746d9e58d53230.webp)

![a65746ec7fd3a101fc7579d9362b3a63d7faa5423823f617ebb86a9e784f5078.webp](../../attachments/8af11e12-de60-4ca8-b33c-c940ee040599/a65746ec7fd3a101fc7579d9362b3a63d7faa5423823f617eb.webp)

#### 步骤3：导入本地文件

![9baae8e3e7c2b0ae8e443b7ec70cad36f512dbb2a6bb2c4c39315296a041e855.webp](../../attachments/5cf31294-ba02-42ba-88f9-bf12d39fcc01/9baae8e3e7c2b0ae8e443b7ec70cad36f512dbb2a6bb2c4c39.webp)

![5741185f349d49fe1c11a18a52fba435769890bb0f5f0f32653e5ab1fef97e7c.webp](../../attachments/3b864cd1-5965-47b3-b26e-95af6fe66cd3/5741185f349d49fe1c11a18a52fba435769890bb0f5f0f3265.webp)

![0a0c66340cf1733ca642ff0a1ebe99eb1c99a0bf59f482ec65849b28ef0efea0.webp](../../attachments/0e6cb551-0c05-4232-af26-93944d612e54/0a0c66340cf1733ca642ff0a1ebe99eb1c99a0bf59f482ec65.webp)

#### 步骤4：基于知识库"生成"

![3bc050efe20295bcf1fa4a5d478fc1cb60988623c52a799fe6e3cbf72ee98475.webp](../../attachments/832cae88-07d8-4f30-8746-84fa7bfc76b6/3bc050efe20295bcf1fa4a5d478fc1cb60988623c52a799fe6.webp)

![7370fae50542dc5f27c572c7eb62ce44b39ab2e72a9ef3f71828b0d74f89fc05.webp](../../attachments/980c25b5-6c2a-451d-b135-1a4f3dec0d45/7370fae50542dc5f27c572c7eb62ce44b39ab2e72a9ef3f718.webp)

### 4.3 组合互联网网页构成知识库

步骤1：我们可以在微信公众号搜索相关主题的公众号文章，并将他们加入到ima。

步骤2：在ima中新建个人知识库，将相关文章加入到此知识库

![5e8fcc75d36087f5cc6e3cb76ef081678a945fcc141f109262d2dbcb59bb3897.webp](../../attachments/f2e0a6be-8a73-46c0-bc45-42486bad85f2/5e8fcc75d36087f5cc6e3cb76ef081678a945fcc141f109262.webp)

![6ec89b7fd8f46a86c4824e152ca148b75e329f9cde5de2f828e8f098b0c0282b.webp](../../attachments/cf834c67-352d-4e5a-8960-3594f4bb6b0e/6ec89b7fd8f46a86c4824e152ca148b75e329f9cde5de2f828.webp)

![8efdb0fcb284231612621b6ae8d7f19663959b88409044d393bd9844c39dad75.webp](../../attachments/bd2b6cd3-8415-4b19-9dd4-bd46a6e0b0ed/8efdb0fcb284231612621b6ae8d7f19663959b88409044d393.webp)

步骤3：在文章导入完成以后，可以生成自己的知识库，进而结合大模型进行搜索

![b4b2dd12ed8bd2da175cef173e0f0af8a8a2f02696a8b4bdeb207d306a1fa499.webp](../../attachments/45ab4320-9620-4a25-9b4d-45184717eb34/b4b2dd12ed8bd2da175cef173e0f0af8a8a2f02696a8b4bdeb.webp)

![d40836adbb4ec442c45af4857ad0b6186e0ef8aa937ed88a6aed2dd767f1b99a.webp](../../attachments/6f96a1f0-19c3-44eb-8e21-5acc44ba1ad6/d40836adbb4ec442c45af4857ad0b6186e0ef8aa937ed88a6a.webp)

### 4.4 添加第三方知识库

在pc端查看：

![ad954fd4b3989af6de49a448addeb3260a4a52b0d7d9f0314d8962173e63302c.webp](../../attachments/66373462-2a97-478b-a84f-5246bddd41f6/ad954fd4b3989af6de49a448addeb3260a4a52b0d7d9f0314d.webp)

![920c410ca039b52f72455a57d557b5bc4bf5e5c02a747efccb7df4bf6be2b690.webp](../../attachments/0b7be0ba-4875-4b5a-8767-74744251abac/920c410ca039b52f72455a57d557b5bc4bf5e5c02a747efccb.webp)

手机端公众号：

![67b0aabe8a518a0a9565a00d4cdf5d7b866a787b724aba494db50304f86ba846.webp](../../attachments/664c1b82-ec95-436d-9edc-173a3a64f631/67b0aabe8a518a0a9565a00d4cdf5d7b866a787b724aba494d.webp)

![85a72b64005b1e76cb9e53f34ed374922477be3712ad6ba9784925f4d74ef14e.webp](../../attachments/d19c17c9-7c2a-4fa9-80bd-11ce6620004d/85a72b64005b1e76cb9e53f34ed374922477be3712ad6ba978.webp)

> 添加到相关知识库之后，不管在手机端还是同账号的PC端，都可以查看。
> 

## 5、使用Dify搭建知识库

### 5.1 Dify介绍

Dify（DefineModify）是一个开源的大语言模型(LLM)应用开发平台，由`苏州语灵人工智能`推出。

Dify 为 AI Agent 提供了50多种内置工具，如谷歌搜索、DALL·E、Stable Diffusion 和 WolframAlpha 等。

官网：[https://dify.ai/zh](https://dify.ai/zh)

说明：[https://github.com/langgenius/dify/blob/main/README_CN.md](https://github.com/langgenius/dify/blob/main/README_CN.md)

### 5.2 源数据格式

通过使用Dify，可以方便快捷地构建私有知识库。可以将知识库放在工作流中，协同多种工具一起使用。而且Dify提供的知识库功能有着简洁的可视化界面，可以很方便地进行管理，适用于个人和团队。

目前Dify 支持多种源数据格式，包括： 

- 长文本内容：TXT、Markdown、DOCX、HTML、JSON、 PDF
- 结构化数据：CSV、Excel

**注：私有知识库要达到良好的效果，必须与embedding模型和reranker模型相结合，请在xinterface中启用相关模型并引入Dify。**

### 5.3 构建私有知识库

**步骤1：首先创建一个新的知识库**

![72972d9dc734c0c624f7f326d6ed26e41849acb8131fcc3b5fad8bf4e141f416.webp](../../attachments/424b4c68-1fc7-49a9-9f64-8af915505b0a/72972d9dc734c0c624f7f326d6ed26e41849acb8131fcc3b5f.webp)

**步骤2：上传知识库文件**

这里准备的是一部刑法的txt格式文本，用自然段的形式划分了每一条法则

![67b58a93a428cb940bc24622a0138ab0c8634ada8994fadb1fd188f3bf1090c5.webp](../../attachments/5daa9986-e971-47b8-9a07-f8ac01607f82/67b58a93a428cb940bc24622a0138ab0c8634ada8994fadb1f.webp)

**步骤3：分段设置**

大语言模型存在有限的上下文窗口，通常需要将整段文本进行分段处理后，将与用户问题关联度最高的几个段落召回，即分段 top-K 召回模式。此外，在用户问题与文本分段进行语义匹配时，合适的分段大小将有助于匹配关联性最高的文本内容，减少信息噪音。

分段标识符如果是`\n`，则是以换行为一个分段；如果是`\n\n`，则是以一个段落为一个分段。点击`预览块`查看目前块划分的情况。

分段重叠长度一般是分段最大长度的10%-20%。

知识库文档里如果有url、邮箱，还可以把这些过滤掉。

![6f53cafe8b2fdd6e7d08da331f5247ec9d24cbc01c05d182831b6044767500e3.webp](../../attachments/e269d18a-c76f-4cbe-9f2f-e8a832b86528/6f53cafe8b2fdd6e7d08da331f5247ec9d24cbc01c05d18283.webp)

**步骤4：选择索引方式**

这里自动选择高质量。高质量的准确性更高，但是token消耗也会增加。如果使用的是部署到本地的模型，花费就没有影响。

![138c0bba34ad8d448f52d9b224e34fead6a5e7c0ae6e7ec8b8c0c02f3c55a25d.webp](../../attachments/f612c922-4f56-4735-835d-146839be2d79/138c0bba34ad8d448f52d9b224e34fead6a5e7c0ae6e7ec8b8.webp)

还有Q&A方式。 如果文档是问答方式，那选择这种方式是最契合的。

**步骤5：检索设置**

在这里可以选择Embedding模型和Rerank模型，也可以设置Top K，也就是选出最相似的前n条。选择Score阈值，即筛选文本的相似度阈值。

![5c894795710b959c50602a0b1804a8ba4ff10218cef626f125d05c64a18054e3.webp](../../attachments/2ec2bc73-0d59-4c0d-a08b-0d522c4e2fcc/5c894795710b959c50602a0b1804a8ba4ff10218cef626f125.webp)

混合检索：既包括向量检索（涉及rerank检索的大模型），也包含全文检索。

设置完成后，保存并处理即可。

![d8d95608fc6c474788bdb34125de851b61de54a3a6c78f8989a305d3d9b8fa48.webp](../../attachments/3284ffcb-9fa1-4760-9a81-50cad91e6d7c/d8d95608fc6c474788bdb34125de851b61de54a3a6c78f8989.webp)

### 5.4 测试

接下来我们进行测试使用。创建一个聊天助手，将提示词写为

```
你是一个法律小助手，请只根据知识库中的信息，简要回答用户提问的案件触犯了哪些法律
```

知识库选择刚才添加的刑法.txt，然后可以开始提问。

可以观察到，聊天助手会自动引用知识库中的内容进行回答。

![d014db023659b6fd252304aef36aab65679cdb972ef34e8110b9a1dec687b874.webp](../../attachments/f3a08877-fc12-4cde-899e-c35d360b7bcf/d014db023659b6fd252304aef36aab65679cdb972ef34e8110.webp)