"""Tests for the standard-library-only local reconstruction tools."""
import json
import pathlib
import tempfile
import unittest

from pipeline import solve_similarity, audit


class RebuildMathTests(unittest.TestCase):
    def test_similarity_rotation_scale_translation(self):
        # Synthetic: scale=2, 90-degree rotation and (100,-20) offset.
        rows = []
        for x,y in [(0,0),(10,0),(0,10),(5,7),(13,-2)]:
            rows.append((x,y,100-2*y,-20+2*x))
        fit = solve_similarity(rows)
        self.assertAlmostEqual(fit["scale"], 2.0, places=8)
        self.assertAlmostEqual(fit["rotation_deg"], 90.0, places=8)
        self.assertLess(fit["rmse_dst_units"], 1e-8)
        self.assertEqual(fit["control_point_count"], 5)
        self.assertIn("no_height", fit["model"])

    def test_degenerate_anchors_rejected(self):
        with self.assertRaises(ValueError):
            solve_similarity([(0,0,1,2),(1,0,2,2),(2,0,3,2)])

    def test_not_enough_anchors_rejected(self):
        with self.assertRaises(ValueError):
            solve_similarity([(0,0,0,0),(1,1,1,1)])

    def test_real_evidence_sources_have_urls(self):
        root = pathlib.Path(__file__).resolve().parent
        sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
        ids = [s["id"] for s in sources["sources"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(s["url"].startswith("https://") for s in sources["sources"]))
        self.assertTrue(all(s["license"] for s in sources["sources"]))


if __name__ == "__main__":
    unittest.main()
