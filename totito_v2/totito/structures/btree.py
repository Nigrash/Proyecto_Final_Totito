
from structures.nodes import BTreeNode
from structures.linear import LinkedList


class BTree:
    """
    Árbol B con grado mínimo t configurable.
    Almacena el historial de partidas indexado por ID de partida.
    """
    def __init__(self, t=3):
        self.t = t          
        self.root = BTreeNode(t)
        self.total_records = 0

    def search(self, key, node=None):
        """Busca una clave en el árbol. Retorna (nodo, índice) o None"""
        if node is None:
            node = self.root

        i = 0
        while i < node.n and key > node.get_key(i):
            i += 1

        if i < node.n and key == node.get_key(i):
            return (node, i)

        if node.is_leaf:
            return None

        return self.search(key, node.get_child(i))

    def insert(self, key, value):
        """Inserta un par clave-valor en el árbol B"""
        root = self.root

        if root.n == 2 * self.t - 1:
            new_root = BTreeNode(self.t)
            new_root.is_leaf = False
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root

        self._insert_non_full(self.root, key, value)
        self.total_records += 1

    def _insert_non_full(self, node, key, value):
        i = node.n - 1

        if node.is_leaf:
            node.keys.append(None)
            node.values.append(None)
            node.n += 1

            j = node.n - 1
            while j > 0 and node.get_key(j - 1) > key:
                node.keys.set(j, node.get_key(j - 1))
                node.values.set(j, node.get_value(j - 1))
                j -= 1
            node.keys.set(j, key)
            node.values.set(j, value)
        else:
            while i >= 0 and node.get_key(i) > key:
                i -= 1
            i += 1

            child = node.get_child(i)
            if child.n == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.get_key(i):
                    i += 1

            self._insert_non_full(node.get_child(i), key, value)

    def _split_child(self, parent, i):
        """Divide el hijo i del nodo padre"""
        t = self.t
        child = parent.get_child(i)
        new_node = BTreeNode(t)
        new_node.is_leaf = child.is_leaf
        new_node.n = t - 1

        for j in range(t - 1):
            new_node.keys.append(child.get_key(j + t))
            new_node.values.append(child.get_value(j + t))

        if not child.is_leaf:
            for j in range(t):
                new_node.children.append(child.get_child(j + t))

        median_key = child.get_key(t - 1)
        median_val = child.get_value(t - 1)

        old_keys = child.keys
        old_vals = child.values
        old_children = child.children
        child.keys = LinkedList()
        child.values = LinkedList()
        child.children = LinkedList()
        child.n = t - 1

        for j in range(t - 1):
            child.keys.append(old_keys.get(j))
            child.values.append(old_vals.get(j))

        if not child.is_leaf:
            for j in range(t):
                child.children.append(old_children.get(j))

        parent.keys.append(None)
        parent.values.append(None)
        parent.children.append(None)
        parent.n += 1

        j = parent.n - 1
        while j > i + 1:
            parent.children.set(j, parent.get_child(j - 1))
            j -= 1
        parent.children.set(i + 1, new_node)

        j = parent.n - 1
        while j > i:
            parent.keys.set(j, parent.get_key(j - 1))
            parent.values.set(j, parent.get_value(j - 1))
            j -= 1
        parent.keys.set(i, median_key)
        parent.values.set(i, median_val)

    def get_all_records(self):
        """Retorna todos los registros en orden (in-order traversal)"""
        records = LinkedList()
        self._inorder(self.root, records)
        return records

    def _inorder(self, node, records):
        if node is None:
            return
        i = 0
        while i < node.n:
            if not node.is_leaf:
                self._inorder(node.get_child(i), records)
            records.append((node.get_key(i), node.get_value(i)))
            i += 1
        if not node.is_leaf:
            self._inorder(node.get_child(node.n), records)

    def get_total(self):
        return self.total_records

    def get_tree_info(self):
        """Info del árbol para visualización"""
        info = {
            'degree': self.t,
            'total': self.total_records,
            'height': self._height(self.root)
        }
        return info

    def _height(self, node):
        if node is None or node.is_leaf:
            return 1
        return 1 + self._height(node.get_child(0))

    def reset(self):
        """Reinicia el árbol B"""
        self.root = BTreeNode(self.t)
        self.total_records = 0
