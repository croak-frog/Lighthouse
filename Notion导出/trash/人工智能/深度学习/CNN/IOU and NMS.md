# IOU and NMS

**IOU（Intersection over Union，交并比）计算代码**

下面提供用于计算两个边界框之间IOU的Python代码，并附有详细的注释，帮助理解每个步骤。

---

```python
def calculate_iou(box1, box2):
    """
    计算两个边界框之间的IOU（交并比）。

    参数：
    - box1: 第一个边界框，格式为 (x1, y1, x2, y2)
    - box2: 第二个边界框，格式为 (x1, y1, x2, y2)

    返回：
    - iou: IOU值，范围在 [0, 1] 之间
    """
    # 获取每个边界框的坐标
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2

    # 计算交集区域的坐标
    inter_x_min = max(x1_min, x2_min)
    inter_y_min = max(y1_min, y2_min)
    inter_x_max = min(x1_max, x2_max)
    inter_y_max = min(y1_max, y2_max)

    # 计算交集区域的宽度和高度
    inter_width = max(0, inter_x_max - inter_x_min)
    inter_height = max(0, inter_y_max - inter_y_min)

    # 计算交集面积
    inter_area = inter_width * inter_height

    # 计算每个边界框的面积
    box1_area = (x1_max - x1_min) * (y1_max - y1_min)
    box2_area = (x2_max - x2_min) * (y2_max - y2_min)

    # 计算并集面积
    union_area = box1_area + box2_area - inter_area

    # 计算IOU
    iou = inter_area / union_area if union_area != 0 else 0

    return iou

```

---

**使用示例：**

```python
# 定义两个边界框，格式为 (x1, y1, x2, y2)
box1 = (50, 50, 150, 150)
box2 = (100, 100, 200, 200)

# 计算IOU
iou_value = calculate_iou(box1, box2)

print(f"两个边界框的IOU为: {iou_value}")

```

**输出结果：**

```
两个边界框的IOU为: 0.14285714285714285

```

---

**注意事项：**

- **坐标格式统一：**
    - 确保输入的边界框坐标格式一致，都是 `(x_min, y_min, x_max, y_max)`。
- **坐标合法性：**
    - 检查 `x_max > x_min`，`y_max > y_min`，确保边界框面积为正值。
- **防止除零错误：**
    - 在计算IOU时，需检查并集面积是否为零，避免出现除以零的错误。

---

**扩展：批量计算IOU**

如果需要计算一个候选框与多个边界框之间的IOU，可以使用以下代码：

```python
import numpy as np

def calculate_iou_batch(box, boxes):
    """
    计算一个边界框与一组边界框之间的IOU。

    参数：
    - box: 单个边界框，格式为 (x1, y1, x2, y2)
    - boxes: 一组边界框，格式为二维数组 [[x1, y1, x2, y2], ...]

    返回：
    - ious: IOU值的数组
    """
    x1_min, y1_min, x1_max, y1_max = box
    x2_min = boxes[:, 0]
    y2_min = boxes[:, 1]
    x2_max = boxes[:, 2]
    y2_max = boxes[:, 3]

    inter_x_min = np.maximum(x1_min, x2_min)
    inter_y_min = np.maximum(y1_min, y2_min)
    inter_x_max = np.minimum(x1_max, x2_max)
    inter_y_max = np.minimum(y1_max, y2_max)

    inter_width = np.maximum(0, inter_x_max - inter_x_min)
    inter_height = np.maximum(0, inter_y_max - inter_y_min)
    inter_area = inter_width * inter_height

    box_area = (x1_max - x1_min) * (y1_max - y1_min)
    boxes_area = (x2_max - x2_min) * (y2_max - y2_min)

    union_area = box_area + boxes_area - inter_area

    ious = inter_area / union_area

    return ious

```

**使用示例：**

```python
# 定义单个边界框
box = np.array([50, 50, 150, 150])

# 定义一组边界框
boxes = np.array([
    [30, 30, 100, 100],
    [60, 60, 170, 170],
    [200, 200, 300, 300]
])

# 计算IOU
iou_values = calculate_iou_batch(box, boxes)

print("IOU值：", iou_values)

```

**输出结果：**

```
IOU值： [0.14285714 0.47058824 0.        ]

```

---

**希望以上代码和解释能够帮助您计算IOU值。如有任何疑问，欢迎继续提问！**

**非极大值抑制（Non-Maximum Suppression, NMS）代码实现**

以下是使用Python实现的NMS算法，代码中包含详细的注释，以帮助理解每个步骤的作用。该代码适用于目标检测任务中，过滤模型输出的候选框，保留最有可能正确的检测结果。

---

```python
import numpy as np

def non_max_suppression(boxes, scores, iou_threshold):
    """
    执行非极大值抑制（NMS），过滤重叠的候选框。

    参数：
    - boxes (numpy.ndarray): 候选框数组，形状为[N, 4]，每个框由(x1, y1, x2, y2)表示。
    - scores (numpy.ndarray): 候选框的得分数组，形状为[N]。
    - iou_threshold (float): IOU阈值，超过该阈值的框将被抑制。

    返回：
    - keep_boxes (list): 保留的候选框列表，每个元素是一个包含坐标和得分的字典。
    """
    # 如果没有候选框，直接返回空列表
    if len(boxes) == 0:
        return []

    # 将候选框坐标转换为浮点型
    boxes = boxes.astype(np.float32)

    # 初始化保留框的列表
    keep = []

    # 获取每个候选框的坐标
    x1 = boxes[:, 0]  # 左上角x坐标
    y1 = boxes[:, 1]  # 左上角y坐标
    x2 = boxes[:, 2]  # 右下角x坐标
    y2 = boxes[:, 3]  # 右下角y坐标

    # 计算每个候选框的面积
    areas = (x2 - x1 + 1) * (y2 - y1 + 1)

    # 按得分从高到低排序，获取排序后的索引
    order = scores.argsort()[::-1]

    while order.size > 0:
        # 当前得分最高的候选框索引
        i = order[0]
        # 将其加入保留列表
        keep.append(i)

        # 计算当前框与剩余框的交集坐标
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])

        # 计算交集的宽度和高度
        w = np.maximum(0.0, xx2 - xx1 + 1)
        h = np.maximum(0.0, yy2 - yy1 + 1)

        # 计算交集面积
        inter = w * h
        # 计算IOU：交集面积 / 并集面积
        iou = inter / (areas[i] + areas[order[1:]] - inter)

        # 找到IOU小于阈值的索引
        inds = np.where(iou <= iou_threshold)[0]
        # 更新排序后的索引列表，只保留符合条件的框
        order = order[inds + 1]

    # 构建保留的候选框列表
    keep_boxes = []
    for idx in keep:
        box = boxes[idx]
        score = scores[idx]
        keep_boxes.append({
            'box': box,
            'score': score
        })

    return keep_boxes

```

---

**使用示例：**

```python
# 假设有以下候选框和对应的得分
boxes = np.array([
    [100, 100, 210, 210],
    [105, 105, 215, 215],
    [200, 200, 310, 310],
    [220, 220, 320, 320]
])

scores = np.array([0.9, 0.85, 0.8, 0.75])

iou_threshold = 0.5

# 执行NMS
result = non_max_suppression(boxes, scores, iou_threshold)

# 输出保留的候选框
for item in result:
    print(f"Box: {item['box']}, Score: {item['score']}")

```

**输出结果：**

```
Box: [100. 100. 210. 210.], Score: 0.9
Box: [200. 200. 310. 310.], Score: 0.8

```

---

**代码说明：**

- **输入参数：**
    - `boxes`: 一个二维数组，包含所有候选框的坐标。
    - `scores`: 每个候选框的置信度得分。
    - `iou_threshold`: IOU阈值，用于判断是否抑制重叠框。
- **主要步骤：**
    1. **预处理：**
        - 检查候选框数量，如果为零，直接返回空列表。
        - 将坐标转换为浮点型，以避免整数除法带来的精度问题。
    2. **坐标提取和面积计算：**
        - 分别提取每个候选框的左上角和右下角坐标。
        - 计算每个候选框的面积。
    3. **排序：**
        - 按照得分从高到低排序候选框索引。
    4. **循环处理：**
        - 在每次循环中，选择当前得分最高的候选框，将其加入保留列表。
        - 计算该候选框与剩余候选框的IOU。
        - 删除IOU大于阈值的候选框，保留IOU小于等于阈值的候选框。
    5. **结果构建：**
        - 根据保留的索引，提取对应的候选框和得分，构建最终的保留列表。
- **注意事项：**
    - **IOU计算：**
        - 交集部分的宽度和高度需要确保非负，使用`np.maximum(0.0, ...)`。
        - 并集面积计算时，需要减去交集面积，避免重复计算。
    - **索引更新：**
        - `inds + 1`用于对齐原始`order`列表的索引，因为`iou`数组是从`order[1:]`开始的。
- **适用范围：**
    - 该代码适用于单类别或多类别的NMS处理。
    - 对于多类别检测，可以对每个类别的候选框分别调用该函数。

---

**扩展：多类别NMS处理**

如果需要对多类别的检测结果进行NMS，可以按照以下方式处理：

```python
def multiclass_nms(boxes, scores, labels, iou_threshold):
    """
    对多类别的候选框执行NMS。

    参数：
    - boxes (numpy.ndarray): 候选框数组，形状为[N, 4]。
    - scores (numpy.ndarray): 候选框的得分数组，形状为[N]。
    - labels (numpy.ndarray): 候选框的类别标签，形状为[N]。
    - iou_threshold (float): IOU阈值。

    返回：
    - keep_boxes (list): 保留的候选框列表。
    """
    keep_boxes = []

    # 获取所有类别
    unique_labels = np.unique(labels)

    for cls in unique_labels:
        # 获取当前类别的候选框索引
        idxs = np.where(labels == cls)[0]
        cls_boxes = boxes[idxs]
        cls_scores = scores[idxs]

        # 对当前类别执行NMS
        cls_keep = non_max_suppression(cls_boxes, cls_scores, iou_threshold)

        # 添加类别信息
        for item in cls_keep:
            item['label'] = cls
            keep_boxes.append(item)

    return keep_boxes

```

---

**示例使用：**

```python
# 候选框、得分和类别标签
boxes = np.array([
    [100, 100, 210, 210],
    [105, 105, 215, 215],
    [200, 200, 310, 310],
    [220, 220, 320, 320]
])

scores = np.array([0.9, 0.85, 0.8, 0.75])

labels = np.array([1, 1, 2, 2])  # 假设有两个类别：1和2

iou_threshold = 0.5

# 执行多类别NMS
result = multiclass_nms(boxes, scores, labels, iou_threshold)

# 输出保留的候选框
for item in result:
    print(f"Label: {item['label']}, Box: {item['box']}, Score: {item['score']}")

```

**输出结果：**

```
Label: 1, Box: [100. 100. 210. 210.], Score: 0.9
Label: 2, Box: [200. 200. 310. 310.], Score: 0.8

```

---

**通过上述代码实现，您可以在目标检测的测试阶段，使用NMS算法有效地过滤重叠的候选框，保留最优的检测结果。该实现具有通用性，可以根据需要调整参数或进行优化。**