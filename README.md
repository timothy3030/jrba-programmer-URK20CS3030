# Vaigai Parcel Service (VPS) Tool

A small Python tool for Vaigai Parcel Service (a fictional courier company, hub in Tiruchirappalli). It checks a day's bookings CSV, works out the charge for every parcel, finds the shortest van route between towns and contains the fixed monthly billing module. Built for JRBA Section 2 - Software Programmer.

Only the Python standard library and `pytest` are used.

## How to run

Run every command from the top folder of the repository.

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -v             # run all tests
python bench.py                 # timing experiment (Task 1)
```

## Commands of vps.py

| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Reads the bookings file and prints 4 lines: valid bookings, rejected rows, total charge (Rs) and the count by service (A-Z). | 0 = OK, 1 = file not found |
| `python vps.py export <bookings.csv> <output.json>` | Writes a JSON report (`valid_count`, `rejected`, `total_charge`, `parcels`), creating the output folder if needed, and prints `Wrote <output.json> (<n> parcels)`. | 0 = OK, 1 = file not found |
| `python vps.py route <from> <to> [--roads <file>]` | Finds the shortest van route with Dijkstra's algorithm using `data/roads.csv` (or `--roads`). Prints `A -> B -> C (<km> km)` or `No route from <from> to <to>`. | 0 = route found or no route, 1 = unknown town or file not found |

Bad command-line arguments return exit code 2 (from argparse). Errors are printed to stderr, never as a traceback.

## Files

| File | Purpose |
|---|---|
| `algorithms.py` | binary_search, merge_sort, find_duplicates, top_k_heaviest, build_graph, shortest_route |
| `COMPLEXITY.md` | Big-O of each algorithm |
| `bench.py` | Times list vs binary_search vs set look-ups |
| `models.py` | Parcel classes, make_parcel, Hub, InvalidStatusError |
| `vps.py` | The command-line tool |
| `billing.py` | Monthly billing (6 bugs fixed - see `BUGS.md`) |
| `tests/test_vps.py` | pytest tests for all 4 modules |
