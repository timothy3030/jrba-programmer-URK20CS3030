import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out

# ---- my own tests below ----


# ---------- algorithms.py ----------

def test_binary_search_first_last_missing_empty():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 21) == 3
    assert algorithms.binary_search(items, 3) == 0
    assert algorithms.binary_search(items, 55) == 5
    assert algorithms.binary_search(items, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_returns_new_list():
    data = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(data) == [3, 7, 7, 19, 25, 42]
    assert data == [42, 7, 19, 7, 3, 25]


def test_merge_sort_is_stable():
    rows = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1002", "Thanjavur"),
            ("VPS1011", "Madurai"), ("VPS1005", "Kumbakonam")]
    result = algorithms.merge_sort(rows, key=lambda r: r[1])
    assert [r[0] for r in result] == ["VPS1003", "VPS1005", "VPS1001", "VPS1011", "VPS1002"]


def test_find_duplicates():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates([]) == []


P = [("VPS1001", 2.5), ("VPS1002", 0.8), ("VPS1003", 12), ("VPS1005", 4.2),
     ("VPS1008", 6.75), ("VPS1011", 9.1), ("VPS1012", 18.4), ("VPS1014", 2),
     ("VPS1016", 5), ("VPS1013", 12)]


def test_top_k_heaviest_ties_and_limits():
    assert algorithms.top_k_heaviest(P, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(P, 0) == []
    assert algorithms.top_k_heaviest(P, -1) == []
    assert len(algorithms.top_k_heaviest(P, 50)) == len(P)


def load_road_graph():
    import csv
    with open("data/roads.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        rows = [(a, b, int(km)) for a, b, km in reader]
    return algorithms.build_graph(rows)


def test_build_graph_is_two_way():
    g = algorithms.build_graph([("A", "B", 5)])
    assert g == {"A": {"B": 5}, "B": {"A": 5}}


@pytest.mark.parametrize("start, end, expected", [
    ("Tiruchirappalli", "Madurai", (165, ["Tiruchirappalli", "Dindigul", "Madurai"])),
    ("Tiruchirappalli", "Kumbakonam", (98, ["Tiruchirappalli", "Thanjavur", "Kumbakonam"])),
    ("Karur", "Kumbakonam", (178, ["Karur", "Tiruchirappalli", "Thanjavur", "Kumbakonam"])),
    ("Madurai", "Ariyalur", (260, ["Madurai", "Dindigul", "Tiruchirappalli", "Perambalur", "Ariyalur"])),
    ("Tiruchirappalli", "Rameswaram", (None, [])),
    ("Madurai", "Madurai", (0, ["Madurai"])),
])
def test_shortest_route(start, end, expected):
    assert algorithms.shortest_route(load_road_graph(), start, end) == expected


def test_shortest_route_unknown_town():
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(load_road_graph(), "Trichy", "Madurai")
