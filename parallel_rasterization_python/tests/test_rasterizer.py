import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rasterizer import edge_cross, is_top_left, triangle_pixels
from vec2 import Vec2


class RasterizerTests(unittest.TestCase):
    def test_is_top_left_horizontal_and_left_edges(self):
        self.assertTrue(is_top_left(Vec2(10, 10), Vec2(20, 10)))
        self.assertTrue(is_top_left(Vec2(10, 20), Vec2(10, 10)))
        self.assertFalse(is_top_left(Vec2(10, 10), Vec2(10, 20)))

    def test_edge_cross(self):
        self.assertEqual(edge_cross(Vec2(0, 0), Vec2(2, 0), Vec2(1, 1)), 2)

    def test_triangle_rasterizes_expected_pixels(self):
        pixels = list(triangle_pixels(
            Vec2(0, 0),
            Vec2(2, 0),
            Vec2(0, 2),
            ((255, 0, 0), (0, 255, 0), (0, 0, 255)),
        ))
        positions = {(x, y) for x, y, _ in pixels}

        self.assertIn((0, 0), positions)
        self.assertNotIn((2, 2), positions)


if __name__ == "__main__":
    unittest.main()
