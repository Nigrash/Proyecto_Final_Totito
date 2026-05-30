from structures.nodes import LinkedListNode, StackNode, QueueNode


class LinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def append(self, data):
        new_node = LinkedListNode(data)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self.size += 1

    def get(self, index):
        if index < 0 or index >= self.size:
            return None
        current = self.head
        for _ in range(index):
            current = current.next
        return current.data

    def set(self, index, data):
        if index < 0 or index >= self.size:
            return False
        current = self.head
        for _ in range(index):
            current = current.next
        current.data = data
        return True

    def insert(self, index, data):
        new_node = LinkedListNode(data)
        if index == 0:
            new_node.next = self.head
            self.head = new_node
            self.size += 1
            return
        current = self.head
        for _ in range(index - 1):
            if current is None:
                return
            current = current.next
        new_node.next = current.next
        current.next = new_node
        self.size += 1

    def remove(self, index):
        if index < 0 or index >= self.size:
            return None
        if index == 0:
            data = self.head.data
            self.head = self.head.next
            self.size -= 1
            return data
        current = self.head
        for _ in range(index - 1):
            current = current.next
        data = current.next.data
        current.next = current.next.next
        self.size -= 1
        return data

    def pop_last(self):
        if self.size == 0:
            return None
        return self.remove(self.size - 1)

    def is_empty(self):
        return self.size == 0

    def to_python_list(self):
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self.size

    def __iter__(self):
        current = self.head
        while current is not None:
            yield current.data
            current = current.next


class Stack:
    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, data):
        new_node = StackNode(data)
        new_node.next = self.top
        self.top = new_node
        self.size += 1

    def pop(self):
        if self.is_empty():
            return None
        data = self.top.data
        self.top = self.top.next
        self.size -= 1
        return data

    def peek(self):
        if self.is_empty():
            return None
        return self.top.data

    def is_empty(self):
        return self.top is None

    def __len__(self):
        return self.size


class Queue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, data):
        new_node = QueueNode(data)
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return data

    def is_empty(self):
        return self.front is None

    def __len__(self):
        return self.size
