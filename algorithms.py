"""Task 1 - search, sort and route functions for Vaigai Parcel Service."""
import heapq


# AI-assisted (Claude), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in an ascending list with no repeats, or -1."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# AI-assisted (Claude), checked by me
def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item); stable; input is not changed."""
    if key is None:
        key = lambda item: item
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # <= keeps the left item first when keys are equal, so the sort is stable
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def find_duplicates(ids):
    """Return the ids that appear more than once, each once, sorted A-Z (O(n) counting)."""
    counts = {}
    for parcel_id in ids:
        counts[parcel_id] = counts.get(parcel_id, 0) + 1
    repeated = [parcel_id for parcel_id, count in counts.items() if count > 1]
    return sorted(repeated)


def top_k_heaviest(parcels, k):
    """Return ids of the k heaviest parcels, heaviest first; ties -> smaller id first."""
    if k <= 0:
        return []
    ordered = sorted(parcels, key=lambda p: (-p[1], p[0]))
    return [parcel_id for parcel_id, _weight in ordered[:k]]
