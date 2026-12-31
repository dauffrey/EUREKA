"""Offline acceptance checks for the synthetic queue."""
from fractions import Fraction
from itertools import product
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from validation.queue import evaluate
from validation.report import display
from validation.spec import parse_spec
from validation.storage import replay, run

ROOT = Path(__file__).resolve().parent
EXAMPLE = ROOT / "examples/queue.json"
RAW = EXAMPLE.read_bytes()


def calculate(obj):
    return evaluate(parse_spec(json.dumps(obj).encode()))


class QueueTests(unittest.TestCase):
    def test_hand_calculation(self):
        result = evaluate(parse_spec(RAW))
        self.assertEqual(result["unit"], "minutes_per_job")
        self.assertEqual(result["scenarios"], [
            dict(b=2, weight=1, probability=Fraction(1, 2), candidate_first="B",
                 baseline=3, candidate=1, improvement=2),
            dict(b=4, weight=1, probability=Fraction(1, 2), candidate_first="B",
                 baseline=3, candidate=2, improvement=1)])
        self.assertEqual(result["expected"], dict(baseline=3, candidate=Fraction(3, 2),
                                                  improvement=Fraction(3, 2)))
        self.assertEqual(result["improvement_range"], [1, 2])
        self.assertEqual(result["mass_meeting_threshold"], Fraction(1, 2))
        self.assertEqual(result["decision"], "supported")
        self.assertEqual(result["sensitivity"], [
            dict(b=b, candidate_first="A", baseline=3, candidate=3, improvement=0)
            for b in [6, 8]])

    def test_weighting_and_order(self):
        obj = json.loads(RAW)
        rows = obj["operating_range"]["scenarios"]
        rows[1]["weight"] = 2
        result = calculate(obj)
        self.assertEqual(result["expected"]["improvement"], Fraction(4, 3))
        self.assertEqual(result["mass_meeting_threshold"], Fraction(1, 3))
        self.assertEqual(display(result["expected"]["improvement"]), "4/3")
        rows.reverse()
        self.assertEqual(calculate(obj), result)

    def test_exact_boundary(self):
        for token, outcome in [(b"1.5", "supported"), (b"1.500000000001", "refuted")]:
            result = evaluate(parse_spec(RAW.replace(b"1.25", token)))
            self.assertEqual(result["decision"], outcome)

    def test_short_a(self):
        obj = json.loads(RAW)
        obj["operating_range"]["a"] = 1
        obj["threshold"] = 0
        result = calculate(obj)
        self.assertEqual(result["expected"]["candidate"], Fraction(1, 2))
        self.assertEqual(result["mass_meeting_threshold"], 1)
        self.assertEqual(result["decision"], "supported")

    def test_weighted_wait_identity(self):
        # Direct sum of minutes saved over six equally likely occurrences.
        # This includes ties, shorter and longer B, and unequal frequencies.
        for a, first, second in product(range(1, 6), repeat=3):
            if first == second:
                continue
            with self.subTest(a=a, first=first, second=second):
                obj = json.loads(RAW)
                obj["operating_range"] = dict(a=a, scenarios=[
                    dict(b=first, weight=1), dict(b=second, weight=5)])
                durations = [first] + [second] * 5
                saved = [max(a - b, 0) for b in durations]
                mean = Fraction(sum(saved), 2 * len(saved))
                mass = Fraction(sum(2 * gain >= 5 for gain in saved), len(saved))
                result = calculate(obj)
                self.assertEqual(result["expected"]["improvement"], mean)
                self.assertEqual(result["expected"]["candidate"], Fraction(a, 2) - mean)
                self.assertEqual(result["mass_meeting_threshold"], mass)
                self.assertEqual(result["decision"], "supported" if 4 * mean >= 5 else "refuted")

    def test_invalid_fields(self):
        for before, after, error in [
            ('"model": "two_job_queue",', '', "missing model"),
            ('"two_job_queue"', '"other"', "unsupported model"),
            ('"schema_version": "1"', '"schema_version": "2"', "schema_version"),
            ('"model_version": "1"', '"model_version": true', "model_version"),
            ('"minutes"', '"hours"', "units"),
            ('"minutes_per_job"', '"minutes"', "units"),
            ('"known"', '"estimated"', "assumptions"),
            ('"exact_expectation_gte"', '"gt"', "decision_rule"),
            ('"A_then_B"', '"shorter_first_ties_A"', "baseline"),
            ('"a": 6', '"a": 6, "code": "1+2"', "unknown field"),
            ('"b": 2', '"b": 2, "b": 2', "duplicate JSON key"),
            ('"weight": 1', '"weight": 0', "weight"),
            ('"weight": 1', '"weight": -1', "weight"),
            ('"weight": 1', '"weight": true', "weight"),
            ('"weight": 1', '"weight": 1.0', "weight"),
            ('"a": 6', '"a": false', "integer"),
            ('"b": 2', '"b": 0', "integer"),
            ('"b": 2', '"b": 1000001', "integer"),
            ('[6, 8]', '[4, 8]', "distinct"),
            ('[6, 8]', '[]', "array"),
            ('[6, 8]', str(list(range(101))), "array"),
            ('1.25', 'true', "threshold"),
            ('1.25', '"1+2"', "threshold"),
            ('1.25', '1e999999', "finite"),
            ('1.25', 'NaN', "finite"),
            ('1.25', 'Infinity', "finite"),
            ('1.25', '-Infinity', "finite"),
        ]:
            with self.subTest(before=before, after=after):
                with self.assertRaisesRegex(ValueError, error):
                    parse_spec(RAW.replace(before.encode(), after.encode()))

    def test_invalid_documents(self):
        for data in [b"[]", b"{", b"\xff", b"[" * 5000, RAW + b" " * 65536]:
            with self.assertRaises(ValueError):
                parse_spec(data)


class RunTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "runs" / "test"

    def cli(self, *args, status=0):
        proc = subprocess.run([sys.executable, "-m", "validation", *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, status, proc.stderr)
        return proc.stderr if status else proc.stdout

    def snapshot(self):
        return {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.out.iterdir()}

    def test_cli_roundtrip_and_draw_isolation(self):
        draw = self.root / "runs/2026-01-01/draw.json"
        draw.parent.mkdir(parents=True)
        draw.write_bytes(b'{"date":"2026-01-01"}\n')
        self.assertIn("supported", self.cli("run", EXAMPLE, "--out", self.out))
        original = self.snapshot()
        self.assertEqual(set(original), {"spec.json", "manifest.json", "report.md", "result.json"})
        self.assertEqual(original["spec.json"][0], RAW)
        self.assertIn("replay matched", self.cli("replay", self.out))
        self.assertIn("already exists", self.cli("run", EXAMPLE, "--out", self.out, status=2))
        self.assertEqual(self.snapshot(), original)
        self.assertEqual(draw.read_bytes(), b'{"date":"2026-01-01"}\n')

    def test_refutation_is_success(self):
        path = self.root / "test.json"
        path.write_bytes(RAW.replace(b"1.25", b"1.75"))
        self.assertIn("refuted", self.cli("run", path, "--out", self.out))
        self.assertIn("refuted", self.cli("replay", self.out))

    def test_no_publication_on_error(self):
        path = self.root / "test.json"
        path.write_bytes(RAW.replace(b"1.25", b"null"))
        self.assertIn("threshold", self.cli("run", path, "--out", self.out, status=2))
        self.assertFalse(self.out.exists())
        with patch.object(Path, "chmod", side_effect=OSError("write interrupted")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                run(EXAMPLE, self.out)
        self.assertEqual(list(self.out.parent.iterdir()), [])
        self.out.mkdir()
        with self.assertRaises(FileExistsError):
            run(EXAMPLE, self.out)

    def change(self, name, data):
        path = self.out / name
        path.chmod(0o600)
        path.write_bytes(data)

    def test_missing_and_damaged(self):
        run(EXAMPLE, self.out)
        for name, (original, _) in self.snapshot().items():
            with self.subTest(name=name):
                self.change(name, b"broken")
                self.assertIn("error", self.cli("replay", self.out, status=2))
                path = self.out / name
                path.unlink()
                with self.assertRaisesRegex(ValueError, "missing"):
                    replay(self.out)
                path.write_bytes(original)

    def test_recompute_even_with_matching_digests(self):
        run(EXAMPLE, self.out)
        manifest = json.loads((self.out / "manifest.json").read_bytes())
        original = json.loads((self.out / "result.json").read_bytes())
        for key, value in [("unit", "seconds"), ("decision", "refuted"),
                           ("expected", {}), ("schema_version", "2"),
                           ("a", True), ("mass_meeting_threshold", "0")]:
            with self.subTest(key=key):
                raw = json.dumps({**original, key: value}).encode()
                self.change("result.json", raw)
                manifest["sha256"]["result.json"] = hashlib.sha256(raw).hexdigest()
                self.change("manifest.json", json.dumps(manifest).encode())
                with self.assertRaisesRegex(ValueError, "replay mismatch in result." + key):
                    replay(self.out)

    def test_invalid_metadata_prevents_publication(self):
        with patch("validation.storage.revision", return_value="broken"):
            with self.assertRaisesRegex(ValueError, "manifest.source_head"):
                run(EXAMPLE, self.out)
        self.assertFalse(self.out.exists())

    def test_invalid_reproduction_metadata(self):
        run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        for key, value in [
            ("run_id", "not-a-uuid"),
            ("run_id", "00000000-0000-0000-0000-000000000000"),
            ("created_utc", "2026-02-30T10:30:00+00:00"),
            ("created_utc", "2026-01-01T00:00:00"),
            ("created_utc", "2026-01-01T00:00:00+01:00"),
            ("source_head", "broken"),
            ("dependencies", "other solver"),
            ("implementation", "  "),
            ("python", "unknown"),
            ("replay", "invalid command"),
            ("replay", "python3 -m validation replay runs/one runs/two"),
            ("replay", "python3 -m validation replay runs/../outside"),
            ("replay", "python3 -m validation replay runs/one && echo changed"),
        ]:
            with self.subTest(key=key, value=value):
                self.change("manifest.json", json.dumps({**meta, key: value}).encode())
                before = self.snapshot()
                with self.assertRaisesRegex(ValueError, "manifest[.]" + key):
                    replay(self.out)
                self.assertEqual(self.snapshot(), before)
        self.assertIn("manifest.replay", self.cli("replay", self.out, status=2))

    def test_relocated_run_preserves_valid_metadata(self):
        with patch.object(Path, "cwd", return_value=self.root.resolve()):
            run(EXAMPLE, self.out.with_name("dispatcher's trial"))
        self.out.with_name("dispatcher's trial").rename(self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        self.assertIn(str(Path("runs") / "dispatcher"), meta["replay"])
        for source in ["unknown", "a" * 40 + "+modified", "b" * 64]:
            meta.update(source_head=source, python="3.10.0")
            self.change("manifest.json", json.dumps(meta).encode())
            before = self.snapshot()
            self.assertEqual(replay(self.out), evaluate(parse_spec(RAW)))
            self.assertEqual(self.snapshot(), before)

    def test_replay_requires_self_contained_files(self):
        run(EXAMPLE, self.out)
        for path in sorted(self.out.iterdir()):
            with self.subTest(name=path.name):
                external = self.root / path.name
                path.rename(external)
                try:
                    path.symlink_to(external)
                except (OSError, NotImplementedError) as exc:
                    self.skipTest(f"file symlinks unavailable: {exc}")
                with self.assertRaisesRegex(ValueError, "symbolic link"):
                    replay(self.out)
                path.unlink()
                external.rename(path)

    def test_replay_never_serializes_saved_results(self):
        expected = run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        result = json.loads((self.out / "result.json").read_bytes())
        # A small fixture and a serialization guard catch indentation expansion
        # without relying on a memory limit, a large allocation or timing.
        nested = [None] * 16
        for _ in range(24):
            nested = [nested]
        with patch("json.dumps", side_effect=AssertionError("serialized during replay")):
            self.assertEqual(replay(self.out), expected)
        for field, value in [("a", nested), ("scenarios", [nested]),
                             ("scenarios", [nested, result["scenarios"][1]])]:
            with self.subTest(field=field):
                data = json.dumps({**result, field: value}).encode()
                self.change("result.json", data)
                meta["sha256"]["result.json"] = hashlib.sha256(data).hexdigest()
                self.change("manifest.json", json.dumps(meta).encode())
                before = self.snapshot()
                with patch("json.dumps", side_effect=AssertionError("serialized during replay")):
                    with self.assertRaisesRegex(ValueError, "replay mismatch in result[.]" + field):
                        replay(self.out)
                self.assertEqual(self.snapshot(), before)
                message = self.cli("replay", self.out, status=2)
                self.assertIn("result." + field, message)
                self.assertLess(len(message), 512)

    def test_replay_bounds_untrusted_key_diagnostics(self):
        run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        original = (self.out / "result.json").read_bytes()
        key = b'"' + b'x' * 2048 + b'": null,'
        for count in (1, 2):
            with self.subTest(count=count):
                data = b"{" + key * count + original[1:]
                self.change("result.json", data)
                meta["sha256"]["result.json"] = hashlib.sha256(data).hexdigest()
                self.change("manifest.json", json.dumps(meta).encode())
                message = self.cli("replay", self.out, status=2)
                self.assertIn("replay mismatch" if count == 1 else "duplicate JSON key", message)
                self.assertLess(len(message), 512)

    def test_rehashed_case_disagreement_identifies_field(self):
        run(EXAMPLE, self.out)
        meta = json.loads((self.out / "manifest.json").read_bytes())
        result = json.loads((self.out / "result.json").read_bytes())
        for key, value in [("weight", True), ("weight", 1.0), ("candidate", 2),
                           ("improvement", "0")]:
            with self.subTest(key=key):
                row = result["scenarios"][1]
                original = row[key]
                row[key] = value
                data = json.dumps(result).encode()
                row[key] = original
                self.change("result.json", data)
                meta["sha256"]["result.json"] = hashlib.sha256(data).hexdigest()
                self.change("manifest.json", json.dumps(meta).encode())
                message = self.cli("replay", self.out, status=2)
                self.assertIn(f"result.scenarios[1].{key}", message)

    def test_manifest_version_and_volatile_metadata(self):
        run(EXAMPLE, self.out)
        manifest = json.loads((self.out / "manifest.json").read_bytes())
        manifest["created_utc"] = "2026-01-01T00:00:00+00:00"
        self.change("manifest.json", json.dumps(manifest).encode())
        self.assertEqual(replay(self.out), evaluate(parse_spec(RAW)))
        manifest["schema_version"] = "2"
        self.change("manifest.json", json.dumps(manifest).encode())
        with self.assertRaisesRegex(ValueError, "unsupported manifest"):
            replay(self.out)
