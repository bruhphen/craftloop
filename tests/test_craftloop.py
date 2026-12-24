"""Run: python3 -m unittest discover -s tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import compare
import loop
import plan


def write_ppm(path: Path, width: int, height: int, pixels: bytes) -> Path:
    path.write_bytes(f"P6\n{width} {height}\n255\n".encode() + pixels)
    return path


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_identical_is_100(self):
        px = bytes([255, 0, 0] * 100)
        a = write_ppm(self.dir / "a.ppm", 10, 10, px)
        b = write_ppm(self.dir / "b.ppm", 10, 10, px)
        result = compare.compare(a, b)
        self.assertEqual(result["similarity_pct"], 100.0)
        self.assertEqual(result["changed_pixels_pct"], 0.0)
        self.assertTrue(result["verdict"].startswith("READY"))

    def test_opposite_is_0(self):
        a = write_ppm(self.dir / "a.ppm", 4, 4, bytes([0] * 48))
        b = write_ppm(self.dir / "b.ppm", 4, 4, bytes([255] * 48))
        result = compare.compare(a, b)
        self.assertEqual(result["similarity_pct"], 0.0)
        self.assertTrue(result["verdict"].startswith("RETHINK"))

    def test_half_changed_scores_between(self):
        a = write_ppm(self.dir / "a.ppm", 10, 10, bytes([0] * 300))
        b = write_ppm(self.dir / "b.ppm", 10, 10,
                      bytes([255] * 150 + [0] * 150))
        result = compare.compare(a, b)
        self.assertAlmostEqual(result["similarity_pct"], 50.0, delta=0.1)
        self.assertAlmostEqual(result["changed_pixels_pct"], 50.0, delta=0.1)
        self.assertTrue(result["hotspots"])

    def test_size_mismatch_is_penalised(self):
        a = write_ppm(self.dir / "a.ppm", 10, 10, bytes([9] * 300))
        b = write_ppm(self.dir / "b.ppm", 5, 5, bytes([9] * 75))
        result = compare.compare(a, b)
        self.assertFalse(result["size_match"])
        self.assertLess(result["similarity_pct"], 100.0)

    def test_grey_pgm_loads(self):
        p = self.dir / "g.pgm"
        p.write_bytes(b"P5\n2 2\n255\n" + bytes([0, 85, 170, 255]))
        w, h, rgb = compare.load_image(p)
        self.assertEqual((w, h), (2, 2))
        self.assertEqual(rgb[:3], bytes([0, 0, 0]))


class PlanTests(unittest.TestCase):
    def test_brief_carries_the_rules(self):
        brief = plan.make_brief("a snake game", "the original", "Rust", 6, 90)
        for needle in ("Clean room", "Do NOT read the original's",
                       "90%", "compare.py", "snake game", "Rust"):
            self.assertIn(needle, brief)


class LoopTests(unittest.TestCase):
    def state(self, scores, target=90.0, max_rounds=6):
        return {"target": target, "max_rounds": max_rounds,
                "rounds": [{"score": s, "note": ""} for s in scores]}

    def test_ready_at_target(self):
        self.assertTrue(loop.assess(self.state([53, 78, 92])).startswith("READY"))

    def test_refine_midway(self):
        self.assertTrue(loop.assess(self.state([53, 78])).startswith("REFINE"))

    def test_stalled_after_two_flat_rounds(self):
        self.assertTrue(loop.assess(self.state([70, 70.4, 70.6])).startswith("STALLED"))

    def test_stop_at_round_cap(self):
        self.assertTrue(loop.assess(self.state([10, 20, 30, 40, 50, 60])).startswith("STOP"))

    def test_empty(self):
        self.assertIn("No rounds", loop.assess(self.state([])))


if __name__ == "__main__":
    unittest.main()
