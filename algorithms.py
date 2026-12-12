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


def build_graph(rows):
    """Build a two-way road graph {town: {neighbour: km}} from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


# AI-assisted (Claude), checked by me
def shortest_route(graph, start, end):
    """Return (total_km, [start, ..., end]) using Dijkstra with heapq, or (None, [])."""
    for town in (start, end):
        if town not in graph:
            raise ValueError(f"Unknown town: {town}")
    if start == end:
        return 0, [start]

    best = {start: 0}          # shortest km found so far to each town
    previous = {}              # town -> town we came from on the best path
    heap = [(0, start)]
    visited = set()
    while heap:
        km_so_far, town = heapq.heappop(heap)
        if town in visited:
            continue
        visited.add(town)
        if town == end:
            break
        for neighbour, km in graph[town].items():
            new_km = km_so_far + km
            if neighbour not in best or new_km < best[neighbour]:
                best[neighbour] = new_km
                previous[neighbour] = town
                heapq.heappush(heap, (new_km, neighbour))

    if end not in best:
        return None, []
    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path.reverse()
    return best[end], path
