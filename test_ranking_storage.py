"""Offline CLI, publication and cross-version replay checks."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from validation.storage import LIMITS, replay, run

ROOT = Path(__file__).resolve().parent
EXAMPLE = ROOT / "examples/queue-ranking.json"


class RankingStorageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "runs/ranking"
        self.source = self.root / "input.json"

    def cli(self, *args, status=0):
        proc = subprocess.run([sys.executable, "-m", "validation", *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, status, proc.stderr)
        return proc.stderr if status else proc.stdout

    def snapshot(self):
        return {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.out.iterdir()}

    def change(self, name, obj):
        path = self.out / name
        path.chmod(0o600)
        data = json.dumps(obj).encode()
        path.write_bytes(data)
        return sha256(data).hexdigest()

    def test_draw_isolation_and_mixed_decisions(self):
        def draw(*args):
            return json.loads(subprocess.check_output(
                [sys.executable, ROOT / "eureka.py", "--seed", "42", *args], cwd=self.root))

        preview = dict(seed=42, disciplines=["paper folding", "acoustics", "accessibility design"],
                       constraint="No electricity")
        day = "2026-01-01"
        self.assertEqual(draw("--save", "--date", day), dict(preview, date=day))
        path = self.root / "runs" / day / "draw.json"
        saved = path.read_bytes()
        self.assertEqual(json.loads(saved), dict(preview, date=day))
        self.assertEqual(draw(), preview)
        output = self.cli("run", EXAMPLE, "--out", self.out)
        original = self.snapshot()
        self.assertEqual(original["spec.json"][0], EXAMPLE.read_bytes())
        report = original["report.md"][0].decode()
        self.assertIn("[0, 1/6]", report)
        self.assertIn("| p = 1/6 | 3 | 1.75 | 1.25 | [0, 2] | 5/12 | supported |", report)
        self.assertIn("| 8 | 1 | reversed | 1/6 | 1/6 | B then A | 3 | 4 | -1 |", report)
        self.assertIn("| B = 8 | 3 | 19/6 | -1/6 | [-1, 0] | 0 | refuted |", report)
        for message in (output, self.cli("replay", self.out)):
            self.assertIn("[0, 1/6]", message)
            self.assertIn("p=1/6: supported", message)
            self.assertIn("p=1/4: refuted", message)
        self.cli("run", EXAMPLE, "--out", self.out, status=2)
        self.assertEqual(self.snapshot(), original)
        self.assertEqual(path.read_bytes(), saved)

    def test_publication_failures(self):
        self.cli("run", EXAMPLE, status=2)
        self.source.write_bytes(EXAMPLE.read_bytes().replace(b'"denominator": 1', b'"denominator": 0'))
        self.cli("run", self.source, "--out", self.out, status=2)
        with patch.dict(LIMITS, {"report.md": 10}), self.assertRaisesRegex(ValueError, "exceeds"):
            run(EXAMPLE, self.out)
        self.assertFalse(self.out.exists())
        with patch.object(Path, "rename", side_effect=OSError("interrupted")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                run(EXAMPLE, self.out)
        self.assertEqual(list(self.out.parent.iterdir()), [])

    def test_maximum_grid_and_overflow(self):
        obj = json.loads(EXAMPLE.read_bytes())
        obj["operating_range"] = dict(a=1000000, scenarios=[
            dict(b=700001, weight=999999), dict(b=700003, weight=1000000)])
        obj["sensitivity"] = list(range(800001, 800031))
        obj["error_rates"] = [dict(numerator=i, denominator=1000000)
                              for i in range(900001, 900065)]
        self.source.write_bytes(json.dumps(obj).encode().ljust(65536))
        result = run(self.source, self.out)
        self.assertEqual(sum(len(group["scenarios"]) for r in result["rates"]
                             for group in [r, *r["sensitivity"]]), 4096)
        self.assertEqual(replay(self.out), result)
        obj["sensitivity"].append(800031)
        self.source.write_text(json.dumps(obj))
        overflow = self.root / "overflow"
        self.assertIn("branch slots", self.cli("run", self.source, "--out", overflow, status=2))
        self.assertFalse(overflow.exists())

    def test_rehashed_changes(self):
        run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        original = json.loads((self.out / "result.json").read_bytes())
        for keys, value in [
            (["unit"], "seconds"), (["supported_interval"], ["0", "1/5"]),
            (["rates", 1, "error_rate"], "1/9"),
            (["rates", 1, "scenarios", 0, "probability"], "1/2"),
            (["rates", 1, "decision"], "refuted"),
            (["rates", 1, "sensitivity", 1, "expected", "improvement"], "0"),
        ]:
            with self.subTest(keys=keys):
                modified = deepcopy(original)
                target = modified
                for key in keys[:-1]:
                    target = target[key]
                target[keys[-1]] = value
                meta["sha256"]["result.json"] = self.change("result.json", modified)
                self.change("manifest.json", meta)
                with self.assertRaisesRegex(ValueError, "replay mismatch") as error:
                    replay(self.out)
                path = "result" + "".join(f"[{k}]" if isinstance(k, int) else f".{k}"
                                          for k in keys)
                self.assertIn(path, str(error.exception))
        meta["sha256"]["result.json"] = self.change("result.json", original)
        meta["sha256"]["report.md"] = self.change("report.md", "altered")
        self.change("manifest.json", meta)
        self.assertIn("report.md", self.cli("replay", self.out, status=2))

    def test_compatibility_matrix(self):
        run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        for key, value in [("engine", "0.4.0"), ("model", "two_job_queue"),
                           ("schema_version", "2"), ("model_version", "2")]:
            self.change("manifest.json", {**meta, key: value})
            with self.assertRaisesRegex(ValueError, "unsupported manifest"):
                replay(self.out)
        self.make_legacy(meta)
        with self.assertRaisesRegex(ValueError, "unsupported manifest"):
            replay(self.out)

    def make_legacy(self, meta):
        meta.pop("model")
        meta.pop("model_version")
        meta["engine"] = "0.2.0"
        self.change("manifest.json", meta)

    def test_legacy_payload_fingerprints(self):
        result = run(ROOT / "examples/queue.json", self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        # From the original engine at 1773211, before changing any code.
        self.assertEqual(meta["sha256"]["result.json"],
                         "1f99a44d11f92ddec66432ca0be5085218e003ebc6920937146928f3ec62268a")
        self.assertEqual(meta["sha256"]["report.md"],
                         "f5dc020ac58b3ce6a3137c89019d2d9e18c16657545bc25c5d82c70bf445cba5")
        self.make_legacy(meta)
        original = self.snapshot()
        self.assertEqual(replay(self.out), result)
        self.assertEqual(self.snapshot(), original)
