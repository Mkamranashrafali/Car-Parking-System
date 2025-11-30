class TreeNode:
    def __init__(self, car):
        self.data = car
        self.left_child = None
        self.right_child = None
        self.height = 1

    def get_height(self):
        return self.height if self else 0

class AVLTree:
    def __init__(self):
        self.root = None

    def get_height(self, node):
        if node is None:
            return 0
        return node.height

    def balance_factor(self, node):
        if node is None:
            return 0
        left_h = self.get_height(node.left_child)
        right_h = self.get_height(node.right_child)
        return left_h - right_h

    def update_height(self, node):
        if node:
            left_h = self.get_height(node.left_child)
            right_h = self.get_height(node.right_child)
            node.height = 1 + max(left_h, right_h)

    def rotate_right(self, node):
        left = node.left_child
        node.left_child = left.right_child
        left.right_child = node
        self.update_height(node)
        self.update_height(left)
        return left

    def rotate_left(self, node):
        right = node.right_child
        node.right_child = right.left_child
        right.left_child = node
        self.update_height(node)
        self.update_height(right)
        return right

    def add(self, vehicle):
        self.root, added = self._insert(self.root, vehicle)
        return added

    def _insert(self, node, vehicle):
        if node is None:
            return TreeNode(vehicle), True

        reg_num = vehicle.registration
        node_reg = node.data.registration

        if reg_num == node_reg:
            return node, False

        if reg_num < node_reg:
            node.left_child, ok = self._insert(node.left_child, vehicle)
        else:
            node.right_child, ok = self._insert(node.right_child, vehicle)

        if not ok:
            return node, False

        self.update_height(node)
        balance = self.balance_factor(node)

        if balance > 1:
            if self.balance_factor(node.left_child) < 0:
                node.left_child = self.rotate_left(node.left_child)
            node = self.rotate_right(node)

        if balance < -1:
            if self.balance_factor(node.right_child) > 0:
                node.right_child = self.rotate_right(node.right_child)
            node = self.rotate_left(node)

        return node, True

    def find(self, plate_number):
        current = self.root
        while current:
            if current.data.registration == plate_number:
                return current.data
            elif plate_number < current.data.registration:
                current = current.left_child
            else:
                current = current.right_child
        return None

    def remove(self, plate_number):
        removed, self.root = self._delete(self.root, plate_number)
        return removed

    def _delete(self, node, plate_number):
        if node is None:
            return None, None

        removed = None

        if plate_number < node.data.registration:
            removed, node.left_child = self._delete(node.left_child, plate_number)
        elif plate_number > node.data.registration:
            removed, node.right_child = self._delete(node.right_child, plate_number)
        else:
            removed = node.data

            if node.left_child is None:
                return removed, node.right_child
            if node.right_child is None:
                return removed, node.left_child

            successor = self._find_min(node.right_child)
            node.data = successor.data
            node.right_child, _ = self._delete(node.right_child, successor.data.registration)

        if node is None:
            return removed, None

        self.update_height(node)
        balance = self.balance_factor(node)

        if balance > 1:
            if self.balance_factor(node.left_child) < 0:
                node.left_child = self.rotate_left(node.left_child)
            node = self.rotate_right(node)

        if balance < -1:
            if self.balance_factor(node.right_child) > 0:
                node.right_child = self.rotate_right(node.right_child)
            node = self.rotate_left(node)

        return removed, node

    def _find_min(self, node):
        while node.left_child:
            node = node.left_child
        return node

    def get_all(self):
        result = []
        self._inorder_walk(self.root, result)
        return result

    def _inorder_walk(self, node, result):
        if node:
            self._inorder_walk(node.left_child, result)
            result.append(node.data)
            self._inorder_walk(node.right_child, result)

    def size(self):
        return self._count(self.root)

    def _count(self, node):
        if node is None:
            return 0
        return 1 + self._count(node.left_child) + self._count(node.right_child)
