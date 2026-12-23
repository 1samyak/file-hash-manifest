import tempfile
from pathlib import Path
import unittest
from hash_manifest import digest, manifest, compare


class HashTests(unittest.TestCase):
    def test_empty_file_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "empty")
            p.touch()
            self.assertEqual(digest(p), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_sorted_and_nested(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "z").touch()
            Path(d, "a").mkdir()
            Path(d, "a", "x").touch()
            self.assertEqual(list(manifest(d)), ["a/x", "z"])

    def test_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x").write_text("1")
            (root / "old").touch()
            baseline = manifest(d)
            (root / "x").write_text("2")
            (root / "old").unlink()
            (root / "new").touch()
            result = compare(baseline, manifest(d))
            self.assertEqual(result, {"valid": False, "added": ["new"], "missing": ["old"], "changed": ["x"]})

    def test_identical(self):
        self.assertTrue(compare({}, {})["valid"])

    def test_bad_manifest(self):
        with self.assertRaises(ValueError):
            compare({"x": "not-a-hash"}, {})

    def test_missing_dir(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                manifest(Path(d, "missing"))


if __name__ == "__main__":
    unittest.main()
