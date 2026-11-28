import tempfile
import unittest
from pathlib import Path

from app.core.storage import format_bytes, scan_largest_files


class StorageHelperTests(unittest.TestCase):
    def test_format_bytes(self):
        self.assertEqual(format_bytes(1024), "1.0 KB")
        self.assertEqual(format_bytes(1024 * 1024), "1.0 MB")

    def test_largest_file_scan_is_read_only_and_sorted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "small.txt").write_text("a", encoding="utf-8")
            (root / "large.txt").write_text("a" * 100, encoding="utf-8")
            results = scan_largest_files(root, limit=10)
            self.assertEqual([item["name"] for item in results], ["large.txt", "small.txt"])
            self.assertTrue((root / "large.txt").exists())

    def test_system_folder_names_are_excluded(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            protected = root / "Windows"
            protected.mkdir()
            (protected / "do-not-scan.txt").write_text("secret", encoding="utf-8")
            (root / "visible.txt").write_text("visible", encoding="utf-8")
            results = scan_largest_files(root, limit=10)
            self.assertEqual([item["name"] for item in results], ["visible.txt"])


if __name__ == "__main__":
    unittest.main()
