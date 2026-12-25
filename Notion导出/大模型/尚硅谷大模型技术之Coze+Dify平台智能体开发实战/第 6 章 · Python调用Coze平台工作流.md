# 第 6 章 · Python调用Coze平台工作流

> [!note] 🎯 **本章导读**：Coze 工作流 API 发布、调试、Python（cozepy）调用。

## 1. 发布API

Coze的API功能需要通过应用发布功能启用。

![8fdb6994e249f09298cabbae0d707be3b14f5895d1790fa04328babf4f6458a5.webp](../../attachments/f4567dd7-47ae-48c0-bf0a-b637f4ae4391/8fdb6994e249f09298cabbae0d707be3b14f5895d1790fa043.webp)

## 2. 调试

### 2.1 入口

发布成功后在工作流画布页面可以看到API调试入口

![670a9724349db0223d889fe4bc44a1b995bbf5108d89606f0493eea8081b6042.webp](../../attachments/a80de908-d0a1-4bf1-8d2f-4cef746653b5/670a9724349db0223d889fe4bc44a1b995bbf5108d89606f04.webp)

### 2.2 查看工作流ID和应用ID

通过上述入口进入API playground，选择右侧的Shell请求

可以看到工作流ID：workflow_id

应用ID：app_id

![4ee7439c6237b69fb3962f31824ce022134bba5765f63fde1023f5603db8ecc9.webp](../../attachments/9d1408a7-c932-456e-828e-ab3e48599616/4ee7439c6237b69fb3962f31824ce022134bba5765f63fde10.webp)

### 2.3 授权API key

左侧窗口下滑，可以看到token，这就是API Key，点击授权

![26f79da8d0795ac96e43575087a60027f62e2244866354d4579198e783ab0933.webp](../../attachments/92fe7476-8775-41ae-856c-537ad8993736/26f79da8d0795ac96e43575087a60027f62e2244866354d457.webp)

点击“授权”后自动生成并填充 API Key

![9d15f870c89c26bd44976571ae2d5f1a8c61372f3b2c1c23b5a6d3b27f83fc27.webp](../../attachments/99f863d8-df09-4b61-a765-e195bd7f09ea/9d15f870c89c26bd44976571ae2d5f1a8c61372f3b2c1c23b5.webp)

右侧的Shell命令窗口同步更新

### 2.4 添加参数

parameters属性下的JSON用于向工作流传递参数。

该JSON对象的每个属性对应一个工作流的输入变量

![4d0639ee9e619f59fa61bbbdf4432701ea6ef997f2f500c0fed3da8b910ab833.webp](../../attachments/e5f54166-c070-4bcb-9a91-7457991273a7/4d0639ee9e619f59fa61bbbdf4432701ea6ef997f2f500c0fe.webp)

### 2.5 运行

可以直接点击Shell命令窗口右上角的“运行”按钮

![e03b384ff417c3719cdea2e973cc3776a5268fa03937ec08748aa162e3418961.webp](../../attachments/ad86dc1f-8688-4a64-b31f-c89d54b5a294/e03b384ff417c3719cdea2e973cc3776a5268fa03937ec0874.webp)

### 2.6 完整命令

```bash
curl -X POST 'https://api.coze.cn/v1/workflow/stream_run' \
-H "Authorization: Bearer {api_key}" \
-H "Content-Type: application/json" \
-d '{
  "workflow_id": "{workflow_id}",
  "app_id": "{app_id}",
  "parameters": {
    "link": "https://www.bilibili.com/video/BV1H48CzUEhj/?spm_id_from=333.337.search-card.all.click&vd_source=88c7b17e5559e5e21cf45e7e873d1459" #希望复刻的视频链接
  }
}'
```

### 2.7 运行结果

![5a0913f74c07e3027f1b54690b90a6a68baf2122f379fd5b30ff8d1321a3e9de.webp](../../attachments/81d719fb-581a-4c02-8069-5e9edaf24bd4/5a0913f74c07e3027f1b54690b90a6a68baf2122f379fd5b30.webp)

右下角可以看到运行结果

200表示通信正常

PING是用于维持通信连接的心跳响应

Message是携带数据的响应

![25aca65d39f328337e7a02d08a9e5055d00022fbbb8f00715949dc95a1da0ba8.webp](../../attachments/0c9a43a6-9160-4463-949c-005f68ecc838/25aca65d39f328337e7a02d08a9e5055d00022fbbb8f007159.webp)

此处的content是工作流的输出。

Done是最后一个响应，表示工作流执行完毕，在Message响应之后。

![2cc4e5bec1b75a5a31784b2fa0ef79ec14e1bbfa94bcc0c39fdf9b28a654cf42.webp](../../attachments/d5947e51-4f37-4835-8a04-56b4d8bd8463/2cc4e5bec1b75a5a31784b2fa0ef79ec14e1bbfa94bcc0c39f.webp)

## 3.通过python代码调用工作流

### 3.1 官方提供了调用API的Python代码

![0069acceaf9a30fa5840a6767690d9536745316d516994d99ad0853b0f1fc3e6.webp](../../attachments/7c834d83-56b8-411a-a1ff-af91bcfa861a/0069acceaf9a30fa5840a6767690d9536745316d516994d99a.webp)

### 3.2 源码如下

```python
"""
This example describes how to use the workflow interface to stream chat.
"""

import os
# Our official coze sdk for Python [cozepy](https://github.com/coze-dev/coze-py)
from cozepy import COZE_CN_BASE_URL

# Get an access_token through personal access token or oauth.
coze_api_token = '{API_KEY}'
# The default access is api.coze.com, but if you need to access api.coze.cn,
# please use base_url to configure the api endpoint to access
coze_api_base = COZE_CN_BASE_URL

from cozepy import Coze, TokenAuth, Stream, WorkflowEvent, WorkflowEventType  # noqa

# Init the Coze client through the access_token.
coze = Coze(auth=TokenAuth(token=coze_api_token), base_url=coze_api_base)

# Create a workflow instance in Coze, copy the last number from the web link as the workflow's ID.
workflow_id = '{WORKFLOW_ID}'

# The stream interface will return an iterator of WorkflowEvent. Developers should iterate
# through this iterator to obtain WorkflowEvent and handle them separately according to
# the type of WorkflowEvent.
def handle_workflow_iterator(stream: Stream[WorkflowEvent]):
    for event in stream:
        if event.event == WorkflowEventType.MESSAGE:
            print("got message", event.message)
        elif event.event == WorkflowEventType.ERROR:
            print("got error", event.error)
        elif event.event == WorkflowEventType.INTERRUPT:
            handle_workflow_iterator(
                coze.workflows.runs.resume(
                    workflow_id=workflow_id,
                    event_id=event.interrupt.interrupt_data.event_id,
                    resume_data="hey",
                    interrupt_type=event.interrupt.interrupt_data.type,
                )
            )

handle_workflow_iterator(
    coze.workflows.runs.stream(
        workflow_id=workflow_id
    )
)
```

将源码粘贴到PyCharm。

### 3.3 在本地PyCharm中运行需要安装cozepy

```bash
pip install cozepy
```

代码粘贴后，运行，报错：

![a44a6fd6cac41ead9accccbadd6780e9a0310a1fbb30e0bf47e1106d1d03ccc5.webp](../../attachments/2b0cfd47-ecbd-46ba-b671-b3172c435478/a44a6fd6cac41ead9accccbadd6780e9a0310a1fbb30e0bf47.webp)

需要补充代码：

![2453167d0434d77ee524c5c3d4d0aed14bc2ab5a99093faf09535ebc5c6d140c.webp](../../attachments/8b03b889-1ceb-4a14-aa27-8060448b5346/2453167d0434d77ee524c5c3d4d0aed14bc2ab5a99093faf09.webp)

说明：在coze平台考虑过来的代码基础上，添加参数parameters：

```python
handle_workflow_iterator(
    coze.workflows.runs.stream(
        workflow_id=workflow_id,
        parameters={
            "link": "https://www.bilibili.com/video/BV1S2421P788/?share_source=copy_web&vd_source=8d04b2c1b7fd20888b03c20e99f26dc0"   # 替换成实际需要的链接
        }
    )
)
```

### 3.4 最终代码

```python
"""
This example describes how to use the workflow interface to stream chat.
"""

import os
# Our official coze sdk for Python [cozepy](https://github.com/coze-dev/coze-py)
from cozepy import COZE_CN_BASE_URL

# Get an access_token through personal access token or oauth.
coze_api_token = 'cztei_hXYOqnustyYyhrSuGFl4tgcxJ9E2KjYLPnHvcEcoWRwWvujWU0sPqka8xyQ1wsCyi'
# The default access is api.coze.com, but if you need to access api.coze.cn,
# please use base_url to configure the api endpoint to access
coze_api_base = COZE_CN_BASE_URL

from cozepy import Coze, TokenAuth, Stream, WorkflowEvent, WorkflowEventType  # noqa

# Init the Coze client through the access_token.
coze = Coze(auth=TokenAuth(token=coze_api_token), base_url=coze_api_base)

# Create a workflow instance in Coze, copy the last number from the web link as the workflow's ID.
workflow_id = '7537267958432858127'

# The stream interface will return an iterator of WorkflowEvent. Developers should iterate
# through this iterator to obtain WorkflowEvent and handle them separately according to
# the type of WorkflowEvent.
def handle_workflow_iterator(stream: Stream[WorkflowEvent]):
    for event in stream:
        if event.event == WorkflowEventType.MESSAGE:
            print("got message", event.message)
        elif event.event == WorkflowEventType.ERROR:
            print("got error", event.error)
        elif event.event == WorkflowEventType.INTERRUPT:
            handle_workflow_iterator(
                coze.workflows.runs.resume(
                    workflow_id=workflow_id,
                    event_id=event.interrupt.interrupt_data.event_id,
                    resume_data="hey",
                    interrupt_type=event.interrupt.interrupt_data.type,
                )
            )

handle_workflow_iterator(
    coze.workflows.runs.stream(
        workflow_id=workflow_id,
        parameters={
            "link": "https://www.bilibili.com/video/BV1S2421P788/?share_source=copy_web&vd_source=8d04b2c1b7fd20888b03c20e99f26dc0"   # 替换成实际需要的链接
        }
    )
)
```

### 3.5 运行

运行结果如下：

![e3c5df1fa0030a4fc44881fa4be0791e999f35f797df324dd107f98bd921a272.webp](../../attachments/29c4241f-4f67-4a60-8e26-bf2b5a8e5fbe/e3c5df1fa0030a4fc44881fa4be0791e999f35f797df324dd1.webp)

## 4.通过平台运行

![e49360efaf89d61be0c705934d9b37b1fa945676f8bc9774d3570bb89ed0786c.webp](../../attachments/40e09008-ef36-45b0-bd06-7001168dcf5b/e49360efaf89d61be0c705934d9b37b1fa945676f8bc9774d3.webp)