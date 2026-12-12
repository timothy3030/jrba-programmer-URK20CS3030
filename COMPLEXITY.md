# Complexity of the Task 1 functions

n = number of items, k = number asked for, V = towns, E = roads.

| Function | Time | Space | Reason |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Each step halves the search range, and only `low`, `high` and `mid` are stored. |
| merge_sort | O(n log n) | O(n) | The list is halved about log n times and each level merges all n items; merging needs new lists of size n. |
| find_duplicates | O(n + d log d) ≈ O(n) | O(n) | One pass counts ids in a dict (O(1) per id); only the d repeated ids are sorted, and d is usually tiny. |
| top_k_heaviest | O(n log n) | O(n) | All parcels are sorted by (-weight, id) once, then the first k are sliced off. |
| shortest_route | O((V + E) log V) | O(V + E) | Dijkstra: every road can push one entry onto the heap and each push/pop costs O(log V); `best`, `previous` and the heap grow with V and E. |
