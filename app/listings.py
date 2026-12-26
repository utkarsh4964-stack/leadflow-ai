"""SAMPLE listings for the demo, not real properties."""
import re

LISTINGS = [  # name, location, BHK, price in lakh
    ("Sample Green Residency", "Noida", 1, 32),
    ("Sample Lake View", "Noida", 2, 48),
    ("Sample City Heights", "Noida", 2, 72),
    ("Sample Park Avenue", "Noida", 3, 95),
    ("Sample Metro Homes", "Greater Noida", 2, 42),
    ("Sample Garden Estate", "Greater Noida", 3, 60),
    ("Sample Sunrise Towers", "Ghaziabad", 2, 45),
]

ASKS = re.compile(r"\b(suggest|recommend|show|options?|available|listings?)\b|\bproperties\b")


def suggest(details: dict, budget: str | None) -> str:
    if details.get("intent") == "rent":
        return "I only have sample sale listings. Our team can share rentals."
    limit = None
    match = re.match(r"\D*([\d.]+)\s*([a-z]+)", budget or "")
    if match:
        unit = match.group(2)
        factor = 100 if unit.startswith("cr") else 0.01 if unit in ("k", "thousand") else 1
        limit = float(match.group(1)) * factor
    place = details.get("location")
    rooms = details.get("bhk")
    found = [
        f"- {name}, {loc}: {bhk} BHK, Rs {price} lakh"
        for name, loc, bhk, price in LISTINGS
        if (not place or loc == place)
        and (not rooms or rooms.startswith(str(bhk)))
        and (limit is None or price <= limit)
    ]
    if not found:
        return "No sample listing matches that. Try a higher budget or another area."
    return "Sample options (demo data):\n" + "\n".join(found[:3]) + "\nWould you like to book a site visit?"
