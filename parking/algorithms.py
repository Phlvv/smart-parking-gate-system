"""Algoritma buatan sendiri sebagai pembanding terhadap fungsi bawaan Python."""


def linear_search(items, key_fn, target):
    """O(n): periksa elemen satu per satu."""
    for i, it in enumerate(items):
        if key_fn(it) == target:
            return i
    return -1


def merge_sort(items, key=lambda x: x):
    """Merge Sort stabil, O(n log n) waktu, O(n) ruang."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):   # strict '<' menjaga kestabilan
            out.append(right[j]); j += 1
        else:
            out.append(left[i]); i += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out
