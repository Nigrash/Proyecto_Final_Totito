class TreeNode:
    def __init__(self, board_state, move=None, player=None):
        self.board_state = board_state
        self.move = move
        self.player = player
        self.weight = 1.0
        self.wins = 0
        self.losses = 0
        self.draws = 0
        self.visits = 0
        self.children = None
        self.next_sibling = None
        self.parent = None

    def add_child(self, child_node):
        child_node.parent = self
        if self.children is None:
            self.children = child_node
        else:
            current = self.children
            while current.next_sibling is not None:
                current = current.next_sibling
            current.next_sibling = child_node

    def get_children_list(self):
        result = []
        current = self.children
        while current is not None:
            result.append(current)
            current = current.next_sibling
        return result

    def __repr__(self):
        return f"TreeNode(move={self.move}, player={self.player}, weight={self.weight:.2f})"


class BTreeNode:
    def __init__(self, t):
        from structures.linear import LinkedList
        self.t = t
        self.keys = LinkedList()
        self.values = LinkedList()
        self.children = LinkedList()
        self.is_leaf = True
        self.n = 0

    def get_key(self, i):
        return self.keys.get(i)

    def get_value(self, i):
        return self.values.get(i)

    def get_child(self, i):
        return self.children.get(i)


class LinkedListNode:
    def __init__(self, data=None):
        self.data = data
        self.next = None


class StackNode:
    def __init__(self, data=None):
        self.data = data
        self.next = None


class QueueNode:
    def __init__(self, data=None):
        self.data = data
        self.next = None
