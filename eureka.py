"""EUREKA 0.2.0 — create a reproducible invention brief offline."""
import argparse
from datetime import date
from itertools import combinations
import json
from pathlib import Path
import random
import secrets

FIELDS = {
    "arts": ("percussion", "paper folding", "stage lighting", "typography"),
    "environment": ("forestry", "meteorology", "cartography", "horticulture"),
    "engineering": ("acoustics", "mechanical design", "textile engineering", "optics"),
    "everyday": ("cooking", "bicycle repair", "home organization", "gardening"),
    "human": ("accessibility design", "language learning", "ergonomics", "education"),
    "systems": ("queueing theory", "logistics", "urban planning", "library science"),
}
LIMITS = ("No electricity", "Usable with one hand", "Fits in a pocket",
          "No written instructions", "Prototype under CAD 20", "Works without sight",
          "Made from reclaimed materials", "Setup under 30 seconds")


def draw(seed, previous=()):
    """Exclude past triples regardless of order or constraint."""
    rng = random.Random(seed)
    seen = {frozenset(item["disciplines"]) for item in previous}
    groups = {field: group for group, fields in FIELDS.items() for field in fields}
    choices = [triple for triple in combinations(groups, 3)
               if len({groups[field] for field in triple}) == 3
               and frozenset(triple) not in seen]
    if not choices:
        raise ValueError("All combinations used. Expand FIELDS.")
    return dict(seed=seed, disciplines=list(rng.choice(choices)), constraint=rng.choice(LIMITS))


def record(root, day, seed):
    folder = root / day.isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    history = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted(root.glob("*/draw.json"))]
    item = dict(date=day.isoformat(), **draw(seed, history))
    with (folder / "draw.json").open("x", encoding="utf-8") as output:
        output.write(json.dumps(item, indent=2) + "\n")
    return item


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--seed", type=int, default=secrets.randbits(64))
    parser.add_argument("--save", action="store_true", help="Record under runs/YYYY-MM-DD")
    args = parser.parse_args()
    try:
        result = record(Path("runs"), args.date, args.seed) if args.save else draw(args.seed)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
