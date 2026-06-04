def quick_sort(arr):
    if len(arr) <= 1:
        return arr

    # Choix du pivot
    pivot_index = int(len(arr) / 2)

    # Diviser la liste en deux sous-listes autour du pivot
    left_half = [x for i, x in enumerate(arr) if i < pivot_index and x <= arr[pivot_index]]
    middle = [arr[pivot_index]]
    right_half = [x for i, x in enumerate(arr) if i > pivot_index and x >= arr[pivot_index]]

    # Récurseivement appeler QuickSort sur les sous-listes et mélanger leurs résultats
    left_sorted = quick_sort(left_half)
    middle_sorted = []
    while len(middle) > 0:
        middle_sorted.append(middle.pop())
    right_sorted = quick_sort(right_half)

    # Combinez les sous-listes triées
    return merge(left_sorted, middle_sorted, right_sorted)


def merge(left, middle, right):
    merged = []
    left_index = 0
    middle_index = 0
    right_index = 0

    while left_index < len(left) and middle_index < len(middle) and right_index < len(right):
        if left[left_index] <= middle[middle_index]:
            merged.append(left[left_index])
            left_index += 1
        elif middle[middle_index] <= right[right_index]:
            merged.append(middle[middle_index])
            middle_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1

    while left_index < len(left):
        merged.append(left[left_index])
        left_index += 1
    while middle_index < len(middle):
        merged.append(middle[middle_index])
        middle_index += 1
    while right_index < len(right):
        merged.append(right[right_index])
        right_index += 1

    return merged   


if __name__ == "__main__":
    arr = [64, 34, 25, 12, 22, 11, 90]
    print(" liste avant tri : ", arr)
    sorted_arr = quick_sort(arr)
    print(" liste après tri : ", sorted_arr)