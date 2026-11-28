import unittest
from unittest import mock

from app.core import registry_tweaks
from app.core.optimization_catalog import get_optimizations


class RegistryTweakTests(unittest.TestCase):
    def test_registry_changes_are_windows_only(self):
        with mock.patch.object(registry_tweaks.os, "name", "posix"):
            with self.assertRaises(OSError):
                registry_tweaks._winreg()

    def test_catalog_switches_have_original_values_for_undo_engine(self):
        for tweak in get_optimizations():
            self.assertTrue(tweak["actions"])
            for action in tweak["actions"]:
                self.assertIn("path", action)
                self.assertIn("name", action)
                self.assertIn("value", action)


if __name__ == "__main__":
    unittest.main()
