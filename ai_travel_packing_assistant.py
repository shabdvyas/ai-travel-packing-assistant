"""AI Travel Packing Assistant.

Builds a weight-aware packing list from destination climate, trip length,
trip type and luggage limit. Pure standard library.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Item:
    name: str
    category: str
    qty: int
    weight_kg_each: float
    essential: bool = False

    @property
    def total_weight(self) -> float:
        return self.qty * self.weight_kg_each


CLIMATE_EXTRAS = {
    "hot": [("Sunscreen SPF 50", "Toiletries", 1, 0.15, True),
            ("Cotton cap / hat", "Clothing", 1, 0.08, False),
            ("Sunglasses", "Accessories", 1, 0.05, False),
            ("ORS / electrolyte sachets", "Health", 4, 0.02, True)],
    "cold": [("Thermal innerwear set", "Clothing", 2, 0.30, True),
             ("Warm jacket", "Clothing", 1, 0.90, True),
             ("Woollen gloves and cap", "Clothing", 1, 0.15, True),
             ("Moisturiser / lip balm", "Toiletries", 1, 0.10, False)],
    "rainy": [("Compact umbrella", "Accessories", 1, 0.30, True),
              ("Raincoat / poncho", "Clothing", 1, 0.35, True),
              ("Waterproof shoe covers", "Footwear", 1, 0.10, False),
              ("Zip-lock bags for electronics", "Accessories", 4, 0.01, True)],
    "mild": [("Light jacket", "Clothing", 1, 0.45, False),
             ("Comfortable walking shoes", "Footwear", 1, 0.70, True)],
}

TRIP_EXTRAS = {
    "business": [("Formal shirt", "Clothing", 2, 0.25, True),
                 ("Laptop and charger", "Electronics", 1, 1.80, True),
                 ("Business cards", "Documents", 1, 0.05, False)],
    "beach": [("Swimwear", "Clothing", 2, 0.15, True),
              ("Beach towel", "Accessories", 1, 0.40, False),
              ("Waterproof phone pouch", "Accessories", 1, 0.05, False)],
    "trekking": [("Trekking shoes", "Footwear", 1, 0.90, True),
                 ("Headlamp", "Gear", 1, 0.10, True),
                 ("First-aid kit", "Health", 1, 0.25, True),
                 ("Energy bars", "Food", 6, 0.06, False)],
    "family": [("Board game / cards", "Entertainment", 1, 0.30, False),
               ("Snacks for the journey", "Food", 1, 0.50, False)],
}


def build_packing_list(days: int, climate: str, trip_type: str,
                       laundry_available: bool = False) -> list[Item]:
    if days < 1:
        raise ValueError("Trip must be at least 1 day.")
    clothing_days = min(days, 4) if laundry_available else days
    items = [
        Item("T-shirts / tops", "Clothing", clothing_days, 0.18),
        Item("Trousers / jeans", "Clothing", max(1, clothing_days // 2), 0.45),
        Item("Underwear", "Clothing", clothing_days + 1, 0.05, True),
        Item("Socks (pairs)", "Clothing", clothing_days, 0.04, True),
        Item("Nightwear", "Clothing", 1, 0.30),
        Item("Toothbrush and toothpaste", "Toiletries", 1, 0.10, True),
        Item("Phone charger and cable", "Electronics", 1, 0.15, True),
        Item("Power bank", "Electronics", 1, 0.25, True),
        Item("Government ID / passport", "Documents", 1, 0.05, True),
        Item("Wallet and cards", "Documents", 1, 0.10, True),
        Item("Reusable water bottle", "Accessories", 1, 0.20),
        Item("Basic medicines", "Health", 1, 0.15, True),
    ]
    for name, cat, qty, wt, ess in CLIMATE_EXTRAS.get(climate.lower(), []):
        items.append(Item(name, cat, qty, wt, ess))
    for name, cat, qty, wt, ess in TRIP_EXTRAS.get(trip_type.lower(), []):
        items.append(Item(name, cat, qty, wt, ess))
    return items


def fit_to_limit(items: list[Item], limit_kg: float) -> tuple[list[Item], list[Item]]:
    """Keep essentials first, then heaviest-value items until the limit."""
    kept, dropped, total = [], [], 0.0
    ordered = sorted(items, key=lambda i: (not i.essential, -i.total_weight))
    for item in ordered:
        if total + item.total_weight <= limit_kg:
            kept.append(item)
            total += item.total_weight
        else:
            dropped.append(item)
    return kept, dropped


def main() -> None:
    print("=== AI Travel Packing Assistant ===")
    print("Trip: 5 days, rainy climate, trekking, 7 kg cabin limit, laundry available\n")
    items = build_packing_list(days=5, climate="rainy", trip_type="trekking",
                               laundry_available=True)
    kept, dropped = fit_to_limit(items, limit_kg=7.0)
    by_category: dict[str, list[Item]] = {}
    for item in kept:
        by_category.setdefault(item.category, []).append(item)
    for category in sorted(by_category):
        print(f"{category}:")
        for item in by_category[category]:
            star = " *" if item.essential else ""
            print(f"  [ ] {item.qty} x {item.name:<34} {item.total_weight:.2f} kg{star}")
    total = sum(i.total_weight for i in kept)
    print(f"\nPacked weight: {total:.2f} kg / 7.00 kg  (* = essential)")
    if dropped:
        print("Left out to fit the limit:", ", ".join(i.name for i in dropped))


if __name__ == "__main__":
    main()
