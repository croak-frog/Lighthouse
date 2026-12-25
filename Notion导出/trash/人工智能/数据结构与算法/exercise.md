# exercise

插入排序

```python
def insertion_sort(arr):
		for i in range(1,len(arr)):
				key = arr[i]
				j = i-1
				while j >= 0 and key < arr[j]:
						arr[j+1] = arr[j]
						j -= 1
				arr[j+1] = key
		
		return arr
		
```

时间复杂度：1+2+。。。+n-1 = (1+n-1)(n-1)/2 = n2

空间复杂度；1

快速排序

```python
def quick_sort(arr):
		if len(arr) <= 1:
				return arr
		pivot = arr[-1]
		left = [x for x in arr[:-1] if x < pivot]
		right = [x for x in arr[:-1] if x >= pivot]
		
		return quick_sort(left) + [pivot] + quick_sort(right)
```

时间复杂度：最坏:O(n^2),平均：O(nlogn)

空间复杂度：最坏:O(n),平均：O(logn)

```python
def quick_sort(arr):
		if len(arr) <= 1 :
				return arr
		 pivot = arr[-1]
		 left = [x for x in arr[:-1] if x <= pivot]
		 right = [x for x in arr[:-1] if x > pivot]
		 
		 return quick_sort(left) + pivot + quick_sort(right)
```

```python
def merge_sort(arr):
	if len(arr) <= 1 :
		return arr
	mid = len(arr)//2
	left = merge_sort(arr[:mid])
	right= merge_sort(arr[mid:])
	
	return merge(left,right)
	
	def merge(left,right):
		
```