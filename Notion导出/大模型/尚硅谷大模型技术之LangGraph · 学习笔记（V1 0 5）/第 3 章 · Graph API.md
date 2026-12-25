# 第 3 章 · Graph API

> [!note]
> 🎯 **本章导读**：本章系统讲解 Graph API：State/Reducer、Nodes、Edges、Send、Command、Runtime Context、可视化与 Async 异步编程。

从核心来看，LangGraph 将智能体工作流建模为图。你可以使用三个关键组件来定义智能体的行为：

#### （1）State：一种共享数据结构，用于表示应用程序的当前快照。它可以是任何数据类型，但通常使用共享状态模式来定义。

#### （2）Nodes：对智能体逻辑进行编码的函数。它们接收当前状态作为输入，执行一些计算或副作用，并返回更新后的状态。

#### （3）Edges：根据当前状态确定下一个要执行的Node的函数。它们可以是条件分支或固定转换。

**节点执行工作，边指示下一步该做什么。**通过组合Nodes和Edges，可以创建复杂的、循环的工作流，这些工作流会随着时间推移不断演化状态。不过，真正的强大之处在于LangGraph对该状态的管理方式。Nodes和Edges只不过是函数——它们可以包含大语言模型，或者仅仅是一些传统代码。

StateGraph类是要使用的主要图类。它由用户定义的State对象进行参数化。

要构建图，首先需要定义状态，然后添加节点和边，接着进行编译。

## 3.1 State

定义图时，首先要做的是定义图的State。State由图的schema以及reducer函数组成，其中reducer函数指定了如何对状态进行更新。State的schema将作为图中所有Nodes和Edges的输入模式，它可以是TypedDict或Pydantic模型。所有Nodes都会发出对State的更新，然后使用指定的reducer函数应用这些更新。

### 3.1.1 Schema

指定图的架构的主要方式是使用TypedDict。如果想在状态中提供默认值，请使用dataclass。

LangGraph 中 state_schema、input_schema 和 output_schema 这三个概念是用于管理图状态的不同方面：

![langgraph-image2.webp](../../attachments/a1b7d4ed-1b87-4c8d-bd82-3111a067605a/langgraph-image2.webp)

#### 1）state_schema

这是图的完整内部状态，包含了所有节点可能读写的字段，必须指定，不能为空。

特点：

- 是图的"全局状态空间"
- 所有节点都可以访问和写入这个 schema 中的任何字段

#### 2）input_schema

定义图接受什么输入，是 state_schema 的子集

特点：

- 可选参数，如果不指定，默认等于 state_schema
- 限制图的输入接口，只能传入这些字段
- 是 state_schema 的子集或相等

#### 3）output_schema

定义图返回什么输出，是 state_schema 的子集

特点：

- 可选参数，如果不指定，默认等于 state_schema
- 限制图的输出接口，只返回这些字段
- 是 state_schema 的子集或相等

下图中展示了一个**输入输出状态分离**的图结构示例，其中OverallState为该图的主状态，其中包含了InputState和OutputState作为子输入和输出状态，用于被读取和被写入。OverallState继承了InputState和OutputState中所有的状态信息。

![langgraph-image3.webp](../../attachments/fe529016-7756-460f-a84f-801eca9ac2e4/langgraph-image3.webp)

下图中展示了一个**私有状态传递**的图结构，OverallState为图中的主状态，其中node_1接收OverallState，将输出写入到私有状态Node1Output中的private_data字段中。但此时图中的主状态并没有该字段，于是将private_data字段与对应的数据构成的kv对暂存到RAM中。在进入下一个节点node_2的时候，接收参数为Node2Input中的同名字段private_data。图的管理行为会提取出该字段，并在暂存区寻找有无对应的字段，发现存在，对private_data进行消费，并将node_1赋的值传递到node_2中，在进行了消费之后销毁内存中的该字段，实现私有字段的传递。

![langgraph-image4.webp](../../attachments/214d252f-76aa-4a4d-96fa-c6837c51298b/langgraph-image4.webp)

```python
"""
LangGraph 图输入输出模式和私有状态传递演示

该演示展示了：
1. 如何定义图的输入和输出模式
2. 如何在节点间传递私有状态
"""

from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict

# 定义输入状态模式
class InputState(TypedDict):
    question: str

# 定义输出状态模式
class OutputState(TypedDict):
    answer: str

# 定义整体状态模式，结合输入和输出
class OverallState(InputState, OutputState):
    pass

# 定义处理节点
def answer_node(state: InputState):
    """
    处理输入并生成答案的节点

    Args:
        state: 输入状态

    Returns:
        dict: 包含答案的字典
    """
    print(f"执行 answer_node 节点:")
    print(f"  输入: {state}")

    # 示例答案
    answer = "再见" if "bye" in state["question"].lower() else "你好"
    result = {"answer": answer, "question": state["question"]}

    print(f"  输出: {result}")
    return result

# 定义整体状态（这是在节点间共享的公共状态）
class OverallStatePrivate(TypedDict):
    a: str

# node_1 的输出包含不属于整体状态的私有数据
class Node1Output(TypedDict):
    private_data: str

# 私有数据仅在 node_1 和 node_2 之间共享
def node_1(state: OverallStatePrivate) -> Node1Output:
    """
    第一个节点，生成私有数据

    Args:
        state: 整体状态

    Returns:
        dict: 包含私有数据的字典
    """
    output = {"private_data": "由 node_1 设置"}
    print(f"进入 node_1 节点:")
    print(f"  输入: {state}")
    print(f"  返回: {output}")
    return output

# 节点2的输入只请求node_1之后可用的私有数据
class Node2Input(TypedDict):
    private_data: str

def node_2(state: Node2Input) -> OverallStatePrivate:
    """
    第二个节点，可以访问node_1的私有数据

    Args:
        state: 包含私有数据的输入状态

    Returns:
        dict: 更新的整体状态
    """
    output = {"a": "由 node_2 设置"}
    print(f"进入 node_2 节点:")
    print(f"  输入: {state}")
    print(f"  返回: {output}")
    return output

# 节点3只能访问整体状态（无法访问node_1的私有数据）
def node_3(state: OverallStatePrivate) -> OverallStatePrivate:
    """
    第三个节点，只能访问整体状态

    Args:
        state: 整体状态

    Returns:
        dict: 更新的整体状态
    """
    output = {"a": "由 node_3 设置"}
    print(f"进入 node_3 节点:")
    print(f"  输入: {state}")
    print(f"  返回: {output}")
    return output

def demo_input_output_schema():
    """演示输入输出模式"""
    print("=== 演示输入输出模式 ===")

    # 使用指定的输入和输出模式构建图
    builder = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
    builder.add_node("answer_node", answer_node)  # 添加答案节点
    builder.add_edge(START, "answer_node")  # 定义起始边
    builder.add_edge("answer_node", END)  # 定义结束边
    graph = builder.compile()  # 编译图

    # 使用输入调用图并打印结果
    result = graph.invoke({"question": "你好"})
    print(f"图调用结果: {result}")

    print()

def demo_private_state():
    """演示私有状态传递"""
    print("=== 演示私有状态传递 ===")

    # 连接节点序列
    # node_2 接受来自 node_1 的私有数据，而
    # node_3 看不到来自 node_1 的私有数据
    builder = StateGraph(OverallStatePrivate).add_sequence([node_1, node_2, node_3])
    builder.add_edge(START, "node_1")
    graph = builder.compile()

    # 使用初始状态调用图
    response = graph.invoke({
        "a": "在开始时设置",
    })

    print()
    print(f"图调用的输出: {response}")
    print()

def main():
    """主函数"""
    print("=== LangGraph 图输入输出模式和私有状态传递演示 ===\\n")

    # 演示输入输出模式
    demo_input_output_schema()

    # 演示私有状态传递
    demo_private_state()

    print("=== 演示完成 ===")

if __name__ == "__main__":
    main()
```

### 3.1.2 Reducer

reducer是理解节点更新如何应用于State的关键，State中的每个键都有其独立的reducer函数。每个node的返回值中的每个key与全局state_schema中对应的key进行合并更新，具体更新逻辑取决于每个key指定的reducer函数。

Reducer常用函数有以下几种：

- 默认行为：未指定Reducer时使用覆盖更新
- add_messages：用于消息列表追加
- operator.add：用于列表追加或数值累加
- operator.mul：用于数值相乘
- 自定义Reducer：支持用户自定义合并逻辑

#### 3.1.2.1 默认覆盖

如果未明确指定reducer函数，则默认对该键的更新是覆盖行为。

![langgraph-image5.webp](../../attachments/d3e48f97-5195-42f9-b704-9bd6c868ef76/langgraph-image5.webp)

```python
"""
LangGraph Reducer函数演示 - 默认Reducer（覆盖更新）
"""

from typing import List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 1. 默认Reducer（覆盖更新）
class DefaultReducerState(TypedDict):
    foo: int
    bar: List[str]

def node_default_1(state: DefaultReducerState) -> dict:
    return {"foo": 2}

def node_default_2(state: DefaultReducerState) -> dict:
    return {"bar": ["bye"]}

def run_demo():
    print("1. 默认Reducer（覆盖更新）演示:")
    builder = StateGraph(DefaultReducerState)
    builder.add_node("node1", node_default_1)
    builder.add_node("node2", node_default_2)
    builder.add_edge(START, "node1")
    builder.add_edge("node1", "node2")
    builder.add_edge("node2", END)
    graph = builder.compile()

    result = graph.invoke({"foo": 1, "bar": ["hi"]})
    print(f"初始状态: {{'foo': 1, 'bar': ['hi']}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 3.1.2.2 add_messages

专门用于处理消息列表，当使用 add_messages时，消息会被转换为 LangChain 的消息对象（如 HumanMessage、AIMessage 等）。

![langgraph-image6.webp](../../attachments/be1088f7-1816-467e-b4ae-bf7075ddc33e/langgraph-image6.webp)

```python
"""
LangGraph Reducer函数演示 - add_messages Reducer（消息列表专用）
"""

from typing import Annotated, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

# 2. add_messages Reducer（消息列表专用）
class AddMessagesState(TypedDict):
    messages: Annotated[List, add_messages]

def chat_node_1(state: AddMessagesState) -> dict:
    return {"messages": [("assistant", "Hello from node 1")]}

def chat_node_2(state: AddMessagesState) -> dict:
    return {"messages": [("assistant", "Hello from node 2")]}

def run_demo():
    print("2. add_messages Reducer（消息列表专用）演示:")
    builder = StateGraph(AddMessagesState)
    builder.add_node("chat1", chat_node_1)
    builder.add_node("chat2", chat_node_2)
    builder.add_edge(START, "chat1")
    builder.add_edge(START, "chat2")  # 并行执行
    builder.add_edge("chat1", END)
    builder.add_edge("chat2", END)
    graph = builder.compile()

    result = graph.invoke({"messages": [("user", "Hi there!")]})
    print(f"初始状态: {{'messages': [('user', 'Hi there!')]}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 3.1.2.3 operator.add

将元素追加到现有元素中，支持列表、字符串、数值类型的追加。

![langgraph-image7.webp](../../attachments/d5b1b2f9-41e5-455a-bfc3-d041734e4129/langgraph-image7.webp)

#### 1）列表追加

```python
"""
LangGraph Reducer函数演示 - operator.add Reducer（列表追加）
"""

import operator
from typing import Annotated, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 3. operator.add Reducer（列表追加）
class ListAddState(TypedDict):
    data: Annotated[List[int], operator.add]

def producer_1(state: ListAddState) -> dict:
    return {"data": [1, 2]}

def producer_2(state: ListAddState) -> dict:
    return {"data": [3, 4]}

def run_demo():
    print("3.1 operator.add Reducer（列表追加）演示:")
    builder = StateGraph(ListAddState)
    builder.add_node("producer1", producer_1)
    builder.add_node("producer2", producer_2)
    builder.add_edge(START, "producer1")
    builder.add_edge(START, "producer2")  # 并行执行
    builder.add_edge("producer1", END)
    builder.add_edge("producer2", END)
    graph = builder.compile()

    result = graph.invoke({"data": [0]})
    print(f"初始状态: {{'data': [0]}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 2）字符串连接

![langgraph-image8.webp](../../attachments/0bcb33ea-a7a4-4f91-9bd9-d70b64a749ea/langgraph-image8.webp)

```python
"""
LangGraph Reducer函数演示 - 字符串连接Reducer
"""

import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 6. 字符串连接Reducer
class StringConcatState(TypedDict):
    text: Annotated[str, operator.add]

def add_text_1(state: StringConcatState) -> dict:
    return {"text": "Hello "}

def add_text_2(state: StringConcatState) -> dict:
    return {"text": "World!"}

def run_demo():
    print("3.2 字符串连接Reducer演示:")
    builder = StateGraph(StringConcatState)
    builder.add_node("add_text_1", add_text_1)
    builder.add_node("add_text_2", add_text_2)
    builder.add_edge(START, "add_text_1")
    builder.add_edge(START, "add_text_2")  # 并行执行
    builder.add_edge("add_text_1", END)
    builder.add_edge("add_text_2", END)
    graph = builder.compile()

    result = graph.invoke({"text": "Say: "})
    print(f"初始状态: {{'text': 'Say: '}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 3）数值累加

![langgraph-image9.webp](../../attachments/86b6a755-2e3b-4069-a45a-417009ef37c7/langgraph-image9.webp)

```python
"""
LangGraph Reducer函数演示 - 数值累加Reducer
"""

import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 7. 数值累加Reducer
class NumberAddState(TypedDict):
    count: Annotated[int, operator.add]

def increment_1(state: NumberAddState) -> dict:
    return {"count": 5}

def increment_2(state: NumberAddState) -> dict:
    return {"count": 3}

def run_demo():
    print("3.3 数值累加Reducer演示:")
    builder = StateGraph(NumberAddState)
    builder.add_node("increment_1", increment_1)
    builder.add_node("increment_2", increment_2)
    builder.add_edge(START, "increment_1")
    builder.add_edge(START, "increment_2")  # 并行执行
    builder.add_edge("increment_1", END)
    builder.add_edge("increment_2", END)
    graph = builder.compile()

    result = graph.invoke({"count": 10})
    print(f"初始状态: {{'count': 10}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 3.1.2.4 operator.mul

用于数值字段的相乘操作，官方设计上存在缺陷。

```python
"""
LangGraph Reducer函数演示 - operator.mul Reducer（数值相乘）
"""

import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 4. operator.mul Reducer（数值相乘）
class MultiplyState(TypedDict):
    factor: Annotated[float, operator.mul]

def multiplier(state: MultiplyState) -> dict:
    return {"factor": 2.0}

def run_demo():
    """
    ！！！operator.mul实际使用上，官方设计存在bug：！！！
    在执行初始阶段（我们定义的第一个node前），会默认调用一次reducer（后面自定义reducer案例中进行了打印验证），用默认值与invoke传递的值进行计算：
    此案例中，invoke中传递了一个默认值5.0，由于会默认调用一次reducer，执行的计算是： 0.0（float默认值） * 5.0(invoke传递的初始值) = 0.0
    导致后续乘法结果一直都是0

    解决方案： 使用自定义reducer
    """
    print("4. operator.mul Reducer（数值相乘）演示:")
    builder = StateGraph(MultiplyState)
    builder.add_node("multiplier", multiplier)
    builder.add_edge(START, "multiplier")
    builder.add_edge("multiplier", END)
    graph = builder.compile()

    result = graph.invoke({"factor": 5.0})
    print(f"初始状态: {{'factor': 5.0}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    run_demo()
```

#### 3.1.2.5 自定义Reducer函数

#### 1）案例一

![langgraph-image10.webp](../../attachments/5af34937-2f6b-48f8-8fdd-2197b27a108b/langgraph-image10.webp)

```python
"""
LangGraph Reducer函数演示 - 自定义Reducer函数
"""

from typing import Annotated, Dict, Any
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 5. 自定义Reducer函数
def custom_reducer(current_value: Dict[str, Any], new_value: Dict[str, Any]) -> Dict[str, Any]:
    """合并两个字典，新值会覆盖旧值，但保留旧值中不存在的键"""
    result = current_value.copy()
    result.update(new_value)
    return result

class CustomReducerState(TypedDict):
    metadata: Annotated[Dict[str, Any], custom_reducer]

def update_metadata(state: CustomReducerState) -> dict:
    return {"metadata": {"timestamp": "2025-01-01", "version": "1.0"}}

def run_demo():
    print("5. 自定义Reducer演示:")
    builder = StateGraph(CustomReducerState)
    builder.add_node("update_metadata", update_metadata)
    builder.add_edge(START, "update_metadata")
    builder.add_edge("update_metadata", END)
    graph = builder.compile()

    result = graph.invoke({"metadata": {"user_id": "123", "session": "abc"}})
    print(f"初始状态: {{'metadata': {{'user_id': '123', 'session': 'abc'}}}}")
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
run_demo()
```

#### 2）案例二：自定义reducer实现数值乘法

```python
"""
LangGraph Reducer函数演示 - 自定义 mul reducer 实现数值相乘
使用全局变量区分初始化调用和正常调用
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 使用全局变量来跟踪是否是第一次调用（初始化阶段）
_is_initial_call = True

def my_mul_reducer(current_value: float, new_value: float) -> float:
    """
    自定义乘法reducer，使用全局变量区分初始化调用和正常调用

    Args:
        current_value: 当前状态值
        new_value: 新值

    Returns:
        计算后的结果
    """
    global _is_initial_call

    print(f"Reducer被调用: current_value={current_value}, new_value={new_value}, is_initial_call={_is_initial_call}")

    # 如果是初始化调用，直接返回new_value，避免默认值0的影响
    if _is_initial_call:
        _is_initial_call = False  # 重置标志
        return new_value
    else:
        # 正常的乘法操作，包括乘以0的情况
        return current_value * new_value

class MultiplyState(TypedDict):
    factor: Annotated[float, my_mul_reducer]

def multiplier_by_two(state: MultiplyState) -> dict:
    """将factor乘以2"""
    return {"factor": 2.0}

def multiplier_by_zero(state: MultiplyState) -> dict:
    """将factor乘以0"""
    return {"factor": 0.0}

def run_demo():
    """
    演示增强版乘法reducer的使用
    """
    global _is_initial_call

    print("=== operator.mul 增强版解决方案演示 ===\n")

    # 演示1: 正常乘法操作
    print("1. 正常乘法操作演示:")
    _is_initial_call = True  # 重置初始化标志
    builder = StateGraph(MultiplyState)
    builder.add_node("multiplier_by_two", multiplier_by_two)
    builder.add_edge(START, "multiplier_by_two")
    builder.add_edge("multiplier_by_two", END)
    graph = builder.compile()

    result = graph.invoke({"factor": 5.0})
    print(f"初始状态: {{'factor': 5.0}}")
    print(f"执行结果: {result}")
    print(f"预期结果: 10.0 (5.0 * 2.0)\n")

    # 演示2: 乘以0的操作
    print("2. 乘以0的操作演示:")
    _is_initial_call = True  # 重置初始化标志
    builder2 = StateGraph(MultiplyState)
    builder2.add_node("multiplier_by_zero", multiplier_by_zero)
    builder2.add_edge(START, "multiplier_by_zero")
    builder2.add_edge("multiplier_by_zero", END)
    graph2 = builder2.compile()

    result2 = graph2.invoke({"factor": 5.0})
    print(f"初始状态: {{'factor': 5.0}}")
    print(f"执行结果: {result2}")
    print(f"预期结果: 0.0 (5.0 * 0.0)\n")

    # 演示3: 连续乘法操作
    print("3. 连续乘法操作演示:")
    _is_initial_call = True  # 重置初始化标志
    builder3 = StateGraph(MultiplyState)
    builder3.add_node("multiplier_by_two_1", multiplier_by_two)
    builder3.add_node("multiplier_by_zero", multiplier_by_zero)
    builder3.add_node("multiplier_by_two_2", multiplier_by_two)

    builder3.add_edge(START, "multiplier_by_two_1")
    builder3.add_edge("multiplier_by_two_1", "multiplier_by_zero")
    builder3.add_edge("multiplier_by_zero", "multiplier_by_two_2")
    builder3.add_edge("multiplier_by_two_2", END)

    graph3 = builder3.compile()

    result3 = graph3.invoke({"factor": 3.0})
    print(f"初始状态: {{'factor': 3.0}}")
    print(f"执行结果: {result3}")
    print(f"预期过程: 3.0 -> 6.0 -> 0.0 -> 0.0")
    print(f"预期结果: 0.0\n")

if __name__ == "__main__":
    run_demo()
```

#### 3.1.2.6 实际应用示例

一个完整的聊天机器人示例。

```python
from typing import Annotated, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
import operator

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]  # 消息历史
    tags: Annotated[List[str], operator.add]  # 标签列表
    score: Annotated[float, operator.add]     # 累计分数

def process_user_message(state: ChatState) -> dict:
    user_message = state["messages"][-1]  # 获取最新消息
    # 修复：正确访问消息内容
    return {
        "messages": [("assistant", f"Echo: {user_message.content}")],
        "tags": ["processed"],
        "score": 1.0
    }

def add_sentiment_tag(state: ChatState) -> dict:
    return {
        "tags": ["positive"],
        "score": 0.5
    }

# 构建图
builder = StateGraph(ChatState)
builder.add_node("process", process_user_message)
builder.add_node("sentiment", add_sentiment_tag)

builder.add_edge(START, "process")
builder.add_edge(START, "sentiment")
builder.add_edge("process", END)
builder.add_edge("sentiment", END)

graph = builder.compile()

# 使用示例 -使用正确的消息格式
result = graph.invoke({
    "messages": [{"role": "user", "content": "Hello, how are you?"}],
    "tags": ["greeting"],
    "score": 0.0
})

print(result)
```

#### 3.1.2.7 总结

Reducer函数在LangGraph中的作用：

- 控制状态更新方式：决定新值如何与现有值合并。
- 处理并行更新：当多个节点同时更新同一字段时，确保数据一致性。
- 提供灵活性：支持不同的合并策略，如覆盖、追加、相加等。
- 增强表达力：允许开发者根据业务需求自定义合并逻辑。

通过合理使用Reducer函数，可以构建更强大和灵活的状态管理机制，特别是在处理复杂工作流和并行执行场景时。

## 3.2 Nodes

在LangGraph中，节点是Python函数（可以是同步的，也可以是异步的），它们接受以下参数：

- state：图的状态
- config：一个RunnableConfig对象，包含诸如thread_id之类的配置信息以及诸如tags之类的跟踪信息
- runtime：一个Runtime对象，包含运行时context以及其他信息，如store和stream_writer

定义好node函数后，使用add_node方法将这些节点添加到图中。如果在向图中添加节点时未指定名称，系统会为其分配一个与函数名相同的默认名称。

### 3.2.1 START Node

START节点是一个特殊节点，它代表着将用户输入发送到图中的节点。引用此节点的主要目的是确定应首先调用哪些节点。

### 3.2.2 END Node

END节点是一个特殊节点，代表终端节点。当你想表示哪些边在完成后没有动作时，会引用这个节点。

### 3.2.3 Node Caching

LangGraph支持基于节点输入对任务/节点进行缓存。使用缓存的方法如下：

编译图（或指定入口点）时指定缓存。

为节点指定缓存策略。每个缓存策略支持：

- key_func用于根据节点的输入生成缓存键，默认情况下是使用pickle对输入进行hash运算的结果。
- ttl，即缓存的生存时间（以秒为单位）。如果未指定，缓存将永不过期。

![langgraph-image11.webp](../../attachments/2b7f4dbb-aa59-4ff5-8ff0-948987262b1a/langgraph-image11.webp)

```python
import time
from typing_extensions import TypedDict
from langgraph.graph import StateGraph
from langgraph.cache.memory import InMemoryCache
from langgraph.types import CachePolicy

# 定义状态
class State(TypedDict):
    x: int
    result: int

# 创建图
builder = StateGraph(State)

# 定义节点
def expensive_node(state: State) -> dict[str, int]:
    # expensive computation
    time.sleep(2)
    return {"result": state["x"] * 2}

# 添加节点，并设置缓存策略
builder.add_node("expensive_node", expensive_node, cache_policy=CachePolicy(ttl=3))
# 设置入口和出口
builder.set_entry_point("expensive_node")
builder.set_finish_point("expensive_node")

# 编译图
graph = builder.compile(cache=InMemoryCache())

# 执行图
print(graph.invoke({"x": 5}, stream_mode='updates'))
# [{'expensive_node': {'result': 10}}]
# 第二次运行利用缓存并快速返回
print(graph.invoke({"x": 5}, stream_mode='updates'))
# [{'expensive_node': {'result': 10}, '__metadata__': {'cached': True}}]
```

### 3.2.4 添加重试策略

在很多使用场景中，你可能希望节点拥有自定义的重试策略，例如在调用API、查询数据库或调用大语言模型（LLM）等情况下。

为节点添加重试策略，需要在add_node中设置retry_policy参数。retry_policy参数接受一个RetryPolicy命名元组对象。默认情况下，retry_on参数使用default_retry_on函数，该函数会在遇到任何异常时重试，除了以下情况：

- ValueError（值错误）
- TypeError（类型错误）
- ArithmeticError（算术错误）
- ImportError（导入错误）
- LookupError（查找错误）
- NameError（名称错误）
- SyntaxError（语法错误）
- RuntimeError（运行时错误）
- ReferenceError（引用错误）
- StopIteration（停止迭代）
- StopAsyncIteration（停止迭代）
- OSError（操作系统错误）

![langgraph-image12.webp](../../attachments/21fdd428-97c2-4127-9ce2-8b90c60eda4a/langgraph-image12.webp)

```python
"""
LangGraph 节点重试策略演示
"""

import random
from typing import Dict, Any
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy

# 定义状态
class State(TypedDict):
    result: str

# 模拟不稳定的API调用，使用全局变量跟踪尝试次数
attempt_counter = 0

def unstable_api_call(state: State) -> Dict[str, Any]:
    """
    模拟一个不稳定的API调用，有一定概率失败
    """
    global attempt_counter
    attempt_counter += 1
    print(f"尝试调用API，这是第 {attempt_counter} 次尝试")

    # 模拟前几次尝试失败，最后一次成功
    if attempt_counter < 3:
        raise Exception(f"模拟API调用失败 (尝试 {attempt_counter})")
    else:
        # 第三次尝试成功
        return {
            "result": f"API调用成功，经过 {attempt_counter} 次尝试"
        }

# 自定义重试策略
def custom_retry_on(exception: Exception) -> bool:
    """
    自定义重试条件：只对特定错误进行重试
    """
    # 只对包含"模拟API调用失败"的异常进行重试
    if "模拟API调用失败" in str(exception):
        print(f"捕获到可重试异常: {exception}")
        return True

    # 对其他异常不重试
    print(f"捕获到不可重试异常: {exception}")
    return False

# 模拟抛出 ValueError 的节点
def value_error_call(state: State) -> Dict[str, Any]:
    """
    模拟抛出 ValueError 的节点（不会被默认重试策略重试）
    """
    print("调用会抛出 ValueError 的节点")
    raise ValueError("模拟 ValueError 异常")

def run_demo():
    print("=== LangGraph 节点重试策略演示 ===\n")

    # 重置全局计数器
    global attempt_counter
    attempt_counter = 0

    # 演示1: 使用默认重试策略
    print("1. 使用默认重试策略:")
    print("   默认策略会对除特定异常外的所有异常进行重试")
    print("   不会重试的异常包括: ValueError, TypeError, ArithmeticError, ImportError,")
    print("                     LookupError, NameError, SyntaxError, RuntimeError,")
    print("                     ReferenceError, StopIteration, StopAsyncIteration, OSError\n")

    builder1 = StateGraph(State)

    # 添加节点，使用默认重试策略
    builder1.add_node(
        "unstable_call",
        unstable_api_call,
        retry_policy=RetryPolicy(max_attempts=5)  # 允许最多5次尝试
    )

    builder1.add_edge(START, "unstable_call")
    builder1.add_edge("unstable_call", END)

    graph1 = builder1.compile()

    print("测试默认重试策略:")
    try:
        result = graph1.invoke({"result": ""})
        print(f"最终结果: {result}\n")
    except Exception as e:
        print(f"最终失败: {type(e).__name__}: {e}\n")

    # 演示2: 使用自定义重试策略
    print("2. 使用自定义重试策略:")
    print("   自定义策略只对特定错误进行重试\n")

    # 重置全局计数器
    attempt_counter = 0

    builder2 = StateGraph(State)

    # 添加节点，使用自定义重试策略
    builder2.add_node(
        "custom_retry_call",
        unstable_api_call,
        retry_policy=RetryPolicy(max_attempts=5, retry_on=custom_retry_on)
    )

    builder2.add_edge(START, "custom_retry_call")
    builder2.add_edge("custom_retry_call", END)

    graph2 = builder2.compile()

    print("测试自定义重试策略:")
    try:
        result = graph2.invoke({"result": ""})
        print(f"最终结果: {result}\n")
    except Exception as e:
        print(f"最终失败: {type(e).__name__}: {e}\n")

    # 演示3: 不会重试的异常类型
    print("3. 测试不会重试的异常类型:")

    builder3 = StateGraph(State)

    # 添加节点，使用默认重试策略
    builder3.add_node(
        "value_error_call",
        value_error_call,
        retry_policy=RetryPolicy(max_attempts=3)
    )

    builder3.add_edge(START, "value_error_call")
    builder3.add_edge("value_error_call", END)

    graph3 = builder3.compile()

    print("测试 ValueError（默认策略不会重试）:")
    try:
        result = graph3.invoke({"result": ""})
        print(f"最终结果: {result}\n")
    except Exception as e:
        print(f"最终失败: {type(e).__name__}: {e}\n")

if __name__ == "__main__":
    run_demo()
```

### 3.2.5 延迟节点执行

延迟节点执行就是将某个节点的执行推迟到所有其他待处理任务完成后，这在分支长度不同的情况下尤其适用。

![langgraph-image13.webp](../../attachments/0efb3a2e-4419-4c52-870c-60e744741d79/langgraph-image13.webp)

```python
"""
LangGraph 延迟节点执行演示

本示例展示了如何使用defer=True来实现节点延迟执行，确保该节点等待所有其他并行分支任务完成后才执行。
"""

import operator
from typing import Annotated, Any
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    """
    状态类型定义

    aggregate: 使用operator.add reducer使这个列表为追加模式，确保每个节点的结果都能被正确合并
    """
    # The operator.add reducer fn makes this append-only
    aggregate: Annotated[list, operator.add]

def a(state: State):
    """
    节点a：启动分支

    此节点是工作流的起点，负责初始化流程并分发到不同的分支。

    Args:
        state: 当前状态

    Returns:
        dict: 包含新结果的状态更新
    """
    print(f'Adding "A" to {state["aggregate"]}')
    return {"aggregate": ["A"]}

def b(state: State):
    """
    节点b：第一个分支

    此节点处理第一个分支的任务，与节点c并行执行。

    Args:
        state: 当前状态

    Returns:
        dict: 包含新结果的状态更新
    """
    print(f'Adding "B" to {state["aggregate"]}')
    return {"aggregate": ["B"]}

def b_2(state: State):
    """
    节点b2：第二个分支

    此节点处理第二个分支的任务，在节点b完成后执行。

    Args:
        state: 当前状态

    Returns:
        dict: 包含新结果的状态更新
    """
    print(f'Adding "B_2" to {state["aggregate"]}')
    return {"aggregate": ["B_2"]}

def c(state: State):
    """
    节点c：另一个分支

    此节点处理另一个分支的任务，与节点b并行执行。

    Args:
        state: 当前状态

    Returns:
        dict: 包含新结果的状态更新
    """
    print(f'Adding "C" to {state["aggregate"]}')
    return {"aggregate": ["C"]}

def d(state: State):
    """
    节点d：延迟执行的汇总节点

    此节点设置了defer=True，因此会等待所有其他任务完成后才执行。
    它负责汇总所有分支的结果。

    Args:
        state: 当前状态

    Returns:
        dict: 包含新结果的状态更新
    """
    print(f'Adding "D" to {state["aggregate"]}')
    return {"aggregate": ["D"]}

# 创建图
builder = StateGraph(State)

# 添加节点
builder.add_node("a", a)
builder.add_node("b", b)
builder.add_node("b_2", b_2)
builder.add_node("c", c)
builder.add_node("d", d, defer=True)  # 设置defer=True延迟执行

# 添加边
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "b_2")
builder.add_edge("b_2", "d")
builder.add_edge("c", "d")
builder.add_edge("d", END)

# 编译图
graph = builder.compile()

# 执行图
print("=== 开始执行工作流 ===")
result = graph.invoke({})
print("=== 执行结果 ===")
print(result)
```

## 3.3 Edges

边定义了逻辑的路由方式以及图如何决定停止。这是智能体工作方式以及不同节点之间通信方式的重要组成部分。边有几种关键类型：

- Normal Edges: 普通边。直接从一个节点连接到下一个节点。
- Conditional Edges: 条件边。调用函数以确定接下来要前往哪个（哪些）节点。
- Entry Point: 入口点。用户输入到达时首先调用哪个节点。
- Conditional Entry Point: 条件入口点。调用一个函数来确定当用户输入到达时，首先调用哪个（些）节点。

一个节点可以有多个出边。如果一个节点有多个出边，那么所有这些目标节点都将作为下一个超级步骤的一部分并行执行。

### 3.3.1 Normal Edges

![langgraph-image14.webp](../../attachments/90058359-a92c-4387-b732-ea0333f3420d/langgraph-image14.webp)

```python
"""
LangGraph普通边演示

普通边是直接连接两个节点的边，表示无条件地从一个节点跳转到另一个节点。
"""

from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 定义状态
class GraphState(TypedDict):
    value: int
    step: str

# 定义节点函数
def node_a(state: GraphState) -> dict:
    """节点A"""
    print("执行节点A")
    return {"value": state["value"] + 1, "step": "A执行完毕"}

def node_b(state: GraphState) -> dict:
    """节点B"""
    print("执行节点B")
    return {"value": state["value"] * 2, "step": "B执行完毕"}

def node_c(state: GraphState) -> dict:
    """节点C"""
    print("执行节点C")
    return {"value": state["value"] - 1, "step": "C执行完毕"}

def main():
    """演示普通边"""
    print("=== 普通边演示 ===")

    # 创建图
    builder = StateGraph(GraphState)

    # 添加节点
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)
    builder.add_node("node_c", node_c)

    # 添加普通边
    builder.add_edge(START, "node_a")  # 从开始到A
    builder.add_edge("node_a", "node_b")  # 从A到B
    builder.add_edge("node_b", "node_c")  # 从B到C
    builder.add_edge("node_c", END)       # 从C到结束

    # 编译图
    graph = builder.compile()

    # 执行图
    result = graph.invoke({"value": 1})
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    main()
```

### 3.3.2 Conditional Edges

![langgraph-image15.webp](../../attachments/fae1c113-ee7c-4824-9aa7-3c3b96e42f6d/langgraph-image15.webp)

```python
"""
LangGraph条件边演示

条件边根据当前状态动态决定下一个要执行的节点。
"""

from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 定义状态
class GraphState(TypedDict):
    value: int
    step: str

# 定义节点函数
def node_a(state: GraphState) -> dict:
    """节点A"""
    print("执行节点A")
    return {"value": state["value"] + 1, "step": "A执行完毕"}

def node_b(state: GraphState) -> dict:
    """节点B"""
    print("执行节点B")
    return {"value": state["value"] * 2, "step": "B执行完毕"}

def node_c(state: GraphState) -> dict:
    """节点C"""
    print("执行节点C")
    return {"value": state["value"] - 1, "step": "C执行完毕"}

# 条件边的路由函数
def route_condition(state: GraphState) -> Literal["node_b", "node_c"]:
    """根据value值决定路由到哪个节点"""
    if state["value"] % 2 == 0:
        return "node_b_alias"  # 偶数路由到节点B
    else:
        return "node_c_alias"  # 奇数路由到节点C

def main():
    """演示条件边"""
    print("=== 条件边演示 ===")

    # 创建图
    builder = StateGraph(GraphState)

    # 添加节点
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)
    builder.add_node("node_c", node_c)

    # 添加边
    builder.add_edge(START, "node_a")  # 入口点

    # 添加条件边
    builder.add_conditional_edges(
        "node_a",  # 源节点
        route_condition,  # 路由函数
        {  # 路由映射
            "node_b_alias": "node_b",
            "node_c_alias": "node_c"
        }
    )

    # 从B和C到结束
    builder.add_edge("node_b", END)
    builder.add_edge("node_c", END)

    # 编译图
    graph = builder.compile()

    # 执行图 - 偶数情况
    print("输入值为偶数:")
    result = graph.invoke({"value": 2})
    print(f"执行结果: {result}")

    # 执行图 - 奇数情况
    print("\n输入值为奇数:")
    result = graph.invoke({"value": 1})
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    main()
```

### 3.3.3 Entry Point

![langgraph-image16.webp](../../attachments/1e0c91a9-3423-4f7f-b369-a94c9c77d56c/langgraph-image16.webp)

```python
"""
LangGraph入口点演示

入口点定义了图开始执行的第一个节点。
"""

from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 定义状态
class GraphState(TypedDict):
    value: int
    step: str

# 定义节点函数
def node_a(state: GraphState) -> dict:
    """节点A"""
    print("执行节点A")
    return {"value": state["value"] + 1, "step": "A执行完毕"}

def node_b(state: GraphState) -> dict:
    """节点B"""
    print("执行节点B")
    return {"value": state["value"] * 2, "step": "B执行完毕"}

def main():
    """演示入口点"""
    print("=== 入口点演示 ===")

    # 创建图
    builder = StateGraph(GraphState)

    # 添加节点
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)

    # 设置入口点和出口点
    builder.add_edge(START, "node_a")
    builder.add_edge("node_a", "node_b")
    builder.add_edge("node_b", END)

    # 编译图
    graph = builder.compile()

    # 执行图
    result = graph.invoke({"value": 0})
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    main()
```

### 3.3.4 Conditional Entry Point

![langgraph-image17.webp](../../attachments/0db253d5-c102-4f05-aed0-f910d1c7d184/langgraph-image17.webp)

```python
"""
LangGraph条件入口点演示

条件入口点允许根据输入状态动态决定从哪个节点开始执行。
"""

from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 定义状态
class GraphState(TypedDict):
    value: int
    step: str

# 定义节点函数
def node_a(state: GraphState) -> dict:
    """节点A"""
    print("执行节点A")
    return {"value": state["value"] + 1, "step": "A执行完毕"}

def node_b(state: GraphState) -> dict:
    """节点B"""
    print("执行节点B")
    return {"value": state["value"] * 2, "step": "B执行完毕"}

def node_d(state: GraphState) -> dict:
    """节点D"""
    print("执行节点D")
    return {"value": state["value"] + 10, "step": "D执行完毕"}

# 条件入口点的路由函数
def entry_condition(state: GraphState) -> Literal["node_a", "node_d"]:
    """根据输入值决定从哪个节点开始"""
    if state.get("value", 0) > 5:
        return "node_d"  # 大于5从节点D开始
    else:
        return "node_a"  # 否则从节点A开始

def main():
    """演示条件入口点"""
    print("=== 条件入口点演示 ===")

    # 创建图
    builder = StateGraph(GraphState)

    # 添加节点
    builder.add_node("node_a", node_a)
    builder.add_node("node_d", node_d)
    builder.add_node("node_b", node_b)

    # 添加条件入口点
    builder.add_conditional_edges(
        START,  # 起始点
        entry_condition,  # 路由函数
        {  # 路由映射
            "node_a": "node_a",
            "node_d": "node_d"
        }
    )

    # 添加普通边
    builder.add_edge("node_a", "node_b")
    builder.add_edge("node_d", "node_b")
    builder.add_edge("node_b", END)

    # 编译图
    graph = builder.compile()

    # 执行图 - 小于等于5的情况
    print("输入值小于等于5:")
    result = graph.invoke({"value": 3})
    print(f"执行结果: {result}")

    # 执行图 - 大于5的情况
    print("\n输入值大于5:")
    result = graph.invoke({"value": 10})
    print(f"执行结果: {result}\n")

if __name__ == "__main__":
    main()
```

### 3.3.5 创建和控制循环

在创建带有循环的图时，需要一种终止执行的机制。最常见的做法是添加一条条件边，当达到某个终止条件时，该边会路由到END节点。

![langgraph-image18.webp](../../attachments/8cc9cb54-39e0-40c1-ae9e-f443c06a3e51/langgraph-image18.webp)

递归限制设定了图在抛出错误之前允许执行的超级步骤数量，默认值25，在graph.invoke的config参数中指定。在某些应用中，我们无法保证会达到给定的终止条件。在这种情况下，我们可以设置图的递归限制。这将在经过指定数量的超级步骤后引发GraphRecursionError。然后我们可以捕获并处理这个异常。

```python
from typing import Annotated, Dict, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.errors import GraphRecursionError

class LoopState(TypedDict):
    count: int
    result: str
    max_count: int

def node_a(state: LoopState) -> dict:
    """节点a：处理逻辑并更新计数"""
    print(f"执行节点a，当前计数: {state['count']}")
    return {
        'count': state['count'] + 1,
        'result': f"已处理{state['count']}次"
    }

def node_b(state: LoopState) -> dict:
    """节点b：辅助处理"""
    print(f"执行节点b，当前计数: {state['count']}")
    return {
        'result': f"已处理{state['count']}次 - 辅助处理"
    }

def route(state: LoopState) -> Literal["b", END]:
    """条件路由函数：决定是继续循环还是终止"""
    # 终止条件：当计数达到最大值时终止
    if state['count'] >= state['max_count']:
        print(f"满足终止条件，计数 {state['count']} >= {state['max_count']}，返回END")
        return END
    else:
        print(f"未满足终止条件，计数 {state['count']} < {state['max_count']}，返回b")
        return "b"

# 创建图
builder = StateGraph(LoopState)

# 添加节点
builder.add_node("a", node_a)
builder.add_node("b", node_b)

# 添加边
builder.add_edge(START, "a")
builder.add_conditional_edges("a", route)
builder.add_edge("b", "a")

# 编译图
graph = builder.compile()

# 执行图
print("=== 开始执行工作流 ===")
try:
    result = graph.invoke(input={
        'count': 0,
        'result': '',
        'max_count': 3
    }, config={
        'recursion_limit': 6  # 设置递归限制
    })
    print("=== 执行结果 ===")
    print(result)
except GraphRecursionError as e:
    print(f"递归错误: {e}")
```

## 3.4 Send

在传统的图结构中，节点和边都是预先定义好的，但在某些场景下，我们需要动态地根据运行时状态来决定执行哪些节点。Map-Reduce 模式就是这样一个典型场景：

- 一个节点生成一个动态数量的对象列表。
- 另一个节点需要对列表中的每个对象进行处理。
- 最终将所有处理结果合并。

为了支持这种设计模式，LangGraph 支持从条件边返回 Send 对象。Send 接受两个参数：

- 第一个是节点的名称。
- 第二个是要传递给该节点的状态。

![langgraph-image19.webp](../../attachments/b462f5cf-c2e7-4905-9218-669d8b85d472/langgraph-image19.webp)

```python
"""
LangGraph Map-Reduce 模式演示

演示如何使用 Send 对象实现 map-reduce 设计模式。
在这种模式中，第一个节点生成一个对象列表，
然后将其他节点应用于所有这些对象。
"""

from typing import Annotated, List, Sequence
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

# 定义状态
class OverallState(TypedDict):
    subjects: List[str]
    jokes: Annotated[List[str], lambda x, y: x + y]  # 使用列表合并的方式

# 第一个节点：生成需要处理的主题列表
def generate_subjects(state: OverallState) -> dict:
    """生成需要处理的主题列表"""
    print("执行节点: generate_subjects")
    subjects = ["猫", "狗", "程序员"]
    print(f"生成主题列表: {subjects}")
    return {"subjects": subjects}

# Map节点：为每个主题生成笑话
def make_joke(state: OverallState) -> dict:
    """为单个主题生成笑话"""
    subject = state.get("subject", "未知")
    print(f"执行节点: make_joke，处理主题: {subject}")

    # 根据主题生成相应笑话
    jokes_map = {
        "猫": "为什么猫不喜欢在线购物？因为它们更喜欢实体店！",
        "狗": "为什么狗不喜欢计算机？因为它们害怕被鼠标咬！",
               "程序员": "为什么程序员喜欢洗衣服？因为他们在寻找bugs！",
        "未知": "这是一个关于未知主题的神秘笑话。"
    }

    joke = jokes_map.get(subject, f"这是一个关于{subject}的即兴笑话。")
    print(f"生成笑话: {joke}")
    return {"jokes": [joke]}

# 条件边函数：根据主题列表生成Send对象列表
def map_subjects_to_jokes(state: OverallState) -> Sequence[Send]:
    """将主题列表映射到joke生成任务"""
    print("执行条件边函数: map_subjects_to_jokes")
    subjects = state["subjects"]
    print(f"映射主题到joke任务: {subjects}")

    # 为每个主题创建一个Send对象，指向make_joke节点
    # 每个Send对象包含节点名称和传递给该节点的状态
    send_list = [Send("make_joke", {"subject": subject}) for subject in subjects]
    print(f"生成Send对象列表: {send_list}")
    return send_list

def main():
    """演示Map-Reduce模式"""
    print("=== Map-Reduce 模式演示 ===\n")

    # 创建图
    builder = StateGraph(OverallState)

    # 添加节点
    builder.add_node("generate_subjects", generate_subjects)
    builder.add_node("make_joke", make_joke)

    # 添加边
    builder.add_edge(START, "generate_subjects")

    # 添加条件边，使用Send对象实现map-reduce
    builder.add_conditional_edges(
        "generate_subjects",  # 源节点
        map_subjects_to_jokes  # 路由函数，返回Send对象列表
    )

    # 从make_joke到结束
    builder.add_edge("make_joke", END)

    # 编译图
    graph = builder.compile()

    # 执行图
    initial_state = {"subjects": [], "jokes": []}
    print("初始状态:", initial_state)
    print("\n开始执行图...")

    result = graph.invoke(initial_state)
    print(f"\n最终结果: {result}")

    print("\n=== 演示完成 ===")

if __name__ == "__main__":
    main()
```

从运行输出可以看到：

#### （1）首先执行 generate_subjects 节点，生成主题列表：['猫', '狗', '程序员']

#### （2）然后通过条件边函数 map_subjects_to_jokes 为每个主题创建一个 Send 对象

#### （3）make_joke 节点被并行执行3次，每次处理一个主题

#### （4）最终将所有生成的笑话合并到一个列表中

这种模式非常适合处理动态数量的任务，比如：

#### （1）批量处理用户请求

#### （5）并行处理文档集合

#### （6）分布式任务调度

通过使用 Send 对象，LangGraph 提供了一种优雅的方式来实现这种动态图结构，使得我们可以根据运行时状态来决定执行路径。

## 3.5 Command

将控制流（边）和状态更新（节点）结合起来可能会很有用。例如，你可能希望在同一个节点中既执行状态更新，又决定下一步前往哪个节点。LangGraph 提供了一种实现方式，即从节点函数返回一个 Command 对象。

### 3.5.1 Command基本用法

借助Command，可以实现动态控制流行为（与条件边相同）：根据消息内容动态决定执行路径，并在节点中同时更新状态和控制流程。

![langgraph-image20.webp](../../attachments/b6e58137-6312-4ce1-a634-92da91ddb0a2/langgraph-image20.webp)

```python
"""
LangGraph Command 基础演示

演示如何在节点中使用 Command 对象同时更新状态和控制流程。
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

# 定义状态
class AgentState(TypedDict):
    messages: Annotated[list, lambda x, y: x + y]
    current_agent: str
    task_completed: bool

# 节点函数：决策代理
def decision_agent(state: AgentState) -> Command[AgentState]:
    """决策代理节点，根据消息内容决定下一步操作"""
    print("执行节点: decision_agent")

    # 检查最新的消息
    last_message = state["messages"][-1] if state["messages"] else ""
    print(f"最新消息: {last_message}")

    # 根据消息内容决定下一步
    if "数学" in last_message:
        # 更新状态并跳转到数学代理
        return Command(
            update={
                "messages": [("system", "路由到数学代理")],
                "current_agent": "math_agent"
            },
            goto="math_agent"
        )
    elif "翻译" in last_message:
        # 更新状态并跳转到翻译代理
        return Command(
            update={
                "messages": [("system", "路由到翻译代理")],
                "current_agent": "translation_agent"
            },
            goto="translation_agent"
        )
    else:
        # 任务完成
        return Command(
            update={
                "messages": [("system", "任务完成")],
                "task_completed": True
            },
            goto=END
        )

# 节点函数：数学代理
def math_agent(state: AgentState) -> Command[AgentState]:
    """数学代理节点"""
    print("执行节点: math_agent")

    # 执行数学计算任务
    result = "2 + 2 = 4"
    print(f"计算结果: {result}")

    # 更新状态并返回决策代理
    return Command(
        update={
            "messages": [("assistant", f"数学计算结果: {result}")],
            "current_agent": "decision_agent"
        },
        goto="decision_agent"
    )

# 节点函数：翻译代理
def translation_agent(state: AgentState) -> Command[AgentState]:
    """翻译代理节点"""
    print("执行节点: translation_agent")

    # 执行翻译任务
    translation = "Hello -> 你好"
    print(f"翻译结果: {translation}")

    # 更新状态并返回决策代理
    return Command(
        update={
            "messages": [("assistant", f"翻译结果: {translation}")],
            "current_agent": "decision_agent"
        },
        goto="decision_agent"
    )

def main():
    """演示Command基础用法"""
    print("=== Command 基础演示 ===\n")

    # 创建图
    builder = StateGraph(AgentState)

    # 添加节点
    builder.add_node("decision_agent", decision_agent)
    builder.add_node("math_agent", math_agent)
    builder.add_node("translation_agent", translation_agent)

    # 设置入口点
    builder.add_edge(START, "decision_agent")

    # 编译图
    graph = builder.compile()

    # 执行图 - 测试数学任务
    print("测试1: 数学任务")
    initial_state = {
        "messages": [("user", "我需要计算数学题")],
        "current_agent": "user",
        "task_completed": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)
    print("\n" + "="*50 + "\n")

    # 执行图 - 测试翻译任务
    print("测试2: 翻译任务")
    initial_state = {
        "messages": [("user", "我需要翻译文本")],
        "current_agent": "user",
        "task_completed": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)
    print("\n" + "="*50 + "\n")

    # 执行图 - 测试完成任务
    print("测试3: 完成任务")
    initial_state = {
        "messages": [("user", "你好")],
        "current_agent": "user",
        "task_completed": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)

if __name__ == "__main__":
    main()
```

案例中使用Command对象同时更新状态和控制流程。主要特点包括：

- 决策代理节点根据消息内容决定下一步操作。
- 数学代理和翻译代理分别处理特定任务。
- 每个节点都使用Command对象更新状态并指定下一步要执行的节点。

### 3.5.2 Command vs 条件边

应该在什么时候使用Command而不是条件边？

- 使用Command：当你需要在更新状态的同时决定下一步执行哪个节点时。例如，在多智能体系统中，需要在切换智能体的同时传递信息。
- 使用条件边：当你只需要在节点之间有条件地路由而不需要更新状态时。

### 3.5.3 父图导航

使用子图时，可能希望从子图内的某个节点导航到另一个子图（即父图中的另一个节点）。这在实现多智能体交接时特别有用。

要实现这一点，可以在Command中指定graph=Command.PARENT：

- 将graph设置为Command.PARENT将导航到最近的父图。
- 当从子图节点向父图节点发送更新，且更新的键是父图和子图的共享的状态模式时，必须为父图状态中要更新的键定义一个reducer。

子图节点如何通过Command对象导航回父图，并更新父图的状态：

![langgraph-image21.webp](../../attachments/ddcb498f-8bb0-48e6-9bff-4f792a603362/langgraph-image21.webp)

```python
"""
LangGraph Command 父图导航演示

演示如何使用 Command 对象从子图导航到父图节点。
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

# 定义父图状态
class ParentState(TypedDict):
    messages: Annotated[list, lambda x, y: x + y]
    task_status: str
    subtask_result: str

# 定义子图状态（继承父图状态）
class ChildState(TypedDict):
    messages: Annotated[list, lambda x, y: x + y]
    task_status: str
    subtask_result: str
    child_data: str

# 父图节点：主控制器
def main_controller(state: ParentState) -> Command[ParentState]:
    """主控制器节点"""
    print("执行节点: main_controller (父图)")

    # 启动子任务
    return Command(
        update={
            "messages": [("system", "启动子任务")],
            "task_status": "subtask_started"
        },
        goto="subgraph_node"
    )

# 父图节点：任务结束
def task_finisher(state: ParentState) -> dict:
    """任务结束节点"""
    print("执行节点: task_finisher (父图)")

    return {
        "messages": [("system", "任务完成")],
        "task_status": "completed"
    }

# 子图节点：数据处理器
def data_processor(state: ChildState) -> Command[ParentState]:
    """数据处理器节点（在子图中）"""
    print("执行节点: data_processor (子图)")

    # 处理数据
    processed_data = "处理后的数据"
    print(f"处理结果: {processed_data}")

    # 导航回父图的task_finisher节点
    return Command(
        update={
            "messages": [("subtask", f"子任务完成: {processed_data}")],
            "subtask_result": processed_data,
            "task_status": "subtask_completed"
        },
        goto="task_finisher",
        graph=Command.PARENT  # 指定导航到父图
    )

def create_subgraph() -> StateGraph:
    """创建子图"""
    subgraph_builder = StateGraph(ChildState)
    subgraph_builder.add_node("data_processor", data_processor)
    subgraph_builder.add_edge(START, "data_processor")
    subgraph_builder.add_edge("data_processor", END)
    return subgraph_builder.compile()  # 编译子图

def main():
    """演示Command父图导航"""
    print("=== Command 父图导航演示 ===\n")

    # 创建父图
    parent_builder = StateGraph(ParentState)

    # 添加节点
    parent_builder.add_node("main_controller", main_controller)
    parent_builder.add_node("task_finisher", task_finisher)
    parent_builder.add_node("subgraph_node", create_subgraph())  # 添加子图作为节点

    # 添加边
    parent_builder.add_edge(START, "main_controller")
    parent_builder.add_edge("main_controller", "subgraph_node")

    # 编译图
    graph = parent_builder.compile()

    # 执行图
    initial_state = {
        "messages": [("user", "开始任务")],
        "task_status": "init",
        "subtask_result": ""
    }
    print("初始状态:", initial_state)

    result = graph.invoke(initial_state)
    print("最终状态:", result)

if __name__ == "__main__":
    main()
```

案例中使用Command对象从子图导航到父图节点。主要特点包括：

- 创建了一个包含主控制器和任务结束节点的父图。
- 创建了一个包含数据处理器节点的子图。
- 数据处理器节点使用graph=Command.PARENT参数导航回父图的特定节点。
- 展示了父子图之间的状态传递和控制流转移。

### 3.5.4 案例：工具中更新图状态

在客户支持应用程序中，你可能希望在对话开始时根据客户的账号或ID查询客户信息。以客户支持应用程序为例，演示了如何在工具内部使用Command对象更新图状态。主要特点包括：

- 场景设定：客户支持应用，根据客户ID查询客户信息。
- 工具函数：lookup_customer_info 模拟查询客户信息的工具。
- 状态管理：使用Command对象在工具执行后更新客户信息和消息历史。
- 流程控制：根据查询结果决定下一步执行的节点。

![langgraph-image22.webp](../../attachments/d2f72d5f-52fd-497c-864b-ba18c47d0424/langgraph-image22.webp)

```python
"""
LangGraph Command 工具内部状态更新演示

演示如何在工具内部使用 Command 对象更新图状态。
以客户支持应用程序为例，在对话开始时根据客户ID查询客户信息。
"""

import time
import random
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

# 定义状态
class SupportState(TypedDict):
    customer_id: str
    customer_info: dict
    messages: Annotated[list, lambda x, y: x + y]
    issue_resolved: bool

# 模拟客户数据库
CUSTOMER_DATABASE = {
    "CUST001": {
        "name": "张三",
        "email": "zhangsan@example.com",
        "membership_level": "金牌会员",
        "account_status": "正常"
    },
    "CUST002": {
        "name": "李四",
        "email": "lisi@example.com",
        "membership_level": "银牌会员",
        "account_status": "正常"
    },
    "CUST003": {
        "name": "王五",
        "email": "wangwu@example.com",
        "membership_level": "普通会员",
        "account_status": "欠费"
    }
}

# 工具函数：查询客户信息
def lookup_customer_info(customer_id: str) -> dict:
    """
    模拟查询客户信息的工具函数
    在实际应用中，这可能是一个API调用或数据库查询
    """
    print(f"正在查询客户ID: {customer_id} 的信息...")

    # 模拟网络延迟
    time.sleep(1)

    # 从数据库获取客户信息
    customer_info = CUSTOMER_DATABASE.get(customer_id, {})

    if customer_info:
        print(f"找到客户信息: {customer_info}")
    else:
        print(f"未找到客户ID: {customer_id} 的信息")
        customer_info = {"error": "客户未找到"}

    return customer_info

# 节点函数：客户信息查询工具
def customer_lookup_tool(state: SupportState) -> Command[SupportState]:
    """客户信息查询工具节点"""
    print("执行节点: customer_lookup_tool")

    customer_id = state["customer_id"]

    # 使用工具查询客户信息
    customer_info = lookup_customer_info(customer_id)

    # 使用Command更新状态并决定下一步
    return Command(
        update={
            "customer_info": customer_info,
            "messages": [("system", f"已查询客户 {customer_id} 的信息")]
        },
        goto="support_agent"  # 查询完成后转到客服代理节点
    )

# 节点函数：客服代理
def support_agent(state: SupportState) -> Command[SupportState]:
    """客服代理节点"""
    print("执行节点: support_agent")

    customer_info = state["customer_info"]
    messages = state["messages"]

    # 检查是否找到客户信息
    if "error" in customer_info:
        response = "抱歉，我们无法找到您的客户信息，请您确认提供的客户ID是否正确。"
        next_node = END
    else:
        # 根据客户等级提供个性化服务
        membership_level = customer_info.get("membership_level", "未知")
        name = customer_info.get("name", "客户")

        if membership_level == "金牌会员":
            response = f"尊敬的金牌会员{name}，您好！我们非常重视您的问题，将优先为您处理。"
        elif membership_level == "银牌会员":
            response = f"{name}您好！我们会尽快为您解决问题。"
        else:
            response = f"{name}您好！感谢您的咨询。"

        # 模拟处理问题
        response += "\n\n我们已经收到您的问题，正在为您处理..."
        next_node = "issue_resolver"

    return Command(
        update={
            "messages": [("assistant", response)]
        },
        goto=next_node
    )

# 节点函数：问题解决器
def issue_resolver(state: SupportState) -> Command[SupportState]:
    """问题解决器节点"""
    print("执行节点: issue_resolver")

    # 模拟问题解决过程
    print("正在分析和解决客户问题...")
    time.sleep(1)

    # 随机决定问题是否解决（模拟）
    resolved = random.choice([True, False])

    if resolved:
        response = "您的问题已成功解决！如果还有其他需要帮助的地方，请随时告诉我们。"
        issue_status = True
    else:
        response = "我们正在进一步处理您的问题，稍后会有专员与您联系。"
        issue_status = False

    return Command(
        update={
            "messages": [("system", response)],
            "issue_resolved": issue_status
        },
        goto=END
    )

def main():
    """演示Command工具内部状态更新"""
    print("=== Command 工具内部状态更新演示 ===\n")

    # 创建图
    builder = StateGraph(SupportState)

    # 添加节点
    builder.add_node("customer_lookup_tool", customer_lookup_tool)
    builder.add_node("support_agent", support_agent)
    builder.add_node("issue_resolver", issue_resolver)

    # 添加边
    builder.add_edge(START, "customer_lookup_tool")

    # 编译图
    graph = builder.compile()

    # 测试用例1: 金牌会员客户
    print("测试1: 金牌会员客户")
    initial_state = {
        "customer_id": "CUST001",
        "customer_info": {},
        "messages": [("user", "我需要查询我的账户信息")],
        "issue_resolved": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)
    print("\n" + "="*50 + "\n")

    # 测试用例2: 不存在的客户
    print("测试2: 不存在的客户")
    initial_state = {
        "customer_id": "CUST999",
        "customer_info": {},
        "messages": [("user", "我想查询账户信息")],
        "issue_resolved": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)
    print("\n" + "="*50 + "\n")

    # 测试用例3: 普通会员客户
    print("测试3: 普通会员客户")
    initial_state = {
        "customer_id": "CUST003",
        "customer_info": {},
        "messages": [("user", "账户有问题需要处理")],
        "issue_resolved": False
    }
    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)

if __name__ == "__main__":
    main()
```

从运行结果可以看出：

#### （1）测试1（金牌会员）：

- 成功查询到客户信息
- 提供个性化服务（优先处理）
- 问题成功解决

#### （2）测试2（不存在的客户）：

- 查询失败，返回错误信息
- 客服代理提示客户确认ID
- 流程结束

#### （3）测试3（普通会员）：

- 成功查询到客户信息
- 提供标准服务
- 问题需要进一步处理

在这个示例中，使用Command对象的优势体现在：

- 状态更新与流程控制一体化：在工具执行后同时更新状态和决定下一步流程。
- 避免额外的条件边：不需要额外的条件边来处理工具执行结果。
- 清晰的控制流：每个节点明确知道下一步要执行什么操作。
- 灵活的状态管理：可以在节点执行过程中精确控制状态更新。

这种模式特别适用于需要在工具执行后立即更新状态并根据结果决定下一步操作的场景，如API调用、数据库查询、外部服务集成等。

## 3.6 Runtime Context

创建Graph时，可以为传递给节点的运行时上下文指定一个context_schema。这对于向节点传递**不属于图状态**的信息很有用。例如，可以传递诸如模型名称或数据库连接之类的依赖项。

#### 1）使用 context_schema 的优势：

#### （1）分离关注点：将运行时配置与图状态分离，保持状态的纯净性

#### （2）类型安全：通过定义数据类，提供类型检查和 IDE 自动补全支持

#### （3）易于管理：统一管理运行时依赖，如数据库连接、API密钥等

#### 2）适用场景包括：

#### （1）传递模型配置信息（如模型名称、参数等）

#### （2）传递数据库连接、API密钥等敏感信息

#### （3）在不同环境中动态切换配置

#### （4）传递用户身份信息或其他运行时上下文

#### 3）使用方式

#### （1）Context Schema（上下文结构）

使用 @dataclass 定义了一个 ContextSchema 类，定义的内容不属于图的状态，但在运行时需要被节点访问

#### （2）节点函数定义

- 节点函数接收两个参数：state（图的状态）和 runtime（运行时上下文）
- 通过 runtime.context 访问上下文信息，如 runtime.context.model_name

#### （3）图的创建和执行

- 创建 StateGraph 时传入 context_schema=ContextSchema 参数
- 调用 graph.invoke() 时通过 context 参数传递上下文数据

![langgraph-image23.webp](../../attachments/0cf0e015-5937-43ed-9d1c-51f003ec4331/langgraph-image23.webp)

#### 4）案例

```python
"""
LangGraph Context Schema 演示

演示如何在 LangGraph 1.0 中使用 context_schema 向节点传递不属于图表状态的信息。
这在传递模型名称、数据库连接等依赖项时非常有用。
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from langchain_core.messages import AIMessage, HumanMessage
from dataclasses import dataclass

# 定义状态结构
class AgentState(TypedDict):
    messages: Annotated[list, lambda x, y: x + y]
    response: str

# 定义上下文结构
@dataclass
class ContextSchema:
    model_name: str
    db_connection: str
    api_key: str

# 节点函数：处理用户消息
def process_message(state: AgentState, runtime: Runtime[ContextSchema]) -> dict:
    """处理用户消息的节点，使用context中的信息"""
    print("执行节点: process_message")

    # 获取最新的用户消息
    last_message = state["messages"][-1].content if state["messages"] else ""
    print(f"用户消息: {last_message}")

    # 使用runtime.context中的信息
    model_name = runtime.context.model_name
    db_connection = runtime.context.db_connection
    api_key = runtime.context.api_key

    print(f"使用的模型: {model_name}")
    print(f"数据库连接: {db_connection}")
    print(f"API密钥前缀: {api_key[:5]}***")  # 只显示前5位，隐藏其余部分

    # 模拟使用这些信息处理请求
    response = f"使用 {model_name} 处理了您的请求，已连接到 {db_connection}"

    return {
        "messages": [AIMessage(content=response)],
        "response": response
    }

# 节点函数：生成最终响应
def generate_response(state: AgentState, runtime: Runtime[ContextSchema]) -> dict:
    """生成最终响应的节点"""
    print("执行节点: generate_response")

    # 使用runtime.context中的信息
    model_name = runtime.context.model_name
    print(f"使用模型 {model_name} 生成最终响应")

    # 获取之前的结果
    previous_response = state["response"]

    # 生成更详细的响应
    final_response = f"{previous_response}\n\n这是使用 {model_name} 生成的完整响应。"

    return {
        "messages": [AIMessage(content=final_response)],
        "response": final_response
    }

def main():
    """演示 context_schema 的使用"""
    print("=== Context Schema 演示 ===\n")

    # 创建图，指定state_schema和context_schema
    builder = StateGraph(AgentState, context_schema=ContextSchema)

    # 添加节点
    builder.add_node("process_message", process_message)
    builder.add_node("generate_response", generate_response)

    # 添加边
    builder.add_edge(START, "process_message")
    builder.add_edge("process_message", "generate_response")
    builder.add_edge("generate_response", END)

    # 编译图
    graph = builder.compile()

    # 定义初始状态
    initial_state = {
        "messages": [HumanMessage(content="请帮我查询最新的订单信息")],
        "response": ""
    }

    # 定义上下文
    context = ContextSchema(
        model_name="gpt-4-turbo",
        db_connection="postgresql://user:pass@localhost:5432/orders_db",
        api_key="sk-abcdefghijklmnopqrstuvwxyz123456"
    )

    print("初始状态:", initial_state)
    print("上下文信息:", {
        "model_name": context.model_name,
        "db_connection": context.db_connection,
        "api_key": f"{context.api_key[:5]}***"
    })
    print("\n" + "-"*50 + "\n")

    # 执行图，通过context参数传递上下文
    result = graph.invoke(initial_state, context=context)

    print("\n" + "="*50)
    print("最终状态:", result)
    print("\n最终响应:")
    print(result["response"])

if __name__ == "__main__":
    main()
```

## 3.7 可视化

LangGraph 提供了多种图表可视化方式，帮助开发者更好地理解和调试工作流。

通过 graph.get_graph() 方法可以获取图的结构信息，包括节点和边的详细信息。基于这个信息，可以使用如下方式进行可视化：

- 生成 Mermaid 代码来可视化图结构。
- 生成简单的 ASCII 文本图表，但需要安装额外的依赖。

安装grandalf 来支持 ASCII 可视化。

```bash
pip install grandalf
```

案例：

```python
"""
简单的 LangGraph 可视化演示

这个演示展示了一个更简单的图结构，用于更好地理解可视化功能
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# 定义状态
class SimpleState(TypedDict):
    value: int
    messages: Annotated[list, lambda x, y: x + y]

# 定义节点函数
def node_a(state: SimpleState) -> dict:
    """节点A"""
    print("执行节点A")
    return {
        "value": state["value"] + 1,
        "messages": [("system", "执行了节点A")]
    }

def node_b(state: SimpleState) -> dict:
    """节点B"""
    print("执行节点B")
    return {
        "value": state["value"] * 2,
        "messages": [("system", "执行了节点B")]
    }

def node_c(state: SimpleState) -> dict:
    """节点C"""
    print("执行节点C")
    return {
        "value": state["value"] + 10,
        "messages": [("system", "执行了节点C")]
    }

def main():
    """简单可视化演示"""
    print("=== 简单 LangGraph 可视化演示 ===\n")

    # 创建图
    builder = StateGraph(SimpleState)

    # 添加节点
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)
    builder.add_node("node_c", node_c)

    # 添加边
    builder.add_edge(START, "node_a")
    builder.add_edge("node_a", "node_b")
    builder.add_edge("node_b", "node_c")
    builder.add_edge("node_c", END)

    # 编译图
    graph = builder.compile()

    # 获取图结构
    graph_structure = graph.get_graph()

    print("1. Mermaid 图表代码:")
    try:
        mermaid_code = graph_structure.draw_mermaid()
        print(mermaid_code)
    except Exception as e:
        print(f"生成 Mermaid 图表失败: {e}")
    print()

    print("2. ASCII 文本可视化（需要安装 grandalf）:")
    try:
        ascii_graph = graph_structure.draw_ascii()
        print(ascii_graph)
    except Exception as e:
        print(f"ASCII 可视化失败: {e}")
        print("提示：可以通过以下命令安装 grandalf 来支持 ASCII 可视化:")
        print("  pip install grandalf")
    print()

    print("3. 执行图:")
    initial_state = {
        "value": 5,
        "messages": []
    }

    print("初始状态:", initial_state)
    result = graph.invoke(initial_state)
    print("最终状态:", result)

if __name__ == "__main__":
    main()
```

打印的Mermaid代码可以用支持的工具进行展示，或者用在线网站查看效果（https://mermaid.live/）：

![langgraph-image24.webp](../../attachments/a64f974a-9e9f-4392-8e90-53c1a0c00cf8/langgraph-image24.webp)

如果使用Jupyter Notebook，可直接查看Mermaid图片，调用方式如下：

```python
   ### 需要先安装Ipython：pip install ipython
   from IPython.display import Image, display
   display(Image(graph.get_graph().draw_mermaid_png()))
```

ASCII 文本图表在控制台直接可以看到：

![langgraph-image25.webp](../../attachments/525d58a9-23d8-4dec-8042-f51392e75bd4/langgraph-image25.webp)

## 3.8 Async异步编程

采用异步编程范式在并发运行受IO限制的代码时（例如，向聊天模型提供商并发发送API请求），可以显著提升性能。

#### （1）使用async/await语法实现异步IO操作

- 所有节点函数都是async def定义的异步函数
- 使用await graph.ainvoke()而不是graph.invoke()来执行异步图

#### （2）利用asyncio.gather()实现任务并发执行

![langgraph-image26.webp](../../attachments/a604ff21-2dd9-4260-b262-c51cf7788783/langgraph-image26.webp)

```python
"""
LangGraph 异步并发IO任务演示

本示例展示了如何使用LangGraph 1.0版本和异步编程范式，
在处理IO密集型任务（如并发API请求）时显著提升性能。
"""

import asyncio
import time
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class IOState(TypedDict):
    """
    状态定义，用于跟踪并发IO任务的结果
    """
    results: Annotated[list, lambda x, y: x + y]  # 合并列表结果
    task_count: int  # 总任务数

async def simulated_api_call(task_id: int, delay: float = 1.0) -> str:
    """
    模拟API调用的异步函数

    Args:
        task_id: 任务ID
        delay: 延迟时间（秒），模拟网络请求耗时

    Returns:
        str: API响应结果
    """
    print(f"开始执行API调用 {task_id}...")
    await asyncio.sleep(delay)  # 模拟网络IO延迟
    result = f"API调用 {task_id} 的结果"
    print(f"完成API调用 {task_id}")
    return result

async def io_task_1(state: IOState) -> dict:
    """
    IO密集型任务1 - 模拟API调用
    """
    result = await simulated_api_call(1, 1.0)
    return {"results": [result]}

async def io_task_2(state: IOState) -> dict:
    """
    IO密集型任务2 - 模拟API调用
    """
    result = await simulated_api_call(2, 1.5)
    return {"results": [result]}

async def io_task_3(state: IOState) -> dict:
    """
    IO密集型任务3 - 模拟API调用
    """
    result = await simulated_api_call(3, 0.8)
    return {"results": [result]}

async def io_task_4(state: IOState) -> dict:
    """
    IO密集型任务4 - 模拟API调用
    """
    result = await simulated_api_call(4, 1.2)
    return {"results": [result]}

def summary_node(state: IOState) -> dict:
    """
    汇总节点 - 收集所有并发任务的结果
    """
    print(f"\n=== 所有任务已完成 ===")
    print(f"总共执行了 {state['task_count']} 个任务")
    print(f"收集到 {len(state['results'])} 个结果:")
    for i, result in enumerate(state['results'], 1):
        print(f"  {i}. {result}")

    return {"results": state["results"] + ["所有任务已完成"]}

# 同步版本用于对比性能
def sync_version():
    """
    同步版本用于性能对比
    """
    print("=== 同步执行版本 ===")
    start_time = time.time()

    results = []
    delays = [1.0, 1.5, 0.8, 1.2]

    for i, delay in enumerate(delays, 1):
        print(f"开始执行同步任务 {i}...")
        time.sleep(delay)  # 模拟阻塞IO
        result = f"同步任务 {i} 的结果"
        results.append(result)
        print(f"完成同步任务 {i}")

    elapsed = time.time() - start_time
    print(f"\n同步执行总耗时: {elapsed:.2f} 秒")
    return results

async def async_version():
    """
    异步版本用于性能对比
    """
    print("\n=== 异步执行版本 ===")
    start_time = time.time()

    # 创建所有任务
    tasks = [
        simulated_api_call(1, 1.0),
        simulated_api_call(2, 1.5),
        simulated_api_call(3, 0.8),
        simulated_api_call(4, 1.2)
    ]

    # 并发执行所有任务
    results = await asyncio.gather(*tasks)

    elapsed = time.time() - start_time
    print(f"\n异步执行总耗时: {elapsed:.2f} 秒")
    return results

def build_async_graph():
    """
    构建LangGraph异步工作流
    """
    builder = StateGraph(IOState)

    # 添加节点
    builder.add_node("io_task_1", io_task_1)
    builder.add_node("io_task_2", io_task_2)
    builder.add_node("io_task_3", io_task_3)
    builder.add_node("io_task_4", io_task_4)
    builder.add_node("summary", summary_node)

    # 添加边 - 所有IO任务从START并行开始
    builder.add_edge(START, "io_task_1")
    builder.add_edge(START, "io_task_2")
    builder.add_edge(START, "io_task_3")
    builder.add_edge(START, "io_task_4")

    # 所有IO任务完成后汇聚到summary节点
    builder.add_edge("io_task_1", "summary")
    builder.add_edge("io_task_2", "summary")
    builder.add_edge("io_task_3", "summary")
    builder.add_edge("io_task_4", "summary")
    builder.add_edge("summary", END)

    # 编译图
    return builder.compile()

async def main():
    """
    主函数 - 演示异步并发IO任务的优势
    """
    print("LangGraph 异步并发IO任务演示")
    print("=" * 50)

    # 1. 先展示传统的同步执行方式
    sync_results = sync_version()

    # 2. 展示纯异步执行方式
    async_results = await async_version()

    # 3. 展示使用LangGraph的异步工作流
    print("\n=== LangGraph异步工作流版本 ===")
    start_time = time.time()

    # 构建异步图
    graph = build_async_graph()

    # 执行图
    result = await graph.ainvoke({
        "results": [],
        "task_count": 4
    })

    elapsed = time.time() - start_time
    print(f"\nLangGraph异步工作流总耗时: {elapsed:.2f} 秒")

    # 4. 性能对比总结
    print("\n=== 性能对比总结 ===")
    print("通过异步并发执行IO密集型任务，可以显著提升性能:")
    print("- 同步执行: 任务依次执行，总耗时为各任务耗时之和")
    print("- 异步执行: 任务并发执行，总耗时近似于最耗时的任务")
    print("- LangGraph异步工作流: 提供了结构化的异步任务编排能力")

if __name__ == "__main__":
    # 运行主函数
    asyncio.run(main())
```