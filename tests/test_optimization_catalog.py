import unittest

from app.core.optimization_catalog import OPTIMIZATIONS, get_optimizations


class OptimizationCatalogTests(unittest.TestCase):
    def test_catalog_has_unique_ids_and_valid_categories(self):
        ids = [item["id"] for item in OPTIMIZATIONS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(item["category"] in ("safe", "advanced") for item in OPTIMIZATIONS))

    def test_all_actions_are_current_user_registry_values(self):
        for item in OPTIMIZATIONS:
            for action in item["actions"]:
                self.assertIsInstance(action["path"], str)
                self.assertIsInstance(action["name"], str)
                self.assertEqual(action["type"], "DWORD")
                self.assertNotIn("HKEY_LOCAL_MACHINE", action["path"])

    def test_safe_and_advanced_groups_exist(self):
        self.assertGreaterEqual(len(get_optimizations("safe")), 4)
        self.assertGreaterEqual(len(get_optimizations("advanced")), 2)


if __name__ == "__main__":
    unittest.main()
