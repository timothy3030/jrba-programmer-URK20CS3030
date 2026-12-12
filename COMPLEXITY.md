# Big-O of my Task 1 functions

n = number of items in the list, V = number of towns, E = number of roads.

| Function | Time | Space | Why |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Every step throws away half of the list, and I only keep three numbers (low, high, mid). |
| merge_sort | O(n log n) | O(n) | The list is cut in half about log n times, and at each level all n items are merged once. The merged lists need extra space for n items. |
| find_duplicates | O(n) | O(n) | I go through the ids once and count them in a dict, which is fast for each id. Only the few repeated ids get sorted at the end. |
| top_k_heaviest | O(n log n) | O(n) | I sort all the parcels once (heaviest first, then by id) and take the first k. Sorting is the slow part. |
| shortest_route | O((V + E) log V) | O(V + E) | Dijkstra with a heap: each road can add one entry to the heap, and adding or removing from a heap costs log V. The heap and the dicts grow with the towns and roads. |
