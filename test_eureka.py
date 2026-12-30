from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from eureka import FIELDS, LIMITS, draw, record


class DrawTests(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(draw(10), draw(10))

    def test_distinct_groups(self):
        groups = {f: g for g, fields in FIELDS.items() for f in fields}
        for seed in range(20):
            item = draw(seed)
            self.assertEqual(len({groups[f] for f in item["disciplines"]}), 3)
            self.assertIn(item["constraint"], LIMITS)

    def test_reversed_history(self):
        old = draw(5)
        old["disciplines"].reverse()
        self.assertNotEqual(set(old["disciplines"]), set(draw(5, [old])["disciplines"]))

    def test_archive(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = record(root, date(2026, 1, 1), 0)
            second = record(root, date(2026, 1, 2), 0)
            self.assertNotEqual(first["disciplines"], second["disciplines"])
            path = root / "2026-01-01/draw.json"
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                record(root, date(2026, 1, 1), 1)
            self.assertEqual(original, path.read_bytes())

    def test_invalid_archive_stops_draw(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "old/draw.json"
            path.parent.mkdir()
            path.write_text("broken")
            with self.assertRaises(ValueError):
                record(Path(tmp), date(2026, 1, 1), 0)
