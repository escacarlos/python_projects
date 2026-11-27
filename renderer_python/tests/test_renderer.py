import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pygame

from renderer import (
    Camera,
    Face,
    FrameBuffer,
    Mesh,
    Vec2,
    Vec3,
    Vec4,
    clip_polygon,
    render_frame,
    update_camera_controls,
)


class RendererTests(unittest.TestCase):
    def test_obj_loader_triangulates_polygon_and_resolves_negative_indices(self):
        from renderer import load_mesh

        pygame.init()
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            obj_path = folder / "shape.obj"
            png_path = folder / "texture.png"
            obj_path.write_text(
                "v 0 0 2\nv 1 0 2\nv 1 1 2\nv 0 1 2\n"
                "vt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\n"
                "f -4/-4 -3/-3 -2/-2 -1/-1 # quad face\n",
                encoding="utf-8",
            )
            pygame.image.save(pygame.Surface((1, 1)), str(png_path))
            mesh = load_mesh(
                obj_path,
                png_path,
                Vec3(1, 1, 1),
                Vec3(0, 0, 0),
                Vec3(0, 0, 0),
            )

        self.assertEqual(len(mesh.faces), 2)
        self.assertEqual(mesh.faces[0].vertices, (0, 1, 2))
        self.assertEqual(mesh.faces[1].vertices, (0, 2, 3))

    def test_near_plane_clipping_interpolates_uvs(self):
        polygon = [
            (Vec3(0, 0, 0.5), Vec2(0, 0)),
            (Vec3(1, 0, 2), Vec2(1, 0)),
            (Vec3(0, 1, 2), Vec2(0, 1)),
        ]
        clipped = clip_polygon(polygon, ((Vec3(0, 0, 1), Vec3(0, 0, 1)),))

        self.assertEqual(len(clipped), 4)
        self.assertTrue(all(vertex.z >= 1 for vertex, _ in clipped))
        self.assertTrue(any(abs(uv.x - 1 / 3) < 1e-9 for _, uv in clipped))

    def test_camera_applies_pitch_before_yaw(self):
        camera = Camera(yaw=1.5707963267948966, pitch=1.5707963267948966)

        self.assertAlmostEqual(camera.direction.x, 0.0, places=7)
        self.assertAlmostEqual(camera.direction.y, -1.0, places=7)
        self.assertAlmostEqual(camera.direction.z, 0.0, places=7)

    def test_held_movement_keys_update_camera_each_frame(self):
        camera = Camera()

        update_camera_controls(camera, {pygame.K_UP}, 0.1)
        update_camera_controls(camera, {pygame.K_UP}, 0.1)
        update_camera_controls(camera, {pygame.K_RIGHT}, 0.1)
        update_camera_controls(camera, {pygame.K_RIGHT}, 0.1)

        self.assertAlmostEqual(camera.position.z, 1.0)
        self.assertAlmostEqual(camera.yaw, 0.2)

    def test_depth_buffer_keeps_nearer_triangle(self):
        pixels = bytes((255, 255, 255, 255))
        mesh = Mesh(
            [Vec3(0, 0, 1)],
            [],
            (1, 1),
            pixels,
            Vec3(1, 1, 1),
            Vec3(0, 0, 0),
            Vec3(0, 0, 0),
        )
        framebuffer = FrameBuffer(8, 8)
        framebuffer.clear()

        from renderer import RenderTriangle

        farther = RenderTriangle(
            (Vec4(1, 1, 0, 4), Vec4(6, 1, 0, 4), Vec4(1, 6, 0, 4)),
            (Vec2(0, 0),) * 3, # type: ignore
            0xFFFF0000,
            mesh,
        )
        nearer = RenderTriangle(
            (Vec4(1, 1, 0, 2), Vec4(6, 1, 0, 2), Vec4(1, 6, 0, 2)),
            (Vec2(0, 0),) * 3, # type: ignore
            0xFF00FF00,
            mesh,
        )
        framebuffer.fill_triangle(farther, textured=False)
        framebuffer.fill_triangle(nearer, textured=False)
        offset = (2 * framebuffer.width + 2) * 4

        self.assertEqual(framebuffer.pixels[offset : offset + 4], bytes((0, 255, 0, 255)))

    def test_frame_render_returns_a_populated_framebuffer(self):
        mesh = Mesh(
            [Vec3(-0.8, -0.8, 2), Vec3(0.8, -0.8, 2), Vec3(0, 0.8, 2)],
            [Face((0, 2, 1), (Vec2(0, 0), Vec2(0.5, 1), Vec2(1, 0)))],
            (1, 1),
            bytes((255, 255, 255, 255)),
            Vec3(1, 1, 1),
            Vec3(0, 0, 0),
            Vec3(0, 0, 0),
        )
        frame = render_frame([mesh], Camera(), 32, 24, render_method="fill", cull_backfaces=False)

        self.assertEqual(len(frame.pixels), 32 * 24 * 4)
        center = (12 * frame.width + 16) * 4
        self.assertEqual(frame.pixels[center : center + 4], bytes((255, 255, 255, 255)))


if __name__ == "__main__":
    unittest.main()
