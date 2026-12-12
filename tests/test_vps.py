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


# ---------- models.py ----------

def three_parcel_hub():
    hub = models.Hub("Tiruchirappalli")
    hub.add(models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard"))
    hub.add(models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express"))
    hub.add(models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile"))
    return hub


def test_charges_for_each_service():
    assert models.make_parcel("VPS1002", "K", "T", 0.8, " EXPRESS ").charge() == 90
    fragile = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert fragile.charge() == 305
    assert type(fragile) is models.FragileParcel
    assert isinstance(fragile, models.StandardParcel)
    assert models.StandardParcel("VPS1001", "A", "B", 30).charge() == 640


@pytest.mark.parametrize("parcel_id, sender, weight", [
    ("VPS12", "A", 2), ("VPS1001", "   ", 2), ("VPS1001", "A", 0), ("VPS1001", "A", 30.5),
    ("VPS1001", "A", -2), ("VPS1001", "A", True), ("VPS1001", "A", "5"),
])
def test_parcel_rejects_bad_input(parcel_id, sender, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, sender, "B", weight)


def test_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


def test_status_changes_and_history():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    for _ in range(3):
        p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()
    with pytest.raises(models.InvalidStatusError):
        models.make_parcel("VPS1002", "A", "B", 1, "standard").mark_returned()


def test_hub_operations():
    hub = three_parcel_hub()
    assert len(hub) == 3
    assert hub.total_revenue() == 495
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "X", "Y", 1, "standard"))
    assert hub.find("VPS9999") is None
    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}
    assert [p.parcel_id for p in hub.parcels_for("Madurai")] == ["VPS1001"]
    assert [p.parcel_id for p in hub] == ["VPS1001", "VPS1002", "VPS1003"]


def test_to_dict_and_repr():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.to_dict() == {"parcel_id": "VPS1001", "sender": "Sri Ganesh Stores",
                           "destination": "Madurai", "service": "standard",
                           "weight_kg": 2.5, "charge": 100}
    assert repr(p) == "StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)"


# ---------- vps.py ----------

def test_load_bookings_valid_and_rejected():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [r["line"] for r in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"
    assert hub.find("VPS1011").weight_kg == 9.1


def test_summary_prints_four_exact_lines(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "Valid bookings: 11",
        "Rejected rows: 7",
        "Total charge: Rs 2085",
        "By service: express=4, fragile=3, standard=4",
    ]


def test_export_creates_folder_and_json(tmp_path, capsys):
    import json
    out_file = tmp_path / "new_folder" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out_file)]) == 0
    report = json.loads(out_file.read_text(encoding="utf-8"))
    assert report["valid_count"] == 11
    assert report["total_charge"] == 2085
    assert len(report["rejected"]) == 7
    assert report["parcels"][0] == {"parcel_id": "VPS1001", "sender": "Sri Ganesh Stores",
                                    "destination": "Madurai", "service": "standard",
                                    "weight_kg": 2.5, "charge": 100}
    assert "(11 parcels)" in capsys.readouterr().out


def test_route_found_and_not_found(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ["Tiruchirappalli -> Dindigul -> Madurai (165 km)",
                   "No route from Tiruchirappalli to Rameswaram"]


def test_errors_go_to_stderr_with_exit_code_1(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert vps.main(["summary", "missing.csv"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.splitlines() == ["Error: Unknown town: Trichy",
                                         "Error: file not found: missing.csv"]


# ---------- billing.py (one test per bug) ----------

def test_bug1_round_up_kg_always_rounds_up():
    assert billing.round_up_kg(2.3) == 3
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_bug2_chargeable_weight_uses_the_higher_weight():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_bug3_parse_amount_handles_commas():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


@pytest.mark.parametrize("amount, percent", [(4999, 0), (5000, 5), (19999, 5), (20000, 10)])
def test_bug4_discount_includes_slab_boundary(amount, percent):
    assert billing.discount_percent(amount) == percent


def test_bug5_add_line_starts_a_new_list_each_time():
    billing.add_line("Parcel VPS1001", 100)
    assert billing.add_line("Parcel VPS1002", 90) == [{"description": "Parcel VPS1002", "amount": 90}]


def test_bug6_invoice_total_counts_every_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    single = billing.invoice_total([{"amount": 4000}])
    assert single["total"] == 4720 and single["gst"] == 720 and single["discount"] == 0
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}
