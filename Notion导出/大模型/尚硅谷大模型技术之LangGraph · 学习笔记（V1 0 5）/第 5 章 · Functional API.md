# 第 5 章 · Functional API

> [!note]
> 🎯 **本章导读**：本章讲解 Functional API：@entrypoint/@task、并行执行、调用 Graph/其他入口点、流式传输、重试、缓存、人机协同、短期/长期记忆与常见陷阱。

## 5.1 Functional API简介

### 5.1.1 核心概念

LangGraph 函数式 API 能在对现有代码改动极小的情况下，为应用添加持久性、内存、人机协作和流式传输等关键特性。它无需将代码重构为显式管道或 DAG，可利用if语句、for循环等标准语言原语定义工作流，提供极简抽象用于构建含状态管理和流处理的工作流。

其与 Graph API（图 API）的关键区别如下：

| 对比维度 | 函数式 API | Graph API |
| --- | --- | --- |
| 控制流 | 用标准 Python 结构定义，无需考虑图结构，代码量更少 | 需以图范式定义工作流 |
| 短期内存 | 无需显式状态管理，状态作用于函数内，不跨函数共享 | 需声明 State，可能需定义 reducers 管理状态更新 |
| 检查点 | 任务执行结果保存到现有检查点（与入口点关联） | 每超步生成新检查点 |
| 可视化 | 运行时动态生成图，不支持可视化 | 易将工作流可视化为图，便于调试、理解和分享 |

两者共享相同底层运行时，可在同一应用中一起使用。

### 5.1.2 关键构建块

#### 5.1.2.1 @entrypoint（入口点）

#### 1）定义

用@entrypoint装饰器标记函数作为工作流起点，该函数需接受单个位置参数（若需传递多份数据，可将第一个参数设为字典类型）。装饰后生成Pregel实例，用于管理工作流执行（如处理流式传输、恢复和检查点）。通常需向装饰器传递检查点（checkpointer）以实现持久性和人机协作等功能，示例如下：

```python
checkpointer = InMemorySaver()
@entrypoint(checkpointer = checkpointer)
def workflow(topic:str)->dict:
    pass
```

#### 2）可注入参数

声明入口点时，可请求自动注入运行时的额外参数，需指定正确名称和类型注解，参数说明如下：

| 参数 | 描述 |
| --- | --- |
| previous | 访问与给定线程的上一个检查点相关的状态，用于短期记忆 |
| store | BaseStore实例，用于长期内存 |
| writer | 在 Async Python < 3.11 中使用，用于访问 StreamWriter |
| config | 用于访问运行时配置RunnableConfig |

示例：

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langchain_core.runnables import RunnableConfig
from langgraph.types import StreamWriter
from langgraph.store.base import BaseStore
from typing import Any
from langgraph.func import entrypoint,task
import time
@task
def write_essay(topic:str)->str:
    time.sleep(2)
    return f'An essay about topic:{topic}'

checkpointer = InMemorySaver()
store = InMemoryStore()
@entrypoint(checkpointer=InMemorySaver(),store=store)
def workflow(topic:str,*,previous:Any,store:BaseStore,writer:StreamWriter,config:RunnableConfig)->dict:
    print('previous打印结果为：',previous)
    print('store打印结果为：',store)
    print('writer打印结果为：',writer)
    print('config打印结果为：',config)
    essay = write_essay("cat")
    print('当前essay的类型为：',type(essay))
    print("获取结果")
    essay = essay.result()
    return {
        'essay':essay,
    }
```

#### 3）执行与恢复

entrypoint生成的Pregel对象可通过invoke（同步等待结果）、ainvoke（异步等待结果）、stream（同步流式传输）、astream（异步流式传输）方法执行。

在entrypoint装饰的函数当中，如果存在interrupt调用，那么和graphAPI一样，程序执行会在此处中断暂停，等待通过Command进行恢复。

代码示例如下：

```python
import uuid
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langchain_core.runnables import RunnableConfig
from langgraph.types import StreamWriter,interrupt
from langgraph.store.base import BaseStore
from typing import Any
from langgraph.func import entrypoint,task
import time
@task
def write_essay(topic:str)->str:
    time.sleep(2)
    return f'An essay about topic:{topic}'

checkpointer = InMemorySaver()
store = InMemoryStore()
@entrypoint(checkpointer=InMemorySaver(),store=store)
def workflow(topic:str)->dict:
    essay = write_essay(topic).result()

    is_approved = interrupt(
        {
            'essay':essay,
            'action':"Please approve/reject the essay"
        }
    )
    return {
        'essay':essay,
        'is_approved':is_approved
    }

import uuid
thread_id = str(uuid.uuid4())
config = {"configurable":{"thread_id":thread_id}}
res =  workflow.invoke("cat",config=config)
print('当前res为：',res)

from langgraph.types import Command
human_review = True
resumed_result = workflow.invoke(Command(resume=human_review),config=config)
print('恢复后结果为：',resumed_result)
```

#### 4）短期记忆与 entrypoint.final

**短期记忆**：entrypoint在定义时用检查点时，会在同一线程 ID 的连续调用间存储信息，可通过previous参数访问上一次调用的状态，默认previous参数为上一次调用的返回值，示例：

```python
from langgraph.checkpoint.memory import InMemorySaver
from typing import Any
checkpointer = InMemorySaver()
@entrypoint(checkpointer=checkpointer)
def my_workflow(number: int, *, previous: Any = None) -> int:
    previous = previous or 0
    return number + previous

config = {
    "configurable": {
        "thread_id": "some_thread_id"
    }
}

print(my_workflow.invoke(1, config))  # 1 首次调用时，previous为空，因此此处结果为空
print(my_workflow.invoke(2, config))  # 3 第二次调用时，previous参数会被赋值为上一次调用的结果1，因此此处返回的结果是3
```

**entrypoint.final**：从入口点返回的特殊原语，可将检查点中保存的值与入口点返回值解耦，类型注解为entrypoint.final[return_type, save_type]，第一个值是入口点返回值，第二个值是要保存在检查点中的值，示例：

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint
from typing import Any
checkpointer = InMemorySaver()
@entrypoint(checkpointer=checkpointer)
def my_workflow(number: int, *, previous: Any = None) -> entrypoint.final[int, int]:
    previous = previous or 0
    # 将上次调用结果返回给调用方，将 2*number 存储到检查点中，并且在下次调用时，用作previous的值
    return entrypoint.final(value=previous, save=2 * number)

config = {
    "configurable": {
        "thread_id": "1"
    }
}

print(my_workflow.invoke(3, config))  # 0 首次调用时,previous为空
print(my_workflow.invoke(1, config))  # 6 第二次调用，previous为2*3=6，因此本次返回6
```

#### 5.1.2.2 @task（任务）

#### 1）定义

用@task装饰器包装普通 Python 函数，定义独立的工作单元（如 API 调用、数据处理步骤），示例：

```python
@task
def slow_computation(params:list):
    import time
    print('开始执行slow_computation')
    time.sleep(5) # 此处模拟费时操作
    print("slow_computation执行结束")
    return sum(params)
```

#### 2）执行

task装饰的函数任务只能从entrypoint内部、其他任务或状态图节点中调用，不能从主应用代码直接调用。调用task时，不会阻塞task内部代码继续往下执行，而是会立即返回future对象（future，用于后续获取结果），可通过result()（同步等待）或await（异步等待）获取结果。

完整示例如下：

```python
from langgraph.func import entrypoint,task
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt,Command
checkpointer = InMemorySaver()
@task
def slow_computation(params:list):
    import time
    print('开始执行slow_computation')
    time.sleep(5) # 此处模拟费时操作
    print("slow_computation执行结束")
    return sum(params)

@entrypoint(checkpointer=checkpointer)
def my_workflow(params:list):
    print("开始执行my_workflow")
    computation_result = slow_computation(params).result()
    user_input = interrupt(
        "中断，等待用户输入"
    )
    print(f"用户输入：{user_input}")
    print("my_workflow执行结束")
    return computation_result+user_input
config = {"configurable":{"thread_id":1}}
my_workflow.invoke([1,2,3],config=config)
my_workflow.invoke(Command(resume=4),config=config)
```

#### 3）适用场景

**检查点：**需保存长时间运行操作结果到检查点，避免恢复工作流时重新计算。

**人机协作：**构建需人工干预的工作流时，必须用任务封装随机性（如 API 调用），确保工作流能正确恢复。

**并行执行：**对于 I/O 绑定任务，任务支持并行执行，可同时运行多个操作（如调用多个 API），不阻塞流程。

**可观测性：**将操作包装在任务中，可通过 LangSmith 跟踪工作流进度，监控单个操作执行情况。

**可重试工作：**需重试处理失败或不一致情况时，任务可封装和管理重试逻辑。

### 5.1.3 重要特性

#### 5.1.3.1 序列化

为支持检查点和工作流恢复，入口点的输入输出以及任务的输出必须是 JSON 可序列化的，建议使用字典、列表、字符串、数字、布尔值等 Python 原语。若提供非序列化的输入输出，配置检查点的工作流会出现运行时错误。序列化能确保工作流状态（如任务结果、中间值）可靠保存和恢复，对实现人机协作、容错和并行执行至关重要。

#### 5.1.3.2 确定性

为实现人机协作等功能，需将随机性封装在单独的任务内。这样即使任务结果非确定性，工作流暂停（如为人机协作）后恢复，仍会遵循相同步骤序列。LangGraph 会在任务和子图执行时持久化其结果，设计良好的工作流能确保恢复时获取之前计算的结果，无需重新执行，避免重复工作。不同工作流运行可能产生不同结果，但特定运行的恢复应遵循相同记录步骤。

#### 5.1.3.3 幂等性

幂等性确保多次运行同一操作产生相同结果，可防止因失败重新执行步骤时出现重复 API 调用和冗余处理。需将 API 调用放在任务函数中（便于检查点），并设计为幂等的。若任务启动后未成功完成，恢复工作流时任务会重新运行，可使用幂等键或验证现有结果避免重复。

### 5.1.4 示例：写文章并请求人工审核工作流

```python
"""
基于LangGraph 1.0函数式API的示例程序，展示了以下特性：
        1. 使用@task装饰器定义任务节点
           - write_essay: 模拟生成文章的任务
        2. 使用@entrypoint装饰器定义工作流入口
           - 包含中断机制，可以暂停工作流等待外部输入
        3. 中断与恢复机制
           - 使用interrupt()函数暂停工作流并传递数据给外部
           - 使用Command(resume=value)恢复工作流执行
        4. 内存状态保存
           - 使用InMemorySaver()保存工作流状态
示例功能流程：
        1. 启动生成文章任务
        2. 文章生成完成后中断工作流，等待人工审核
        3. 接收人工审核结果
        4. 根据审核结果继续执行并返回最终结果
"""

import time
import uuid

from langgraph.func import entrypoint, task
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

# 模拟写文章的任务节点
@task
def write_essay(topic: str) -> str:
    """根据给定主题写一篇文章"""
    print(f"正在生成关于'{topic}'的文章...")
    time.sleep(1)  # 模拟耗时操作
    essay = f"这是一篇关于'{topic}'的文章内容。文章包括引言、正文和结论等部分。"
    print(f"文章生成完成: {essay}")
    return essay

# 定义工作流入口点
@entrypoint(checkpointer=InMemorySaver())
def workflow(topic: str) -> dict:
    """一个简单的工作流，用于生成文章并请求审核"""
    # 执行写文章任务
    essay = write_essay(topic).result()

    # 中断工作流，等待人工审核
    is_approved = interrupt(
        {
            # 提供给中断的JSON序列化数据
            # 当从工作流中流式传输数据时，这些信息会在客户端显示为中断
            "essay": essay,  # 待审核的文章
            # 可以添加任何我们需要的额外信息
            # 例如，添加一个名为"action"的键并附上说明指令
            "action": "请审核这篇文章，通过输入True或False来表示是否批准",
        }
    )

    # 返回最终结果
    return {
        "essay": essay,  # 生成的文章
        "is_approved": is_approved,  # 来自人工审核的响应
    }

def main():
    """主函数，演示如何运行带有人工中断的工作流"""
    print("=== LangGraph 1.0 函数式API 示例 ===")

    # 生成唯一的线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"工作流线程ID: {thread_id}")

    print("\n--- 第一阶段：开始生成文章 ---")
    # 启动工作流并流式输出结果
    stream_iter = workflow.stream("猫", config)

    try:
        for item in stream_iter:
            print(f"流式输出项: {item}")

            # 检查是否有中断信号
            if "__interrupt__" in item:
                print("\n--- 工作流中断，等待人工审核 ---")
                interrupt_data = item["__interrupt__"][0].value
                print(f"待审核文章: {interrupt_data['essay']}")
                print(f"操作提示: {interrupt_data['action']}")

                # 模拟人工审核过程
                print("\n--- 模拟人工审核 ---")
                # 在实际情况中，这里可能会有一个UI界面让用户进行审核
                # 在此示例中，我们直接使用布尔值作为审核结果
                human_review = True  # 模拟用户批准

                print(f"审核结果: {'批准' if human_review else '拒绝'}")

                print("\n--- 第二阶段：继续工作流执行 ---")
                # 使用审核结果恢复工作流执行
                for resume_item in workflow.stream(Command(resume=human_review), config):
                    print(f"恢复后的流式输出项: {resume_item}")

    except Exception as e:
        print(f"执行过程中出现错误: {e}")

if __name__ == "__main__":
    main()
```

## 5.2 并行执行

通过并发调用任务并等待结果，可以并行执行这些任务。这对于提高IO密集型任务（例如，调用大语言模型的API）的性能很有用。

示例中会用到langchain的api，所以安装langchain依赖：

```bash
pip install langchain
```

案例：

```python
"""
基于LangGraph 1.0函数式API的并发任务执行示例

本示例演示了如何使用LangGraph的Functional API并行执行多个任务，
特别适用于IO密集型任务（如调用大语言模型API）以提高性能。

主要特性：
1. 使用@task装饰器定义可并行执行的任务
2. 使用@entrypoint装饰器定义工作流入口点
3. 并发执行多个任务并等待所有结果
4. 使用InMemorySaver进行状态持久化
"""

import time
import uuid
from typing import List

# 导入LangGraph Functional API相关组件
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver

# 模拟耗时的IO操作（如调用LLM API）
def simulate_llm_call(topic: str, delay: float = 1.0) -> str:
    """
    模拟调用大语言模型API生成段落

    Args:
        topic: 主题
        delay: 模拟延迟时间（秒）

    Returns:
        生成的段落内容
    """
    print(f"开始生成关于'{topic}'的段落...")
    time.sleep(delay)  # 模拟网络IO延迟
    paragraph = f"这是关于'{topic}'的一段内容。在这个段落中，我们会讨论这个主题的各种方面和细节。"
    print(f"完成'{topic}'段落生成")
    return paragraph

# 定义任务函数 - 生成指定主题的段落
@task
def generate_paragraph(topic: str) -> str:
    """
    生成关于给定主题的段落

    Args:
        topic: 段落主题

    Returns:
        生成的段落内容
    """
    return simulate_llm_call(topic, 1.0)

# 定义工作流入口点
@entrypoint(checkpointer=InMemorySaver())
def workflow(topics: List[str]) -> str:
    """
    并行生成多个主题的段落并组合成完整文本

    Args:
        topics: 主题列表

    Returns:
        组合后的完整文本
    """
    # 并行启动所有任务
    futures = [generate_paragraph(topic) for topic in topics]

    # 等待所有任务完成并获取结果
    paragraphs = [f.result() for f in futures]

    # 用双换行符合并所有段落
    return "\n\n".join(paragraphs)

def main():
    """主函数，演示并发执行任务"""
    print("=== LangGraph 1.0 函数式API 并发执行示例 ===")

    # 定义要处理的主题列表
    topics = ["量子计算", "气候变化", "航空史"]
    print(f"待处理的主题: {topics}")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"工作流线程ID: {thread_id}")

    # 记录开始时间
    start_time = time.time()

    # 执行工作流
    print("\n--- 开始并行执行任务 ---")
    result = workflow.invoke(topics, config=config)

    # 计算执行时间
    elapsed_time = time.time() - start_time

    # 输出结果
    print("\n--- 生成结果 ---")
    print(result)

    print(f"\n--- 执行统计 ---")
    print(f"处理主题数量: {len(topics)} 个")
    print(f"总耗时: {elapsed_time:.2f} 秒")
    print(f"平均每个主题耗时: {elapsed_time/len(topics):.2f} 秒")

    # 对比串行执行
    print("\n--- 串行执行对比 ---")
    serial_start = time.time()
    serial_results = []
    for topic in topics:
        serial_results.append(simulate_llm_call(topic, 1.0))
    serial_elapsed = time.time() - serial_start
    print(f"串行执行总耗时: {serial_elapsed:.2f} 秒")

    print(f"\n--- 性能提升 ---")
    improvement = serial_elapsed / elapsed_time
    print(f"并行执行相较于串行执行提升了 {improvement:.1f} 倍性能")

if __name__ == "__main__":
    main()
```

## 5.3 调用Graph

函数式API和图API可以在同一个应用程序中一起使用，因为它们共享相同的底层运行时。

```python
"""
基于LangGraph 1.0混合API的示例程序

本示例演示了如何在同一应用程序中同时使用函数式API和图API，
展示了两种API共享相同底层运行时的特点。

主要特性：
1. 使用图API定义状态图和节点
2. 使用函数式API定义工作流入口点
3. 在函数式API中调用图API构建的状态图
4. 使用InMemorySaver进行状态持久化
"""

import uuid
from typing import TypedDict
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END

# 定义共享状态类型
class State(TypedDict):
    """状态定义，包含一个整数字段foo"""
    foo: int

# 定义简单的转换节点
def double(state: State) -> State:
    """
    将状态中的foo值翻倍

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    print(f"执行double节点: {state['foo']} * 2 = {state['foo'] * 2}")
    return {"foo": state["foo"] * 2}

def add_five(state: State) -> State:
    """
    将状态中的foo值加5

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    print(f"执行add_five节点: {state['foo']} + 5 = {state['foo'] + 5}")
    return {"foo": state["foo"] + 5}

# 使用图API构建状态图
def build_graph():
    """
    构建一个简单的状态图

    Returns:
        编译后的状态图
    """
    builder = StateGraph(State)
    builder.add_node("double", double)
    builder.add_node("add_five", add_five)
    builder.add_edge(START, "double")
    builder.add_edge("double", "add_five")
    builder.add_edge("add_five", END)
    return builder.compile()

# 创建图实例
graph = build_graph()

# 定义函数式API任务 - 处理单个数字
@task
def process_number(x: int) -> int:
    """
    使用图API处理单个数字

    Args:
        x: 输入数字

    Returns:
        处理后的结果
    """
    result = graph.invoke({"foo": x})
    return result["foo"]

# 定义函数式API工作流入口点
@entrypoint(checkpointer=InMemorySaver())
def workflow(numbers: list[int]) -> dict:
    """
    处理数字列表的工作流

    Args:
        numbers: 数字列表

    Returns:
        处理结果字典
    """
    print(f"开始处理数字列表: {numbers}")

    # 并行处理所有数字
    futures = [process_number(num) for num in numbers]
    results = [f.result() for f in futures]

    return {
        "input_numbers": numbers,
        "output_numbers": results,
        "total": sum(results)
    }

def main():
    """主函数，演示混合API的使用"""
    print("=== LangGraph 1.0 混合API使用示例 ===")

    # 定义输入数据
    numbers = [1, 2, 3, 4, 5]
    print(f"输入数字列表: {numbers}")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"工作流线程ID: {thread_id}")

    # 执行工作流
    print("\n--- 开始执行混合API工作流 ---")
    result = workflow.invoke(numbers, config=config)

    # 输出结果
    print("\n--- 处理结果 ---")
    print(f"输入数字: {result['input_numbers']}")
    print(f"输出数字: {result['output_numbers']}")
    print(f"总和: {result['total']}")

    # 单独演示图API的使用
    print("\n--- 单独演示图API ---")
    graph_result = graph.invoke({"foo": 10})
    print(f"图API处理结果: {graph_result}")  # 应该输出: {'foo': 25} (10*2+5)

# 为了更好地理解两种API的关系，我们再创建一个更直接的混合示例
@entrypoint(checkpointer=InMemorySaver())
def simple_workflow(x: int) -> dict:
    """
    简单的工作流示例，直接在函数式API中调用图API

    Args:
        x: 输入数字

    Returns:
        处理结果
    """
    # 直接调用图API构建的状态图
    result = graph.invoke({"foo": x})
    return {"bar": result["foo"]}

def simple_demo():
    """简单混合API演示"""
    print("\n=== 简单混合API演示 ===")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"工作流线程ID: {thread_id}")

    # 执行简单工作流
    result = simple_workflow.invoke(5, config=config)
    print(f"简单工作流结果: {result}")  # 应该输出: {'bar': 25}

# 参考资料中的直接示例
@entrypoint(checkpointer=InMemorySaver())
def reference_workflow(x: int) -> dict:
    """
    参考资料中的示例工作流

    Args:
        x: 输入数字

    Returns:
        处理结果
    """
    result = graph.invoke({"foo": x})
    return {"bar": result["foo"]}

def reference_demo():
    """参考资料示例演示"""
    print("\n=== 参考资料示例演示 ===")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"工作流线程ID: {thread_id}")

    # 执行参考资料中的工作流
    result = reference_workflow.invoke(5, config=config)
    print(f"参考资料工作流结果: {result}")  # 应该输出: {'bar': 25}

if __name__ == "__main__":
    main()
    simple_demo()
    reference_demo()
```

## 5.4 调用其他入口点

可以在一个**入口点**或一个**任务**中调用其他**入口点**。

```python
"""
基于LangGraph 1.0嵌套工作流的示例程序

本示例演示了如何在一个入口点或任务中调用其他入口点，
展示了LangGraph函数式API的嵌套工作流功能。

主要特性：
1. 使用@entrypoint装饰器定义可复用的子工作流
2. 在主工作流中调用子工作流
3. 使用InMemorySaver进行状态持久化
"""

import uuid
from langgraph.func import entrypoint
from langgraph.checkpoint.memory import InMemorySaver

# 初始化检查点保存器
checkpointer = InMemorySaver()

# 可复用的子工作流 - 执行乘法运算
@entrypoint()
def multiply(inputs: dict) -> int:
    """
    执行乘法运算的子工作流

    Args:
        inputs: 包含操作数的字典，必须包含"a"和"b"键

    Returns:
        两个数的乘积
    """
    a = inputs["a"]
    b = inputs["b"]
    result = a * b
    print(f"执行乘法运算: {a} × {b} = {result}")
    return result

# 可复用的子工作流 - 执行加法运算
@entrypoint()
def add(inputs: dict) -> int:
    """
    执行加法运算的子工作流

    Args:
        inputs: 包含操作数的字典，必须包含"a"和"b"键

    Returns:
        两个数的和
    """
    a = inputs["a"]
    b = inputs["b"]
    result = a + b
    print(f"执行加法运算: {a} + {b} = {result}")
    return result

# 可复用的子工作流 - 执行幂运算
@entrypoint()
def power(inputs: dict) -> int:
    """
    执行幂运算的子工作流

    Args:
        inputs: 包含底数和指数的字典，必须包含"base"和"exp"键

    Returns:
        底数的指数次幂
    """
    base = inputs["base"]
    exp = inputs["exp"]
    result = base ** exp
    print(f"执行幂运算: {base} ^ {exp} = {result}")
    return result

# 主工作流 - 调用多个子工作流
@entrypoint(checkpointer=checkpointer)
def main(inputs: dict) -> dict:
    """
    主工作流，调用多个子工作流执行复杂计算

    Args:
        inputs: 包含计算参数的字典

    Returns:
        计算结果字典
    """
    x = inputs["x"]
    y = inputs["y"]
    z = inputs["z"]

    print(f"开始执行主工作流，输入参数: x={x}, y={y}, z={z}")

    # 调用乘法子工作流
    product = multiply.invoke({"a": x, "b": y})

    # 调用加法子工作流
    sum_result = add.invoke({"a": product, "b": z})

    # 调用幂运算子工作流
    power_result = power.invoke({"base": sum_result, "exp": 2})

    return {
        "product": product,           # x * y
        "sum": sum_result,            # (x * y) + z
        "power": power_result,        # ((x * y) + z) ^ 2
        "final_result": power_result  # 最终结果
    }

# 更复杂的嵌套示例 - 递归调用工作流
@entrypoint(checkpointer=checkpointer)
def factorial(inputs: dict) -> int:
    """
    计算阶乘的递归工作流

    Args:
        inputs: 包含数字n的字典

    Returns:
        n的阶乘
    """
    n = inputs["n"]

    # 基础情况
    if n <= 1:
        print(f"阶乘基础情况: {n}! = 1")
        return 1

    # 递归情况
    print(f"计算阶乘: {n}! = {n} × {n-1}!")
    sub_result = factorial.invoke({"n": n - 1})
    result = n * sub_result
    print(f"阶乘结果: {n}! = {result}")
    return result

# 组合工作流 - 调用阶乘工作流
@entrypoint(checkpointer=checkpointer)
def combination_workflow(inputs: dict) -> dict:
    """
    组合工作流，计算多个数的阶乘

    Args:
        inputs: 包含数字列表的字典

    Returns:
        阶乘计算结果字典
    """
    numbers = inputs["numbers"]
    print(f"开始计算数字列表 {numbers} 的阶乘")

    # 并行计算每个数的阶乘
    factorial_results = []
    for num in numbers:
        fact = factorial.invoke({"n": num})
        factorial_results.append(fact)

    return {
        "input_numbers": numbers,
        "factorials": factorial_results,
        "results_dict": dict(zip(numbers, factorial_results))
    }

def main_demo():
    """主工作流演示"""
    print("=== LangGraph 1.0 嵌套工作流演示 ===")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"主工作流线程ID: {thread_id}")

    # 执行主工作流
    print("\n--- 执行主工作流 ---")
    inputs = {"x": 6, "y": 7, "z": 5}
    result = main.invoke(inputs, config=config)

    # 输出结果
    print("\n--- 计算结果 ---")
    print(f"输入: x={inputs['x']}, y={inputs['y']}, z={inputs['z']}")
    print(f"乘法结果 (x × y): {result['product']}")
    print(f"加法结果 ((x × y) + z): {result['sum']}")
    print(f"幂运算结果 (((x × y) + z) ^ 2): {result['power']}")
    print(f"最终结果: {result['final_result']}")

def factorial_demo():
    """阶乘工作流演示"""
    print("\n\n=== 阶乘工作流演示 ===")

    # 生成唯一线程ID用于状态保存
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    print(f"阶乘工作流线程ID: {thread_id}")

    # 执行组合工作流
    print("\n--- 执行组合工作流 ---")
    inputs = {"numbers": [3, 4, 5]}
    result = combination_workflow.invoke(inputs, config=config)

    # 输出结果
    print("\n--- 阶乘计算结果 ---")
    print(f"输入数字: {result['input_numbers']}")
    print(f"阶乘结果: {result['factorials']}")
    print("详细结果:")
    for num, fact in result['results_dict'].items():
        print(f"  {num}! = {fact}")

if __name__ == "__main__":
    main_demo() #在主工作流中调用多个子工作流执行复杂计算
    factorial_demo() #递归调用工作流的功能
```

## 5.5 流式传输

Functional API采用与Graph API相同的流机制。

```python
"""
基于LangGraph 1.0函数式API的流式处理示例

本示例演示了如何使用LangGraph函数式API的流式处理机制，
展示了与Graph API相同的流机制。

主要特性：
1. 使用@entrypoint装饰器定义支持流式处理的工作流
2. 使用get_stream_writer获取流写入器
3. 通过流写入器发送自定义流数据
4. 使用stream_mode参数控制流式输出模式
"""

from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.config import get_stream_writer
from langgraph.types import StreamWriter

# 初始化检查点保存器
checkpointer = InMemorySaver()

# 定义一个任务函数 - 模拟耗时操作
@task
def process_data(data: str) -> str:
    """
    处理数据的任务函数

    Args:
        data: 输入数据

    Returns:
        处理后的数据
    """
    # 模拟数据处理
    processed = f"[已处理] {data}"
    return processed

# 定义支持流式处理的主工作流
@entrypoint(checkpointer=checkpointer)
def main(inputs: dict,writer:StreamWriter) -> dict:
    """
    支持流式处理的主工作流

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """

    # 发送开始处理消息
    writer("开始处理数据")

    # 获取输入数据
    x = inputs["x"]

    # 发送处理进度消息
    writer(f"正在处理数据: {x}")

    # 执行处理操作
    result = x * 2

    # 发送中间结果消息
    writer(f"中间结果: {result}")

    # 使用任务函数处理数据
    processed_data = process_data(f"数据_{x}").result()

    # 发送最终结果消息
    writer(f"处理完成，最终结果: {result}")

    return {
        "input": x,
        "output": result,
        "processed_data": processed_data
    }

# 更复杂的流式处理示例
@entrypoint(checkpointer=checkpointer)
def complex_workflow(inputs: dict) -> dict:
    """
    复杂的流式处理工作流

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """
    # 获取流写入器
    writer = get_stream_writer()

    # 发送开始消息
    writer("启动复杂工作流")

    # 获取输入数据
    numbers = inputs["numbers"]
    writer(f"待处理数字列表: {numbers}")

    # 逐步处理每个数字
    results = []
    for i, num in enumerate(numbers):
        writer(f"正在处理第 {i + 1} 个数字: {num}")
        processed = num ** 2  # 平方运算
        results.append(processed)
        writer(f"第 {i + 1} 个数字处理完成，结果: {processed}")

    # 计算总和
    total = sum(results)
    writer(f"所有数字处理完成，总和: {total}")

    return {
        "input_numbers": numbers,
        "squared_numbers": results,
        "total": total
    }

def main_demo():
    """主工作流演示"""
    print("=== LangGraph 1.0 函数式API流式处理演示 ===")

    # 配置
    config = {"configurable": {"thread_id": "main-demo-123"}}

    print("\n--- 执行主工作流并流式输出 ---")
    # 流式执行工作流
    for mode, chunk in main.stream(
            {"x": 5},
            stream_mode=["custom", "values"],
            config=config
    ):
        print(f"[{mode}]: {chunk}")
# 并行任务流式处理示例
@task
def square_task(x: int) -> int:
    """
    计算平方的任务

    Args:
        x: 输入数字

    Returns:
        平方结果
    """
    return x ** 2

@task
def cube_task(x: int) -> int:
    """
    计算立方的任务

    Args:
        x: 输入数字

    Returns:
        立方结果
    """
    return x ** 3

@entrypoint(checkpointer=checkpointer)
def parallel_workflow(inputs: dict) -> dict:
    """
    并行任务流式处理工作流

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """
    # 获取流写入器
    writer = get_stream_writer()
    writer("启动并行任务工作流")

    # 获取输入数据
    num = inputs["number"]
    writer(f"待处理数字: {num}")

    # 并行启动任务
    writer("开始并行执行平方和立方计算任务")
    square_future = square_task(num)
    cube_future = cube_task(num)

    # 等待任务完成
    square_result = square_future.result()
    cube_result = cube_future.result()

    writer(f"平方计算结果: {square_result}")
    writer(f"立方计算结果: {cube_result}")

    return {
        "input": num,
        "square": square_result,
        "cube": cube_result
    }

def parallel_demo():
    """并行任务工作流演示"""
    print("\n\n=== 并行任务流式处理演示 ===")

    config = {"configurable": {"thread_id": "parallel-demo-789"}}

    print("\n--- 执行并行任务工作流并流式输出 ---")
    for mode, chunk in parallel_workflow.stream(
            {"number": 3},
            stream_mode=["custom", "updates"],
            config=config
    ):
        print(f"[{mode}]: {chunk}")

if __name__ == "__main__":
    # 执行所有演示
    main_demo()  # 基本的流式处理功能
    parallel_demo()  # 并行任务流式处理功能
```

## 5.6 重试策略

```python
"""
基于LangGraph 1.0函数式API的重试策略示例

本示例演示了如何在LangGraph函数式API中配置和使用重试策略，
展示了节点执行失败时的自动重试机制。

主要特性：
1. 使用RetryPolicy配置重试策略
2. 使用@task装饰器定义带重试策略的任务函数
3. 模拟网络故障并演示重试机制
4. 使用InMemorySaver进行状态持久化
"""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task
from langgraph.types import RetryPolicy
import time
import random

# 全局变量仅用于演示目的，模拟网络故障
# 实际代码中不会使用这样的变量
attempts = 0
api_call_attempts = 0
database_attempts = 0

# 配置重试策略以重试ValueError异常
# 默认的RetryPolicy针对特定的网络错误进行了优化
retry_policy = RetryPolicy(retry_on=ValueError)

@task(retry_policy=retry_policy)
def get_info():
    """
    模拟可能失败的信息获取任务

    Returns:
        成功时返回"OK"

    Raises:
        ValueError: 模拟网络故障
    """
    global attempts
    attempts += 1
    print(f"尝试获取信息，第 {attempts} 次尝试")

    # 模拟第一次调用失败
    if attempts < 2:
        print("发生网络故障，抛出ValueError异常")
        raise ValueError('网络连接失败')

    print("信息获取成功")
    return "OK"

# 更实际的重试策略示例 - 模拟API调用
api_retry_policy = RetryPolicy(
    retry_on=(ConnectionError, TimeoutError)  # 指定重试的异常类型
    # 注意：LangGraph 1.0的RetryPolicy可能不支持interval、max_attempts等参数
)

@task(retry_policy=api_retry_policy)
def call_external_api(data: str) -> dict:
    """
    模拟调用外部API的任务

    Args:
        data: 请求数据

    Returns:
        API响应结果

    Raises:
        ConnectionError: 模拟网络连接错误
        TimeoutError: 模拟超时错误
    """
    global api_call_attempts
    api_call_attempts += 1
    print(f"调用外部API，第 {api_call_attempts} 次尝试")

    # 模拟前两次调用都失败
    if api_call_attempts < 3:
        # 随机抛出不同类型的异常
        error_type = random.choice([ConnectionError, TimeoutError])
        if error_type == ConnectionError:
            print("API调用失败：连接错误")
            raise ConnectionError("无法连接到API服务器")
        else:
            print("API调用失败：请求超时")
            raise TimeoutError("API请求超时")

    print("API调用成功")
    return {
        "status": "success",
        "data": f"处理后的数据: {data}",
        "attempts": api_call_attempts
    }

# 数据库操作重试策略示例
db_retry_policy = RetryPolicy(
    retry_on=(Exception,)  # 重试所有异常
    # 注意：LangGraph 1.0的RetryPolicy可能不支持interval、max_attempts等参数
)

@task(retry_policy=db_retry_policy)
def database_operation(query: str) -> str:
    """
    模拟数据库操作任务

    Args:
        query: 查询语句

    Returns:
        查询结果

    Raises:
        Exception: 模拟数据库异常
    """
    global database_attempts
    database_attempts += 1
    print(f"执行数据库操作，第 {database_attempts} 次尝试")

    # 模拟前几次调用都失败
    if database_attempts < 4:
        print("数据库操作失败：连接超时")
        raise Exception("数据库连接超时")

    print("数据库操作成功")
    return f"查询结果: {query} -> 成功"

# 检查点保存器
checkpointer = InMemorySaver()

@entrypoint(checkpointer=checkpointer)
def main(inputs: dict) -> dict:
    """
    主工作流

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """
    print("启动主工作流")

    # 执行带重试策略的任务
    info_result = get_info().result()

    # 执行外部API调用任务
    api_result = call_external_api(inputs.get("data", "默认数据")).result()

    # 执行数据库操作任务
    db_result = database_operation(inputs.get("query", "SELECT * FROM users")).result()

    return {
        "info": info_result,
        "api_result": api_result,
        "database_result": db_result
    }

# 参考资料中的直接示例
attempts_ref = 0

retry_policy_ref = RetryPolicy(retry_on=ValueError)

@task(retry_policy=retry_policy_ref)
def get_info_ref():
    global attempts_ref
    attempts_ref += 1

    if attempts_ref < 2:
        raise ValueError('Failure')
    return "OK"

def main_demo():
    """主演示函数"""
    print("=== LangGraph 1.0 函数式API重试策略演示 ===")

    config = {
        "configurable": {
            "thread_id": "retry-demo-1"
        }
    }

    try:
        print("\n--- 执行主工作流 ---")
        result = main.invoke({
            "data": "用户信息",
            "query": "SELECT * FROM users WHERE id=1"
        }, config=config)

        print("\n--- 执行结果 ---")
        print(f"信息获取结果: {result['info']}")
        print(f"API调用结果: {result['api_result']}")
        print(f"数据库操作结果: {result['database_result']}")

    except Exception as e:
        print(f"工作流执行失败: {e}")

# 自定义重试条件示例
def should_retry(exception):
    """
    自定义重试条件函数

    Args:
        exception: 捕获的异常

    Returns:
        bool: 是否应该重试
    """
    # 只有当异常包含特定文本时才重试
    return "temporary" in str(exception).lower()

custom_retry_policy = RetryPolicy(
    retry_on=should_retry   # 使用自定义重试条件
)

@task(retry_policy=custom_retry_policy)
def custom_retry_task(input_data: str) -> str:
    """
    使用自定义重试条件的任务

    Args:
        input_data: 输入数据

    Returns:
        处理结果

    Raises:
        Exception: 模拟异常
    """
    print(f"执行自定义重试任务，输入: {input_data}")

    # 模拟临时性错误和永久性错误
    if "temporary" in input_data:
        raise Exception("Temporary network issue")
    elif "permanent" in input_data:
        raise Exception("Permanent failure - should not retry")
    else:
        return "任务执行成功"

@entrypoint(checkpointer=checkpointer)
def custom_retry_workflow(inputs: dict) -> str:
    """
    自定义重试策略工作流

    Args:
        inputs: 输入数据

    Returns:
        处理结果
    """
    print("启动自定义重试策略工作流")
    result = custom_retry_task(inputs["data"]).result()
    return result

def custom_retry_demo():
    """自定义重试策略演示"""
    print("\n\n=== 自定义重试策略演示 ===")

    config = {
        "configurable": {
            "thread_id": "custom-retry-demo"
        }
    }

    # 测试临时性错误（应该重试）
    print("\n--- 测试临时性错误（应该重试） ---")
    try:
        result = custom_retry_workflow.invoke({"data": "temporary error"}, config=config)
        print(f"临时性错误处理结果: {result}")
    except Exception as e:
        print(f"临时性错误处理失败: {e}")

    # 重置全局状态
    global attempts, api_call_attempts, database_attempts, attempts_ref
    attempts = 0
    api_call_attempts = 0
    database_attempts = 0
    attempts_ref = 0

    # 测试永久性错误（不应该重试）
    print("\n--- 测试永久性错误（不应该重试） ---")
    try:
        result = custom_retry_workflow.invoke({"data": "permanent error"}, config=config)
        print(f"永久性错误处理结果: {result}")
    except Exception as e:
        print(f"永久性错误处理失败（符合预期）: {e}")

if __name__ == "__main__":
    main_demo()
    custom_retry_demo()
```

## 5.7 缓存任务

```python
"""
基于LangGraph 1.0函数式API的缓存任务示例

本示例演示了如何在LangGraph函数式API中配置和使用缓存策略，
展示了任务结果的缓存机制以提高性能。

主要特性：
1. 使用CachePolicy配置任务缓存策略
2. 使用InMemoryCache作为缓存存储
3. 使用@task装饰器定义带缓存策略的任务函数
4. 使用@entrypoint装饰器定义带缓存的工作流入口点
"""

import time
from langgraph.cache.memory import InMemoryCache
from langgraph.func import entrypoint, task
from langgraph.types import CachePolicy

# 定义带缓存策略的任务函数
@task(cache_policy=CachePolicy(ttl=120))  # 设置120秒的缓存时间
def slow_add(x: int) -> int:
    """
    模拟耗时的加法运算任务

    Args:
        x: 输入数字

    Returns:
        输入数字的两倍
    """
    print(f"执行耗时运算: {x} * 2")
    time.sleep(1)  # 模拟耗时操作
    result = x * 2
    print(f"运算完成，结果: {result}")
    return result

# 定义带缓存的工作流入口点
@entrypoint(cache=InMemoryCache())
def main(inputs: dict) -> dict[str, int]:
    """
    主工作流，演示缓存机制

    Args:
        inputs: 输入数据字典

    Returns:
        包含两次运算结果的字典
    """
    print("启动主工作流")

    # 第一次调用slow_add任务
    print("第一次调用slow_add任务")
    result1 = slow_add(inputs["x"]).result()

    # 第二次调用slow_add任务（应该从缓存中获取结果）
    print("第二次调用slow_add任务")
    result2 = slow_add(inputs["x"]).result()

    return {"result1": result1, "result2": result2}

# 更复杂的缓存示例
@task(cache_policy=CachePolicy(ttl=60))  # 设置60秒的缓存时间
def complex_calculation(data: dict) -> dict:
    """
    复杂计算任务

    Args:
        data: 输入数据字典

    Returns:
        计算结果字典
    """
    print(f"执行复杂计算: {data}")
    time.sleep(2)  # 模拟复杂计算

    # 执行一些计算
    result = {
        "sum": sum(data.values()),
        "count": len(data),
        "average": sum(data.values()) / len(data) if data else 0
    }

    print(f"复杂计算完成，结果: {result}")
    return result

@entrypoint(cache=InMemoryCache())
def complex_workflow(inputs: dict) -> dict:
    """
    复杂工作流，演示更复杂的缓存场景

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """
    print("启动复杂工作流")

    # 第一次调用复杂计算任务
    print("第一次调用复杂计算任务")
    result1 = complex_calculation(inputs["data"]).result()

    # 第二次调用复杂计算任务（应该从缓存中获取结果）
    print("第二次调用复杂计算任务")
    result2 = complex_calculation(inputs["data"]).result()

    # 修改输入数据后再次调用
    modified_data = {k: v + 1 for k, v in inputs["data"].items()}
    print(f"使用修改后的数据调用复杂计算任务: {modified_data}")
    result3 = complex_calculation(modified_data).result()

    return {
        "first_call": result1,
        "second_call": result2,
        "third_call": result3
    }

def main_demo():
    """主演示函数"""
    print("=== LangGraph 1.0 函数式API缓存任务演示 ===")

    print("\n--- 执行主工作流 ---")
    # 流式执行主工作流
    for chunk in main.stream({"x": 5}, stream_mode="updates"):
        print(f"流式输出: {chunk}")

def complex_demo():
    """复杂缓存演示"""
    print("\n\n=== 复杂缓存演示 ===")

    print("\n--- 执行复杂工作流 ---")
    # 流式执行复杂工作流
    for chunk in complex_workflow.stream(
        {"data": {"a": 10, "b": 20, "c": 30}},
        stream_mode="updates"
    ):
        print(f"流式输出: {chunk}")

# 带有过期时间的缓存示例
@task(cache_policy=CachePolicy(ttl=3))  # 设置3秒的缓存时间
def short_ttl_task(x: int) -> int:
    """
    短缓存时间任务

    Args:
        x: 输入数字

    Returns:
        输入数字的平方
    """
    print(f"执行短缓存时间任务: {x}^2")
    time.sleep(0.5)  # 模拟较短的耗时操作
    result = x ** 2
    print(f"短缓存时间任务完成，结果: {result}")
    return result

@entrypoint(cache=InMemoryCache())
def ttl_workflow(inputs: dict) -> dict:
    """
    演示缓存过期的工作流

    Args:
        inputs: 输入数据字典

    Returns:
        处理结果字典
    """
    print("启动缓存过期演示工作流")

    # 第一次调用
    print("第一次调用短缓存时间任务")
    result1 = short_ttl_task(inputs["x"]).result()

    # 等待缓存过期
    print("等待缓存过期（4秒）...")
    time.sleep(4)

    # 第二次调用（缓存已过期，需要重新计算）
    print("第二次调用短缓存时间任务（缓存已过期）")
    result2 = short_ttl_task(inputs["x"]).result()

    return {
        "first_result": result1,
        "second_result": result2
    }

def ttl_demo():
    """缓存过期演示"""
    print("\n\n=== 缓存过期演示 ===")

    print("\n--- 执行缓存过期工作流 ---")
    for chunk in ttl_workflow.stream({"x": 3}, stream_mode="updates"):
        print(f"流式输出: {chunk}")

if __name__ == "__main__":
    # 执行所有演示
    main_demo()
    complex_demo()
    ttl_demo()
```

## 5.8 人机协同

```python
"""
基于LangGraph 1.0函数式API的人机协同工作流示例

本示例演示了如何在LangGraph函数式API中实现人机协同工作流，
展示了使用interrupt函数和Command原语实现人机交互的机制。

主要特性：
1. 使用interrupt函数实现人机交互中断
2. 使用Command原语恢复工作流执行
3. 使用InMemorySaver进行状态持久化
4. 实现任务间的顺序执行和人机协同
"""

from langgraph.func import entrypoint, task
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver

@task
def step_1(input_query):
    """
    第一步任务：追加"bar"

    参数:
        input_query: 输入查询字符串

    返回:
        追加"bar"后的字符串
    """
    print(f"执行第一步任务，输入: {input_query}")
    result = f"{input_query} bar"
    print(f"第一步任务完成，结果: {result}")
    return result

@task
def human_feedback(input_query):
    """
    人工反馈任务：暂停以等待人工输入，恢复时附加人工输入

    参数:
        input_query: 输入查询字符串

    返回:
        追加人工反馈后的字符串
    """
    print(f"执行人工反馈任务，输入: {input_query}")
    # 中断执行，等待人工输入
    feedback = interrupt(f"请提供反馈: {input_query}")
    result = f"{input_query} {feedback}"
    print(f"人工反馈任务完成，结果: {result}")
    return result

@task
def step_3(input_query):
    """
    第三步任务：追加"qux"

    参数:
        input_query: 输入查询字符串

    返回:
        追加"qux"后的字符串
    """
    print(f"执行第三步任务，输入: {input_query}")
    result = f"{input_query} qux"
    print(f"第三步任务完成，结果: {result}")
    return result

# 初始化检查点保存器
checkpointer = InMemorySaver()

@entrypoint(checkpointer=checkpointer)
def graph(input_query):
    """
    主工作流：组合三个任务的执行

    参数:
        input_query: 输入查询字符串

    返回:
        最终处理结果
    """
    print("启动主工作流")

    # 顺序执行三个任务
    result_1 = step_1(input_query).result()
    result_2 = human_feedback(result_1).result()
    result_3 = step_3(result_2).result()

    return result_3

def main_demo():
    """主演示函数"""
    print("=== LangGraph 1.0 函数式API人机协同工作流演示 ===")

    # 配置工作流执行参数
    config = {"configurable": {"thread_id": "human-collaboration-demo-1"}}

    print("\n--- 启动工作流执行 ---")
    # 启动工作流执行
    for event in graph.stream("foo", config):
        print(f"工作流事件: {event}")
        print()

    print("--- 工作流在human_feedback任务处中断，等待人工输入 ---")

    print("\n--- 恢复工作流执行，提供人工输入'baz' ---")
    # 继续执行工作流，提供人工输入
    for event in graph.stream(Command(resume="baz"), config):
        print(f"工作流事件: {event}")
        print()

    print("--- 工作流执行完成 ---")

# 更复杂的人机协同示例
@task
def data_processing(input_data):
    """
    数据处理任务

    参数:
        input_data: 输入数据

    返回:
        处理后的数据
    """
    print(f"执行数据处理任务，输入: {input_data}")
    processed_data = f"已处理数据: {input_data}"
    print(f"数据处理完成: {processed_data}")
    return processed_data

@task
def approval_process(input_data):
    """
    审批流程任务：等待人工审批

    参数:
        input_data: 待审批的数据

    返回:
        审批结果
    """
    print(f"执行审批流程任务，待审批数据: {input_data}")
    # 等待人工审批
    approval_result = interrupt(f"请审批以下数据:\n{input_data}\n输入'approved'批准或'rejected'拒绝:")

    if approval_result.lower() == "approved":
        result = f"{input_data} [已批准]"
        print(f"审批通过: {result}")
    elif approval_result.lower() == "rejected":
        result = f"{input_data} [已拒绝]"
        print(f"审批拒绝: {result}")
    else:
        result = f"{input_data} [审批结果未知: {approval_result}]"
        print(f"未知审批结果: {result}")

    return result

@task
def finalization(input_data):
    """
    最终化任务

    参数:
        input_data: 输入数据

    返回:
        最终结果
    """
    print(f"执行最终化任务，输入: {input_data}")
    result = f"最终结果: {input_data}"
    print(f"最终化完成: {result}")
    return result

complex_checkpointer = InMemorySaver()

@entrypoint(checkpointer=complex_checkpointer)
def complex_workflow(initial_data):
    """
    复杂人机协同工作流

    参数:
        initial_data: 初始数据

    返回:
        最终处理结果
    """
    print("启动复杂人机协同工作流")

    # 顺序执行任务
    processed_data = data_processing(initial_data).result()
    approved_data = approval_process(processed_data).result()
    final_result = finalization(approved_data).result()

    return final_result

def complex_demo():
    """复杂人机协同演示"""
    print("\n\n=== 复杂人机协同演示 ===")

    config = {"configurable": {"thread_id": "complex-human-collaboration-demo"}}

    print("\n--- 启动复杂工作流执行 ---")
    # 启动工作流执行
    for event in complex_workflow.stream("原始数据", config):
        print(f"工作流事件: {event}")
        print()

    print("--- 工作流在审批流程处中断，等待人工审批 ---")

    print("\n--- 恢复工作流执行，提供审批输入'approved' ---")
    # 继续执行工作流，提供审批结果
    for event in complex_workflow.stream(Command(resume="approved"), config):
        print(f"工作流事件: {event}")
        print()

    print("--- 复杂工作流执行完成 ---")

# 多轮人机交互示例
@task
def initial_task(input_data):
    """初始任务"""
    print(f"执行初始任务: {input_data}")
    return f"初始处理: {input_data}"

@task
def first_interrupt(input_data):
    """第一次人工交互"""
    print(f"第一次人工交互任务: {input_data}")
    feedback = interrupt(f"第一次交互，请提供反馈 [{input_data}]:")
    return f"{input_data} + 反馈1[{feedback}]"

@task
def middle_task(input_data):
    """中间任务"""
    print(f"执行中间任务: {input_data}")
    return f"中间处理: {input_data}"

@task
def second_interrupt(input_data):
    """第二次人工交互"""
    print(f"第二次人工交互任务: {input_data}")
    feedback = interrupt(f"第二次交互，请提供反馈 [{input_data}]:")
    return f"{input_data} + 反馈2[{feedback}]"

@task
def final_task(input_data):
    """最终任务"""
    print(f"执行最终任务: {input_data}")
    return f"最终结果: {input_data}"

multi_checkpointer = InMemorySaver()

@entrypoint(checkpointer=multi_checkpointer)
def multi_interrupt_workflow(initial_data):
    """
    多轮人机交互工作流

    参数:
        initial_data: 初始数据

    返回:
        最终处理结果
    """
    print("启动多轮人机交互工作流")

    # 顺序执行任务
    result1 = initial_task(initial_data).result()
    result2 = first_interrupt(result1).result()
    result3 = middle_task(result2).result()
    result4 = second_interrupt(result3).result()
    result5 = final_task(result4).result()

    return result5

def multi_interrupt_demo():
    """多轮人机交互演示"""
    print("\n\n=== 多轮人机交互演示 ===")

    config = {"configurable": {"thread_id": "multi-interrupt-demo"}}

    print("\n--- 启动多轮交互工作流执行 ---")
    # 启动工作流执行
    for event in multi_interrupt_workflow.stream("开始数据", config):
        print(f"工作流事件: {event}")
        print()

    print("--- 工作流在第一次交互处中断 ---")

    print("\n--- 恢复工作流执行，提供第一次反馈 ---")
    # 第一次恢复执行
    for event in multi_interrupt_workflow.stream(Command(resume="第一次反馈内容"), config):
        print(f"工作流事件: {event}")
        print()

    print("--- 工作流在第二次交互处中断 ---")

    print("\n--- 恢复工作流执行，提供第二次反馈 ---")
    # 第二次恢复执行
    for event in multi_interrupt_workflow.stream(Command(resume="第二次反馈内容"), config):
        print(f"工作流事件: {event}")
        print()

    print("--- 多轮交互工作流执行完成 ---")

if __name__ == "__main__":
    # 执行所有演示
    main_demo()
    complex_demo()
    multi_interrupt_demo()
```

## 5.9 短期记忆

短期记忆允许在同一**线程ID**的不同**调用**之间存储信息。

```python
"""
基于LangGraph 1.0函数式API的短期记忆示例

本示例演示了如何在LangGraph函数式API中使用短期记忆功能，
展示了检查点机制和状态管理。

主要特性：
1. 使用InMemorySaver实现检查点存储
2. 使用@entrypoint装饰器定义带检查点的工作流入口点
3. 展示状态查看和历史记录功能
4. 演示线程状态的持久化和恢复
"""

from typing import List, Optional, Dict, Any
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import add_messages
import time

# 简单的累加器示例
@entrypoint(checkpointer=InMemorySaver())
def accumulate(n: int, *, previous: Optional[int] = None) -> entrypoint.final[int, int]:
    """
    累加器示例，展示如何解耦返回值和保存值

    参数:
        n: 当前输入数字
        previous: 之前的累加值

    返回:
        entrypoint.final对象，包含返回值和保存值
    """
    print(f"执行累加任务，输入: {n}")

    # 获取之前的值，如果没有则为0
    previous = previous or 0
    print(f"之前的累加值: {previous}")

    # 计算新的总和
    total = previous + n
    print(f"新的累加值: {total}")

    # 返回之前的值给调用者，但保存新的总和到检查点
    return entrypoint.final(value=previous, save=total)

def accumulate_demo():
    """累加器演示"""
    print("=== LangGraph 1.0 函数式API累加器演示 ===")

    # 配置工作流执行参数
    config = {"configurable": {"thread_id": "accumulate-thread"}}

    print("\n--- 第一次调用累加器 ---")
    result1 = accumulate.invoke(1, config=config)
    print(f"第一次调用结果: {result1}")

    print("\n--- 第二次调用累加器 ---")
    result2 = accumulate.invoke(2, config=config)
    print(f"第二次调用结果: {result2}")

    print("\n--- 第三次调用累加器 ---")
    result3 = accumulate.invoke(3, config=config)
    print(f"第三次调用结果: {result3}")

    print("\n--- 查看累加器线程状态 ---")
    # 查看当前线程状态
    current_state = accumulate.get_state(config)
    print(f"当前状态值: {current_state.values}")
    print(f"元数据: {current_state.metadata}")

    print("\n--- 查看累加器历史记录 ---")
    # 查看线程历史记录
    history = list(accumulate.get_state_history(config))
    print(f"历史记录条数: {len(history)}")

    for i, state in enumerate(history):
        print(f"\n历史状态 {i+1}:")
        print(f"  值: {state.values}")
        print(f"  创建时间: {state.created_at}")
        print(f"  步骤: {state.metadata.get('step', 'N/A')}")

# 状态管理示例
@entrypoint(checkpointer=InMemorySaver())
def state_manager(data: Dict[str, Any], *, previous: Optional[Dict[str, Any]] = None) -> entrypoint.final[Dict[str, Any], Dict[str, Any]]:
    """
    状态管理示例

    参数:
        data: 当前数据
        previous: 之前的状态

    返回:
        entrypoint.final对象，包含返回值和保存值
    """
    print(f"处理数据: {data}")

    # 如果有之前的状态，则合并
    if previous:
        print(f"之前状态: {previous}")
        # 合并状态
        new_state = {**previous, **data}
    else:
        new_state = data

    print(f"新状态: {new_state}")

    # 返回新状态给调用者，同时保存到检查点
    return entrypoint.final(value=new_state, save=new_state)

def state_management_demo():
    """状态管理演示"""
    print("\n\n=== 状态管理演示 ===")

    config = {"configurable": {"thread_id": "state-management-thread"}}

    # 第一次调用
    print("\n--- 第一次调用状态管理器 ---")
    data1 = {"name": "张三", "age": 25}
    result1 = state_manager.invoke(data1, config=config)
    print(f"第一次调用结果: {result1}")

    # 第二次调用
    print("\n--- 第二次调用状态管理器 ---")
    data2 = {"city": "北京", "occupation": "工程师"}
    result2 = state_manager.invoke(data2, config=config)
    print(f"第二次调用结果: {result2}")

    # 第三次调用
    print("\n--- 第三次调用状态管理器 ---")
    data3 = {"age": 26, "hobby": "编程"}
    result3 = state_manager.invoke(data3, config=config)
    print(f"第三次调用结果: {result3}")

    print("\n--- 查看状态管理线程状态 ---")
    current_state = state_manager.get_state(config)
    print(f"当前状态值: {current_state.values}")

    print("\n--- 查看状态管理历史记录 ---")
    history = list(state_manager.get_state_history(config))
    print(f"历史记录条数: {len(history)}")

    for i, state in enumerate(history):
        print(f"\n历史状态 {i+1}:")
        print(f"  值: {state.values}")
        print(f"  创建时间: {state.created_at}")
        print(f"  步骤: {state.metadata.get('step', 'N/A')}")

# 对话历史管理示例
@entrypoint(checkpointer=InMemorySaver())
def conversation_history(message: str, *, previous: Optional[List[str]] = None) -> entrypoint.final[str, List[str]]:
    """
    对话历史管理示例

    参数:
        message: 当前消息
        previous: 对话历史

    返回:
        entrypoint.final对象，包含返回值和保存值
    """
    print(f"收到消息: {message}")

    # 初始化历史记录
    history = previous or []

    print(f"当前历史记录: {history}")

    # 添加当前消息到历史记录
    updated_history = history + [message]

    # 生成回复（简单模拟）
    if len(updated_history) == 1:
        response = f"你好！我收到了你的消息: '{message}'"
    else:
        response = f"你之前说过: {', '.join(history[-2:])}。现在你说: '{message}'"

    print(f"生成回复: {response}")

    # 返回回复给调用者，保存更新后的历史记录
    return entrypoint.final(value=response, save=updated_history)

def conversation_demo():
    """对话历史演示"""
    print("\n\n=== 对话历史管理演示 ===")

    config = {"configurable": {"thread_id": "conversation-thread"}}

    # 第一轮对话
    print("\n--- 第一轮对话 ---")
    message1 = "你好，我是李四"
    response1 = conversation_history.invoke(message1, config=config)
    print(f"用户: {message1}")
    print(f"AI: {response1}")

    # 第二轮对话
    print("\n--- 第二轮对话 ---")
    message2 = "我想了解一下人工智能"
    response2 = conversation_history.invoke(message2, config=config)
    print(f"用户: {message2}")
    print(f"AI: {response2}")

    # 第三轮对话
    print("\n--- 第三轮对话 ---")
    message3 = "能推荐一些学习资源吗？"
    response3 = conversation_history.invoke(message3, config=config)
    print(f"用户: {message3}")
    print(f"AI: {response3}")

    print("\n--- 查看对话历史线程状态 ---")
    current_state = conversation_history.get_state(config)
    print(f"当前状态值: {current_state.values}")

    print("\n--- 查看对话历史记录 ---")
    history = list(conversation_history.get_state_history(config))
    print(f"历史记录条数: {len(history)}")

    for i, state in enumerate(history):
        print(f"\n历史状态 {i+1}:")
        print(f"  值: {state.values}")
        print(f"  创建时间: {state.created_at}")
        print(f"  步骤: {state.metadata.get('step', 'N/A')}")

# 复杂状态管理示例
@entrypoint(checkpointer=InMemorySaver())
def complex_state_manager(updates: Dict[str, Any], *, previous: Optional[Dict[str, Any]] = None) -> entrypoint.final[Dict[str, Any], Dict[str, Any]]:
    """
    复杂状态管理示例

    参数:
        updates: 状态更新
        previous: 当前状态

    返回:
        entrypoint.final对象，包含返回值和保存值
    """
    print(f"收到状态更新: {updates}")

    # 初始化状态
    if previous is None:
        previous = {
            "user_info": {},
            "preferences": {},
            "interactions": 0,
            "last_updated": None
        }

    print(f"当前状态: {previous}")

    # 更新用户信息
    if "user_info" in updates:
        previous["user_info"].update(updates["user_info"])

    # 更新偏好设置
    if "preferences" in updates:
        previous["preferences"].update(updates["preferences"])

    # 增加交互次数
    previous["interactions"] += 1

    # 更新时间戳
    previous["last_updated"] = time.time()

    # 生成状态报告
    report = {
        "message": "状态更新成功",
        "interactions": previous["interactions"],
        "user_name": previous["user_info"].get("name", "未知用户")
    }

    print(f"更新后状态: {previous}")
    print(f"生成报告: {report}")

    # 返回报告给调用者，保存完整状态
    return entrypoint.final(value=report, save=previous)

def complex_state_demo():
    """复杂状态管理演示"""
    print("\n\n=== 复杂状态管理演示 ===")

    config = {"configurable": {"thread_id": "complex-state-thread"}}

    # 第一次状态更新
    print("\n--- 第一次状态更新 ---")
    update1 = {
        "user_info": {"name": "王五", "email": "wangwu@example.com"},
        "preferences": {"theme": "dark", "language": "zh-CN"}
    }
    result1 = complex_state_manager.invoke(update1, config=config)
    print(f"更新内容: {update1}")
    print(f"返回结果: {result1}")

    # 第二次状态更新
    print("\n--- 第二次状态更新 ---")
    update2 = {
        "preferences": {"notifications": True},
        "user_info": {"age": 30}
    }
    result2 = complex_state_manager.invoke(update2, config=config)
    print(f"更新内容: {update2}")
    print(f"返回结果: {result2}")

    # 第三次状态更新
    print("\n--- 第三次状态更新 ---")
    update3 = {
        "user_info": {"location": "上海"},
        "preferences": {"theme": "light"}
    }
    result3 = complex_state_manager.invoke(update3, config=config)
    print(f"更新内容: {update3}")
    print(f"返回结果: {result3}")

    print("\n--- 查看复杂状态线程状态 ---")
    current_state = complex_state_manager.get_state(config)
    print(f"当前状态值: {current_state.values}")

    print("\n--- 查看复杂状态历史记录 ---")
    history = list(complex_state_manager.get_state_history(config))
    print(f"历史记录条数: {len(history)}")

    for i, state in enumerate(history):
        print(f"\n历史状态 {i+1}:")
        print(f"  值: {state.values}")
        print(f"  创建时间: {state.created_at}")
        print(f"  步骤: {state.metadata.get('step', 'N/A')}")

if __name__ == "__main__":
    # 执行所有演示
    accumulate_demo()
    state_management_demo()
    conversation_demo()
    complex_state_demo()
```

## 5.10 长期记忆

长期记忆允许跨不同的线程 ID存储信息。这对于在一次对话中了解特定用户的信息并在另一次对话中使用该信息可能很有用。

```python
"""
基于LangGraph 1.0函数式API的长期记忆示例

本示例演示了如何在LangGraph函数式API中实现长期记忆功能，
展示了跨不同线程ID存储信息的能力。

主要特性：
1. 使用共享存储实现长期记忆
2. 跨会话保持用户信息
3. 使用@entrypoint装饰器定义工作流入口点
4. 演示多线程ID间的信息共享
"""

from typing import Dict, List, Optional
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver
import time
import json

# 模拟长期记忆存储（在实际应用中可能是数据库或外部存储）
class LongTermMemoryStore:
    """长期记忆存储类"""
    def __init__(self):
        self.storage: Dict[str, Dict] = {}

    def save_user_info(self, user_id: str, info: Dict) -> None:
        """
        保存用户信息到长期记忆

        参数:
            user_id: 用户ID
            info: 用户信息字典
        """
        print(f"保存用户 {user_id} 的信息到长期记忆: {info}")
        if user_id not in self.storage:
            self.storage[user_id] = {}
        self.storage[user_id].update(info)

    def get_user_info(self, user_id: str) -> Dict:
        """
        从长期记忆获取用户信息

        参数:
            user_id: 用户ID

        返回:
            用户信息字典
        """
        info = self.storage.get(user_id, {})
        print(f"从长期记忆获取用户 {user_id} 的信息: {info}")
        return info

    def list_users(self) -> List[str]:
        """
        列出所有用户

        返回:
            用户ID列表
        """
        return list(self.storage.keys())

# 全局长期记忆存储实例
long_term_memory = LongTermMemoryStore()

@task
def extract_user_info(message: str) -> Dict:
    """
    从消息中提取用户信息的任务

    参数:
        message: 用户消息

    返回:
        提取的用户信息字典
    """
    print(f"从消息中提取用户信息: {message}")

    user_info = {}

    # 简单的信息提取逻辑
    if "我叫" in message or "我是" in message:
        if "我叫" in message:
            name_start = message.find("我叫") + 2
        else:
            name_start = message.find("我是") + 2

        # 提取到下一个标点符号或字符串结尾
        name_end = len(message)
        for i in range(name_start, len(message)):
            if message[i] in [",", "，", ".", "。", "!", "！", "?", "？"]:
                name_end = i
                break
        name = message[name_start:name_end].strip()
        if name:  # 只有非空名称才保存
            user_info["name"] = name

    if "岁" in message:
        # 查找年龄数字
        age_pos = message.find("岁")
        # 向前查找数字
        age_str = ""
        for i in range(age_pos - 1, -1, -1):
            if message[i].isdigit():
                age_str = message[i] + age_str
            else:
                break
        if age_str and age_str.isdigit():
            user_info["age"] = int(age_str)

    if "来自" in message:
        location_start = message.find("来自") + 2
        # 提取到下一个标点符号或字符串结尾
        location_end = len(message)
        for i in range(location_start, len(message)):
            if message[i] in [",", "，", ".", "。", "!", "！", "?", "？"]:
                location_end = i
                break
        location = message[location_start:location_end].strip()
        if location:  # 只有非空位置才保存
            user_info["location"] = location

    print(f"提取到的用户信息: {user_info}")
    return user_info

@task
def generate_response(user_id: str, message: str, user_info: Dict) -> str:
    """
    生成回复的任务

    参数:
        user_id: 用户ID
        message: 用户消息
        user_info: 用户信息

    返回:
        生成的回复
    """
    print(f"为用户 {user_id} 生成回复，消息: {message}，用户信息: {user_info}")

    # 根据用户信息生成个性化回复
    if "你好" in message or "hello" in message.lower():
        if user_info.get("name"):
            response = f"你好，{user_info['name']}！很高兴再次见到你。"
        else:
            response = "你好！我是AI助手。能告诉我你的名字吗？"
    elif "我叫" in message or "我是" in message:
        name = user_info.get("name", "朋友")
        response = f"很高兴认识你，{name}！有什么我可以帮助你的吗？"
    elif "再见" in message or "bye" in message.lower():
        name = user_info.get("name", "朋友")
        response = f"再见，{name}！期待下次与你交流。"
    else:
        # 基于用户信息的个性化回复
        info_parts = []
        if user_info.get("name"):
            info_parts.append(f"名字是{user_info['name']}")
        if user_info.get("age"):
            info_parts.append(f"年龄是{user_info['age']}岁")
        if user_info.get("location"):
            info_parts.append(f"来自{user_info['location']}")

        if info_parts:
            info_summary = "，而且我知道你" + "，".join(info_parts)
            response = f"我理解你的问题。{info_summary}。让我来帮助你解答。"
        else:
            response = "我理解你的问题。让我来帮助你解答。"

    print(f"生成的回复: {response}")
    return response

# 检查点保存器
checkpointer = InMemorySaver()

@entrypoint(checkpointer=checkpointer)
def long_term_memory_chat(inputs: Dict, *, previous_context: Optional[Dict] = None) -> Dict:
    """
    具有长期记忆的聊天工作流

    参数:
        inputs: 包含user_id和message的字典
        previous_context: 之前的上下文信息（来自检查点）

    返回:
        包含回复和更新后用户信息的字典
    """
    user_id = inputs["user_id"]
    message = inputs["message"]

    print(f"\n=== 启动长期记忆聊天工作流 ===")
    print(f"用户ID: {user_id}")
    print(f"消息: {message}")
    print(f"之前的上下文: {previous_context}")

    # 从长期记忆获取用户信息
    stored_user_info = long_term_memory.get_user_info(user_id)

    # 合并存储的用户信息和之前的上下文
    current_user_info = {}
    if stored_user_info:
        current_user_info.update(stored_user_info)
    if previous_context:
        current_user_info.update(previous_context)

    print(f"当前用户信息: {current_user_info}")

    # 提取用户信息
    extracted_info = extract_user_info(message).result()

    # 更新用户信息
    if extracted_info:
        current_user_info.update(extracted_info)
        # 保存到长期记忆
        long_term_memory.save_user_info(user_id, current_user_info)

    # 生成回复
    response = generate_response(user_id, message, current_user_info).result()

    # 返回回复和更新后的用户信息
    result = {
        "user_id": user_id,
        "message": message,
        "response": response,
        "user_info": current_user_info
    }

    print(f"工作流结果: {result}")

    # 保存用户信息到检查点（短期记忆）
    return entrypoint.final(value=result, save=current_user_info)

def conversation_session_1():
    """第一次对话会话"""
    print("=== 第一次对话会话 ===")

    user_id = "user_001"
    config = {"configurable": {"thread_id": "session_1"}}

    # 第一条消息
    print("\n--- 第一条消息 ---")
    message1 = "你好，我叫张三，来自北京。"
    result1 = long_term_memory_chat.invoke({"user_id": user_id, "message": message1}, config=config)
    print(f"用户: {message1}")
    print(f"AI: {result1['response']}")
    print(f"当前用户信息: {result1['user_info']}")

    # 第二条消息
    print("\n--- 第二条消息 ---")
    message2 = "我今年25岁了。"
    result2 = long_term_memory_chat.invoke({"user_id": user_id, "message": message2}, config=config)
    print(f"用户: {message2}")
    print(f"AI: {result2['response']}")
    print(f"当前用户信息: {result2['user_info']}")

def conversation_session_2():
    """第二次对话会话（不同的线程ID）"""
    print("\n\n=== 第二次对话会话（不同线程ID） ===")

    user_id = "user_001"  # 相同的用户ID
    config = {"configurable": {"thread_id": "session_2"}}  # 不同的线程ID

    # 第一条消息
    print("\n--- 第一条消息 ---")
    message1 = "你好！"
    result1 = long_term_memory_chat.invoke({"user_id": user_id, "message": message1}, config=config)
    print(f"用户: {message1}")
    print(f"AI: {result1['response']}")
    print(f"当前用户信息: {result1['user_info']}")

    # 第二条消息
    print("\n--- 第二条消息 ---")
    message2 = "再见！"
    result2 = long_term_memory_chat.invoke({"user_id": user_id, "message": message2}, config=config)
    print(f"用户: {message2}")
    print(f"AI: {result2['response']}")
    print(f"当前用户信息: {result2['user_info']}")

def conversation_session_3():
    """第三次对话会话（新用户）"""
    print("\n\n=== 第三次对话会话（新用户） ===")

    user_id = "user_002"  # 新的用户ID
    config = {"configurable": {"thread_id": "session_3"}}

    # 第一条消息
    print("\n--- 第一条消息 ---")
    message1 = "你好，我是李四，来自上海。"
    result1 = long_term_memory_chat.invoke({"user_id": user_id, "message": message1}, config=config)
    print(f"用户: {message1}")
    print(f"AI: {result1['response']}")
    print(f"当前用户信息: {result1['user_info']}")

def demonstrate_long_term_memory():
    """演示长期记忆功能"""
    print("=== 长期记忆功能演示 ===")

    print("\n当前长期记忆中的用户:")
    users = long_term_memory.list_users()
    for user_id in users:
        user_info = long_term_memory.get_user_info(user_id)
        print(f"  {user_id}: {user_info}")

def multi_user_demo():
    """多用户演示"""
    print("\n\n=== 多用户演示 ===")

    # 用户1
    print("\n--- 用户1对话 ---")
    user1_id = "user_003"
    config1 = {"configurable": {"thread_id": "user1_session"}}
    message1 = "你好，我是王五，28岁。"
    result1 = long_term_memory_chat.invoke({"user_id": user1_id, "message": message1}, config=config1)
    print(f"用户1: {message1}")
    print(f"AI: {result1['response']}")

    # 用户2
    print("\n--- 用户2对话 ---")
    user2_id = "user_004"
    config2 = {"configurable": {"thread_id": "user2_session"}}
    message2 = "你好，我是赵六，来自深圳。"
    result2 = long_term_memory_chat.invoke({"user_id": user2_id, "message": message2}, config=config2)
    print(f"用户2: {message2}")
    print(f"AI: {result2['response']}")

    # 用户1再次对话
    print("\n--- 用户1再次对话 ---")
    message3 = "再见！"
    result3 = long_term_memory_chat.invoke({"user_id": user1_id, "message": message3}, config=config1)
    print(f"用户1: {message3}")
    print(f"AI: {result3['response']}")

    # 用户2再次对话
    print("\n--- 用户2再次对话 ---")
    message4 = "我今年30岁了。"
    result4 = long_term_memory_chat.invoke({"user_id": user2_id, "message": message4}, config=config2)
    print(f"用户2: {message4}")
    print(f"AI: {result4['response']}")

def check_memory_status():
    """检查内存状态"""
    print("\n\n=== 最终内存状态 ===")

    print("\n长期记忆存储内容:")
    users = long_term_memory.list_users()
    if users:
        for user_id in users:
            user_info = long_term_memory.get_user_info(user_id)
            print(f"  {user_id}: {user_info}")
    else:
        print("  没有存储的用户信息")

    print("\n检查点状态:")
    # 检查各个会话的状态
    sessions = ["session_1", "session_2", "session_3", "user1_session", "user2_session"]
    for session in sessions:
        try:
            config = {"configurable": {"thread_id": session}}
            state = long_term_memory_chat.get_state(config)
            if state.values:
                print(f"  {session}: {state.values}")
            else:
                print(f"  {session}: 无状态")
        except Exception as e:
            print(f"  {session}: 无法获取状态 ({e})")

if __name__ == "__main__":
    # 执行演示
    conversation_session_1()
    conversation_session_2()
    conversation_session_3()
    demonstrate_long_term_memory()
    multi_user_demo()
    check_memory_status()
```

## 5.11 常见陷阱及解决方法

### 5.11.1 处理副作用

在LangGraph的工作流中，当工作流被中断并恢复时，如果副作用直接写在工作流中而不是封装在任务里，这些副作用会被重复执行，可能导致：

- 文件被重复写入或覆盖
- 邮件被重复发送
- 数据库记录被重复创建

正确处理方式：

将副作用封装在@task装饰的函数中，这样即使工作流被中断并恢复，任务也不会被重复执行。

```python
"""
基于LangGraph 1.0函数式API的副作用处理简单示例

这个示例更展示了如何正确封装副作用。
"""

from langgraph.func import entrypoint, task
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver

# 正确的方式：将副作用封装在task中
@task
def write_to_file():
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write("Side effect executed")
    return "文件写入完成"

@entrypoint(checkpointer=InMemorySaver())
def my_workflow(inputs: dict) -> dict:
    # 正确的方式：副作用被封装在任务中
    result = write_to_file().result()
    value = interrupt("question")
    return {
        "file_result": result,
        "user_response": value
    }

# 错误的方式：直接在工作流中执行副作用
@entrypoint(checkpointer=InMemorySaver())
def my_incorrect_workflow(inputs: dict) -> dict:
    # 错误的方式：副作用直接包含在工作流中
    # 当恢复工作流时，会再次执行这个副作用
    with open("output_incorrect.txt", "w", encoding="utf-8") as f:
        f.write("Side effect executed")
    value = interrupt("question")
    return {
        "warning": "副作用会重复执行",
        "user_response": value
    }

def demo():
    """演示正确和不正确的副作用处理方式"""
    print("=== 副作用处理演示 ===\n")

    # 正确方式演示
    print("1. 正确的副作用处理方式:")
    config = {"configurable": {"thread_id": "correct-demo"}}

    for event in my_workflow.stream({"input": "test"}, config):
        print(f"   事件: {event}")

    # 恢复执行
    for event in my_workflow.stream(Command(resume="answer"), config):
        print(f"   恢复事件: {event}")

    print("\n2. 不正确的副作用处理方式:")
    config2 = {"configurable": {"thread_id": "incorrect-demo"}}

    for event in my_incorrect_workflow.stream({"input": "test"}, config2):
        print(f"   事件: {event}")

    # 恢复执行（副作用会重复执行）
    for event in my_incorrect_workflow.stream(Command(resume="answer"), config2):
        print(f"   恢复事件: {event}")
        print("   注意：文件会被重复写入！")

if __name__ == "__main__":
    demo()
```

### 5.11.2 非确定性控制流

每次运行结果可能不同的操作（如获取当前时间、随机数）需封装在任务中，确保恢复时返回相同结果。若不封装，恢复时可能产生不同结果，影响工作流正确性。例如，工作流用当前时间决定执行哪个任务，不封装在任务中会导致不同时间运行结果不同。

```python
"""
基于LangGraph 1.0函数式API的非确定性控制流简单示例

这个示例说明如何正确处理非确定性操作。
"""

import time
import random
from langgraph.func import entrypoint, task
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver

# 模拟耗时任务
@task
def slow_task(task_id: int) -> str:
    """模拟耗时任务"""
    return f"任务 {task_id} 完成"

# 正确的方式：将非确定性操作封装在task中
@task
def get_time() -> float:
    """获取当前时间的任务"""
    return time.time()

# 不正确的非确定性处理方式
@entrypoint(checkpointer=InMemorySaver())
def my_incorrect_workflow(inputs: dict) -> dict:
    """不正确处理时间的工作流"""
    t0 = inputs["t0"]
    # 错误：直接在工作流中获取时间
    t1 = time.time()  # 恢复时会重新获取时间，可能导致不同结果

    delta_t = t1 - t0

    if delta_t > 1:
        result = slow_task(1).result()
        value = interrupt("question")
    else:
        result = slow_task(2).result()
        value = interrupt("question")

    return {
        "result": result,
        "value": value
    }

# 正确的非确定性处理方式
@entrypoint(checkpointer=InMemorySaver())
def my_correct_workflow(inputs: dict) -> dict:
    """正确处理时间的工作流"""
    t0 = inputs["t0"]
    # 正确：将获取时间的操作封装在任务中
    t1 = get_time().result()  # 恢复时会返回相同的时间值

    delta_t = t1 - t0

    if delta_t > 1:
        result = slow_task(1).result()
        value = interrupt("question")
    else:
        result = slow_task(2).result()
        value = interrupt("question")

    return {
        "result": result,
        "value": value
    }

def demo():
    """演示正确和不正确的非确定性处理方式"""
    print("=== 非确定性控制流处理演示 ===\n")

    # 正确方式演示
    print("1. 正确的非确定性处理方式:")
    config = {"configurable": {"thread_id": "correct-demo"}}
    inputs = {"t0": time.time()}

    for event in my_correct_workflow.stream(inputs, config):
        print(f"   事件: {event}")

    # 恢复执行
    for event in my_correct_workflow.stream(Command(resume="answer"), config):
        print(f"   恢复事件: {event}")

    print("\n2. 不正确的非确定性处理方式:")
    config2 = {"configurable": {"thread_id": "incorrect-demo"}}
    inputs2 = {"t0": time.time()}

    for event in my_incorrect_workflow.stream(inputs2, config2):
        print(f"   事件: {event}")

    # 恢复执行（非确定性操作会重新执行）
    for event in my_incorrect_workflow.stream(Command(resume="answer"), config2):
        print(f"   恢复事件: {event}")
        print("   注意：时间会被重新获取，可能导致不同分支执行！")

if __name__ == "__main__":
    demo()
```