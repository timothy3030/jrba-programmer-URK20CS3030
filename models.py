"""Task 2 - parcel classes and the Hub for Vaigai Parcel Service."""
import math
import re

PARCEL_ID_PATTERN = re.compile(r"VPS\d{4}")
MAX_WEIGHT_KG = 30

# Allowed status changes: current status -> next status for advance()
NEXT_STATUS = {
    "BOOKED": "IN_TRANSIT",
    "IN_TRANSIT": "OUT_FOR_DELIVERY",
    "OUT_FOR_DELIVERY": "DELIVERED",
}
RETURNABLE = {"IN_TRANSIT", "OUT_FOR_DELIVERY"}


class InvalidStatusError(Exception):
    """Raised when a parcel is moved to a status it is not allowed to reach."""


# AI-assisted (Claude), checked by me
class Parcel:
    """A booked parcel. Subclasses decide the charge."""

    service = None

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not PARCEL_ID_PATTERN.fullmatch(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r} (must be VPS followed by 4 digits)")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination must not be empty")
        # bool is a subclass of int, so it must be rejected on its own
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number, got {weight_kg!r}")
        if not 0 < weight_kg <= MAX_WEIGHT_KG:
            raise ValueError(f"Weight must be more than 0 and at most {MAX_WEIGHT_KG} kg, got {weight_kg}")
        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Weight rounded UP to the next whole kg, minimum 1 kg."""
        return max(math.ceil(self.weight_kg), 1)

    def charge(self):
        """Price in rupees; every subclass must override this."""
        raise NotImplementedError("Each parcel service must define charge()")

    def _set_status(self, new_status):
        self.status = new_status
        self.history.append(new_status)

    def advance(self):
        """Move to the next delivery stage."""
        if self.status not in NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance a parcel that is {self.status}")
        self._set_status(NEXT_STATUS[self.status])

    def mark_returned(self):
        """Mark the parcel RETURNED (only while IN_TRANSIT or OUT_FOR_DELIVERY)."""
        if self.status not in RETURNABLE:
            raise InvalidStatusError(f"Cannot return a parcel that is {self.status}")
        self._set_status("RETURNED")

    def to_dict(self):
        """Return the parcel as a plain dict (for JSON)."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return (f"{type(self).__name__}({self.parcel_id!r}, {self.destination!r}, "
                f"{self.weight_kg} kg, {self.status})")


class StandardParcel(Parcel):
    """Standard service: Rs 40 + Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        """Standard price."""
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express service: Rs 60 + Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        """Express price."""
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile service: the standard charge + Rs 25 handling."""

    service = "fragile"
    HANDLING_FEE = 25

    def charge(self):
        """Standard price plus handling."""
        return super().charge() + self.HANDLING_FEE


PARCEL_CLASSES = {cls.service: cls for cls in (StandardParcel, ExpressParcel, FragileParcel)}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the right parcel subclass for the service name (case and spaces ignored)."""
    key = str(service).strip().lower()
    if key not in PARCEL_CLASSES:
        raise ValueError(f"Unknown service: {str(service).strip()}")
    return PARCEL_CLASSES[key](parcel_id, sender, destination, weight_kg)


# AI-assisted (Claude), checked by me
class Hub:
    """Stores parcels by parcel_id, in the order they were added."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel; a repeated id raises ValueError."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with this id, or None."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Parcels going to destination, in the order added."""
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        """Return {status: number of parcels}."""
        counts = {}
        for p in self._parcels.values():
            counts[p.status] = counts.get(p.status, 0) + 1
        return counts

    def total_revenue(self):
        """Sum of charges, not counting RETURNED parcels."""
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
