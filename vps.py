"""Task 3 - command-line tool for Vaigai Parcel Service bookings and routes."""
import argparse
import csv
import json
import os
import sys

from algorithms import build_graph, shortest_route
from models import PARCEL_CLASSES, Hub, make_parcel

HUB_NAME = "Tiruchirappalli"
DEFAULT_ROADS = os.path.join("data", "roads.csv")
EXPECTED_COLUMNS = 5


def parse_number(text, name="Value"):
    """Turn '12' into 12 and '2.5' into 2.5; raise ValueError if it is not a number."""
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{name} is not a number: {text!r}") from None


# AI-assisted (Claude), checked by me
def load_bookings(path):
    """Read a bookings CSV and return (hub, rejected) without crashing on bad rows."""
    hub = Hub(HUB_NAME)
    rejected = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)                      # line 1 is the header
        for row in reader:
            line = reader.line_num              # real line number, blank lines included
            values = [value.strip() for value in row]
            if not any(values):                 # empty line: skip, do not reject
                continue
            if len(values) != EXPECTED_COLUMNS:
                rejected.append({"line": line,
                                 "reason": f"Expected {EXPECTED_COLUMNS} values, got {len(values)}"})
                continue
            parcel_id, sender, destination, weight_text, service = values
            try:
                weight = parse_number(weight_text, "Weight")
                # make_parcel and Hub.add hold all the business rules
                hub.add(make_parcel(parcel_id, sender, destination, weight, service))
            except ValueError as error:
                rejected.append({"line": line, "reason": str(error)})
    return hub, rejected


def load_roads(path):
    """Read a roads CSV (from,to,km) and return the graph."""
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)                      # skip the header
        for row in reader:
            if len(row) == 3:
                town_a, town_b, km = (value.strip() for value in row)
                rows.append((town_a, town_b, parse_number(km, "Distance")))
    return build_graph(rows)


def cmd_summary(args):
    """Print the 4-line summary of a bookings file."""
    hub, rejected = load_bookings(args.bookings)
    total = hub.total_revenue()
    counts = {service: 0 for service in sorted(PARCEL_CLASSES)}
    for parcel in hub:
        counts[parcel.service] += 1
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {total}")
    print("By service: " + ", ".join(f"{name}={n}" for name, n in counts.items()))
    return 0


def cmd_export(args):
    """Write the bookings report as JSON."""
    hub, rejected = load_bookings(args.bookings)
    parcels = [parcel.to_dict() for parcel in hub]
    report = {
        "valid_count": len(parcels),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": parcels,
    }
    folder = os.path.dirname(args.output)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote {args.output} ({len(parcels)} parcels)")
    return 0


def cmd_route(args):
    """Print the shortest van route between two towns."""
    graph = load_roads(args.roads)
    total_km, path = shortest_route(graph, args.start, args.end)
    if total_km is None:
        print(f"No route from {args.start} to {args.end}")
    else:
        print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


def build_parser():
    """Create the argparse parser with the 3 commands."""
    parser = argparse.ArgumentParser(prog="vps.py", description="Vaigai Parcel Service tool")
    commands = parser.add_subparsers(dest="command", required=True)

    summary = commands.add_parser("summary", help="check a bookings file and print totals")
    summary.add_argument("bookings")
    summary.set_defaults(handler=cmd_summary)

    export = commands.add_parser("export", help="write the bookings report as JSON")
    export.add_argument("bookings")
    export.add_argument("output")
    export.set_defaults(handler=cmd_export)

    route = commands.add_parser("route", help="find the shortest van route")
    route.add_argument("start")
    route.add_argument("end")
    route.add_argument("--roads", default=DEFAULT_ROADS)
    route.set_defaults(handler=cmd_route)
    return parser


def main(argv=None):
    """Run the tool and return the exit code (0 = OK, 1 = error, 2 = bad arguments)."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:          # argparse exits on bad arguments or --help
        return stop.code
    try:
        return args.handler(args)
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
    except ValueError as error:         # e.g. Unknown town: Trichy
        print(f"Error: {error}", file=sys.stderr)
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
