def binary_search(arr, target):
    """
    Recherche le target dans la liste arr triée.
    
    Parameters:
    arr (list): Liste triée d'entiers.
    target (int): Valeur à chercher.
    
    Returns:
    int: Index de target dans arr, ou -1 si absent.
    """
    
    # Définition des limites
    low = 0
    high = len(arr) - 1
    
    # Recherche binaire
    while low <= high:
        mid = (low + high) // 2
        
        # Récupération du valeur de arr[mid]
        color = arr[mid]
        
        # Compare la valeur de color avec le target
        if color == target:
            return mid  # Index trouvé
        elif color < target:
            low = mid + 1  # Recherche dans l'hémisphère supérieur
        else:
            high = mid - 1  # Recherche dans l'hémisphère inférieur
    
    # Si le target n'est pas trouvé, renvoie -1
    return -1


def binary_search_recursive(arr, target, low=None, high=None):
    """
    Recherche le target dans la liste arr triée de manière récursive.
    
    Parameters:
    arr (list): Liste triée d'entiers.
    target (int): Valeur à chercher.
    low (int): Index initial du début de la recherche (par défaut, 0).
    high (int): Index final de la recherche (par défaut, -1).
    
    Returns:
    int: Index de target dans arr, ou -1 si absent.
    """
    
    # Définition des limites
    if low is None:
        low = 0
    if high is None:
        high = len(arr) - 1
    
    # Récupération du valeur de arr[mid]
    color = arr[(low + high) // 2]
    
    # Compare la valeur de color avec le target
    if color == target:
        return (low + high) // 2  # Index trouvé
    elif color < target:
        return binary_search_recursive(arr, target, low + (high - low) // 2 + 1, high)
    else:
        return binary_search_recursive(arr, target, low, low + (high - low) // 2 - 1)


import pytest

def test_binary_search_iterative():
    arr = [1, 3, 5, 7, 9]
    target = 3
    assert binary_search(arr, target) == 1

def test_binary_search_recursive():
    arr = [1, 3, 5, 7, 9]
    target = 3
    assert binary_search_recursive(arr, target) == 1

def test_binary_search_not_found_iterative():
    arr = [1, 3, 5, 7, 9]
    target = 10
    assert binary_search(arr, target) == -1

def test_binary_search_not_found_recursive():
    arr = [1, 3, 5, 7, 9]
    target = 10
    assert binary_search_recursive(arr, target) == -1

def test_binary_search_empty_list_iterative():
    arr = []
    target = 1
    assert binary_search(arr, target) == -1

def test_binary_search_empty_list_recursive():
    arr = []
    target = 1
    assert binary_search_recursive(arr, target) == -1


# Test la fonction generee
def test_binary_search():
    arr = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]

    # Element present
    assert binary_search(arr, 7) == 3
    assert binary_search(arr, 1) == 0
    assert binary_search(arr, 19) == 9

    # Element absent
    assert binary_search(arr, 0) == -1
    assert binary_search(arr, 20) == -1
    assert binary_search(arr, 8) == -1

    # Cas limites
    assert binary_search([], 5) == -1
    assert binary_search([42], 42) == 0
    assert binary_search([42], 10) == -1
