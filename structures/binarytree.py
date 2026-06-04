class Node:
    """
    Classe représentant un node de l'arbre binaire de recherche.
    
    Attributes :
        value (int) : la valeur du node.
        left (Node) : le node gauche du current_node.
        right (Node) : le node droit du current_node.
    """
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None

class BinarySearchTree:
    """
    Classe représentant l'arbre binaire de recherche.
    
    Attributes :
        root (Node) : le node racine de l'arbre.
    """
    def __init__(self):
        self.root = None

    def insert(self, value):
        """
        Inserer une valeur dans l'arbre.

        Parameters:
            value (int) : la valeur à inserer.

        Returns:
            BinarySearchTree : le tree avec la valeur inserée.
        """
        if not self.root:
            self.root = Node(value)
            return self
        current_node = self.root
        while True:
            if value < current_node.value:
                if current_node.left is None:
                    current_node.left = Node(value)
                    break
                else:
                    current_node = current_node.left
            elif value > current_node.value:
                if current_node.right is None:
                    current_node.right = Node(value)
                    break
                else:
                    current_node = current_node.right
            else:
                return self

    def search(self, value):
        """
        Chercher une valeur dans l'arbre.

        Parameters:
            value (int) : la valeur à chercher.

        Returns:
            bool : True si la valeur est trouvée, False sinon.
        """
        current_node = self.root
        while current_node:
            if value == current_node.value:
                return True
            elif value < current_node.value:
                current_node = current_node.left
            else:
                current_node = current_node.right
        return False

    def delete(self, value):
        """
        Supprimer une valeur de l'arbre.

        Parameters:
            value (int) : la valeur à supprimer.

        Returns:
            BinarySearchTree : le tree avec la valeur supprimée.
        """
        self.root = self._delete(self.root, value)

    def _delete(self, node, value):
        if not node:
            return None
        if value < node.value:
            node.left = self._delete(node.left, value)
        elif value > node.value:
            node.right = self._delete(node.right, value)
        else:
            if not node.left and not node.right:
                return None
            elif not node.left:
                return node.right
            elif not node.right:
                return node.left
            min_node = self._find_min(node.right)
            node.value = min_node.value
            node.right = self._delete(node.right, min_node.value)
        return node

    def _find_min(self, node):
        current_node = node
        while current_node.left:
            current_node = current_node.left
        return current_node

    def inorder_traversal(self):
        """
        Effectuer un parcours infixe de l'arbre et retourner une liste triée.

        Returns:
            list : une liste des valeurs dans l'arbre.
        """
        result = []
        self._inorder_traversal(self.root, result)
        return result

    def _inorder_traversal(self, node, result):
        if node:
            self._inorder_traversal(node.left, result)
            result.append(node.value)
            self._inorder_traversal(node.right, result)

    def get_height(self):
        """
        Retourner la hauteur de l'arbre.

        Returns:
            int : la hauteur de l'arbre.
        """
        return self._get_height(self.root)

    def _get_height(self, node):
        if not node:
            return 0
        else:
            left_height = self._get_height(node.left)
            right_height = self._get_height(node.right)
            return max(left_height, right_height) + 1

    def is_balanced(self):
        """
        Verifier si l'arbre est équilibré.

        Returns:
            bool : True si l'arbre est équilibré, False sinon.
        """
        return self._is_balanced(self.root)

    def _is_balanced(self, node):
        if not node:
            return True
        left_height = self._get_height(node.left)
        right_height = self._get_height(node.right)
        return (abs(left_height - right_height) <= 1) and self._is_balanced(node.left) and self._is_balanced(node.right)

# Test complet
bst = BinarySearchTree()

# Insertion
values = [50, 30, 70, 20, 40, 60, 80]
for val in values:
    bst.insert(val)

# Recherche
assert bst.search(40) == True
assert bst.search(100) == False

# Parcours
assert bst.inorder_traversal() == [20, 30, 40, 50, 60, 70, 80]

# Hauteur
print(f"Hauteur: {bst.get_height()}")  # Doit etre 2 pour cet arbre equilibre

# Suppression
bst.delete(30)
assert bst.search(30) == False


print("Inorder traversal : ", bst.inorder_traversal())  # [20, 30, 40, 50, 60, 70, 80]
print("Is balanced : ", bst.is_balanced())  # True