"""Software 3D renderer translated from the original C/SDL implementation."""

from __future__ import annotations

import argparse
import math
import time
from dataclasses import dataclass
from pathlib import Path

import pygame


ROOT = Path(__file__).resolve().parent
WIDTH = 320
HEIGHT = 200
NEAR = 1.0
FAR = 50.0
LIGHT_DIRECTION = (0.0, 0.0, 1.0)


@dataclass(frozen=True)
class Vec2:
    x: float
    y: float


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class Vec4:
    x: float
    y: float
    z: float
    w: float


@dataclass(frozen=True)
class Face:
    vertices: tuple[int, int, int]
    texcoords: tuple[Vec2, Vec2, Vec2]
    color: int = 0xFFFFFFFF


@dataclass
class Mesh:
    vertices: list[Vec3]
    faces: list[Face]
    texture_size: tuple[int, int]
    texture_pixels: bytes
    scale: Vec3
    translation: Vec3
    rotation: Vec3


@dataclass
class Camera:
    position: Vec3 = Vec3(0.0, 0.0, 0.0)
    yaw: float = 0.0
    pitch: float = 0.0

    @property
    def direction(self) -> Vec3:
        target = mat4_mul_vec4(
            mat4_mul(rotation_y(self.yaw), rotation_x(self.pitch)),
            Vec4(0.0, 0.0, 1.0, 1.0),
        )
        return Vec3(target.x, target.y, target.z)


@dataclass(frozen=True)
class RenderTriangle:
    points: tuple[Vec4, Vec4, Vec4]
    texcoords: tuple[Vec2, Vec2, Vec2]
    color: int
    mesh: Mesh


def add(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(a.x + b.x, a.y + b.y, a.z + b.z)


def subtract(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(a.x - b.x, a.y - b.y, a.z - b.z)


def multiply(v: Vec3, factor: float) -> Vec3:
    return Vec3(v.x * factor, v.y * factor, v.z * factor)


def dot(a: Vec3, b: Vec3) -> float:
    return a.x * b.x + a.y * b.y + a.z * b.z


def cross(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x,
    )


def normalize(v: Vec3) -> Vec3:
    length = math.sqrt(dot(v, v))
    if length == 0:
        return Vec3(0.0, 0.0, 0.0)
    return multiply(v, 1.0 / length)


Matrix = tuple[tuple[float, ...], ...]


def identity() -> Matrix:
    return (
        (1.0, 0.0, 0.0, 0.0),
        (0.0, 1.0, 0.0, 0.0),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )


def mat4_mul(a: Matrix, b: Matrix) -> Matrix:
    return tuple(
        tuple(sum(a[row][k] * b[k][column] for k in range(4)) for column in range(4))
        for row in range(4)
    )


def mat4_mul_vec4(m: Matrix, v: Vec4) -> Vec4:
    values = (v.x, v.y, v.z, v.w)
    result = [sum(m[row][column] * values[column] for column in range(4)) for row in range(4)]
    return Vec4(*result)


def scale_matrix(v: Vec3) -> Matrix:
    return (
        (v.x, 0.0, 0.0, 0.0),
        (0.0, v.y, 0.0, 0.0),
        (0.0, 0.0, v.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )


def translation_matrix(v: Vec3) -> Matrix:
    return (
        (1.0, 0.0, 0.0, v.x),
        (0.0, 1.0, 0.0, v.y),
        (0.0, 0.0, 1.0, v.z),
        (0.0, 0.0, 0.0, 1.0),
    )


def rotation_x(angle: float) -> Matrix:
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        (1.0, 0.0, 0.0, 0.0),
        (0.0, cosine, -sine, 0.0),
        (0.0, sine, cosine, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )


def rotation_y(angle: float) -> Matrix:
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        (cosine, 0.0, sine, 0.0),
        (0.0, 1.0, 0.0, 0.0),
        (-sine, 0.0, cosine, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )


def rotation_z(angle: float) -> Matrix:
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        (cosine, -sine, 0.0, 0.0),
        (sine, cosine, 0.0, 0.0),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )


def perspective(fov_y: float, aspect_y: float, near: float, far: float) -> Matrix:
    scale = 1.0 / math.tan(fov_y / 2.0)
    return (
        (aspect_y * scale, 0.0, 0.0, 0.0),
        (0.0, scale, 0.0, 0.0),
        (0.0, 0.0, far / (far - near), -(far * near) / (far - near)),
        (0.0, 0.0, 1.0, 0.0),
    )


def look_at(eye: Vec3, target: Vec3, up: Vec3) -> Matrix:
    forward = normalize(subtract(target, eye))
    right = normalize(cross(up, forward))
    camera_up = cross(forward, right)
    return (
        (right.x, right.y, right.z, -dot(right, eye)),
        (camera_up.x, camera_up.y, camera_up.z, -dot(camera_up, eye)),
        (forward.x, forward.y, forward.z, -dot(forward, eye)),
        (0.0, 0.0, 0.0, 1.0),
    )


def load_mesh(
    obj_path: Path,
    png_path: Path,
    scale: Vec3,
    translation: Vec3,
    rotation: Vec3,
) -> Mesh:
    vertices: list[Vec3] = []
    texcoords: list[Vec2] = []
    faces: list[Face] = []

    with obj_path.open(encoding="utf-8") as obj_file:
        for line_number, line in enumerate(obj_file, start=1):
            fields = line.partition("#")[0].split()
            if not fields or fields[0].startswith("#"):
                continue
            try:
                if fields[0] == "v":
                    vertices.append(Vec3(*(float(value) for value in fields[1:4])))
                elif fields[0] == "vt":
                    texcoords.append(Vec2(float(fields[1]), float(fields[2])))
                elif fields[0] == "f":
                    corners = []
                    for field in fields[1:]:
                        indices = field.split("/")
                        vertex_index = int(indices[0])
                        texcoord_index = int(indices[1]) if len(indices) > 1 and indices[1] else 0
                        if vertex_index < 0:
                            vertex_index = len(vertices) + vertex_index + 1
                        if texcoord_index < 0:
                            texcoord_index = len(texcoords) + texcoord_index + 1
                        if texcoord_index == 0:
                            raise ValueError("face corner is missing a texture-coordinate index")
                        corners.append((vertex_index - 1, texcoord_index - 1))
                    for index in range(1, len(corners) - 1):
                        triangle = (corners[0], corners[index], corners[index + 1])
                        faces.append(
                            Face(
                                tuple(corner[0] for corner in triangle),
                                tuple(texcoords[corner[1]] for corner in triangle),
                            )
                        )
            except (IndexError, TypeError, ValueError) as error:
                raise ValueError(f"{obj_path}:{line_number}: invalid OBJ data: {error}") from error

    if not vertices or not faces:
        raise ValueError(f"{obj_path}: OBJ file contains no renderable faces")

    for face in faces:
        if any(index < 0 or index >= len(vertices) for index in face.vertices):
            raise ValueError(f"{obj_path}: face references a vertex outside the vertex list")

    texture = pygame.image.load(str(png_path))
    texture_size = texture.get_size()
    texture_pixels = pygame.image.tobytes(texture, "RGBA")
    return Mesh(vertices, faces, texture_size, texture_pixels, scale, translation, rotation)


def make_scene() -> list[Mesh]:
    one = Vec3(1.0, 1.0, 1.0)
    return [
        load_mesh(
            ROOT / "assets" / "runway.obj",
            ROOT / "assets" / "runway.png",
            one,
            Vec3(0.0, -1.5, 23.0),
            Vec3(0.0, 0.0, 0.0),
        ),
        load_mesh(
            ROOT / "assets" / "f22.obj",
            ROOT / "assets" / "f22.png",
            one,
            Vec3(0.0, -1.3, 5.0),
            Vec3(0.0, -math.pi / 2.0, 0.0),
        ),
        load_mesh(
            ROOT / "assets" / "efa.obj",
            ROOT / "assets" / "efa.png",
            one,
            Vec3(-2.0, -1.3, 9.0),
            Vec3(0.0, -math.pi / 2.0, 0.0),
        ),
        load_mesh(
            ROOT / "assets" / "f117.obj",
            ROOT / "assets" / "f117.png",
            one,
            Vec3(2.0, -1.3, 9.0),
            Vec3(0.0, -math.pi / 2.0, 0.0),
        ),
    ]


def frustum_planes(fov_x: float, fov_y: float) -> tuple[tuple[Vec3, Vec3], ...]:
    return (
        (Vec3(0.0, 0.0, 0.0), Vec3(math.cos(fov_x / 2), 0.0, math.sin(fov_x / 2))),
        (Vec3(0.0, 0.0, 0.0), Vec3(-math.cos(fov_x / 2), 0.0, math.sin(fov_x / 2))),
        (Vec3(0.0, 0.0, 0.0), Vec3(0.0, -math.cos(fov_y / 2), math.sin(fov_y / 2))),
        (Vec3(0.0, 0.0, 0.0), Vec3(0.0, math.cos(fov_y / 2), math.sin(fov_y / 2))),
        (Vec3(0.0, 0.0, NEAR), Vec3(0.0, 0.0, 1.0)),
        (Vec3(0.0, 0.0, FAR), Vec3(0.0, 0.0, -1.0)),
    )


def clip_polygon(
    vertices: list[tuple[Vec3, Vec2]],
    planes: tuple[tuple[Vec3, Vec3], ...],
) -> list[tuple[Vec3, Vec2]]:
    for plane_point, plane_normal in planes:
        if not vertices:
            break
        clipped: list[tuple[Vec3, Vec2]] = []
        previous = vertices[-1]
        previous_distance = dot(subtract(previous[0], plane_point), plane_normal)
        for current in vertices:
            current_distance = dot(subtract(current[0], plane_point), plane_normal)
            if (current_distance < 0) != (previous_distance < 0):
                amount = previous_distance / (previous_distance - current_distance)
                point = add(previous[0], multiply(subtract(current[0], previous[0]), amount))
                uv = Vec2(
                    previous[1].x + amount * (current[1].x - previous[1].x),
                    previous[1].y + amount * (current[1].y - previous[1].y),
                )
                clipped.append((point, uv))
            if current_distance >= 0:
                clipped.append(current)
            previous, previous_distance = current, current_distance
        vertices = clipped
    return vertices


def shade(color: int, factor: float) -> int:
    factor = min(1.0, max(0.0, factor))
    alpha = color & 0xFF000000
    red = int(((color >> 16) & 0xFF) * factor)
    green = int(((color >> 8) & 0xFF) * factor)
    blue = int((color & 0xFF) * factor)
    return alpha | (red << 16) | (green << 8) | blue


def project_triangles(
    meshes: list[Mesh],
    camera: Camera,
    width: int,
    height: int,
    cull_backfaces: bool,
) -> list[RenderTriangle]:
    fov_y = math.pi / 3.0
    aspect_y = height / width
    aspect_x = width / height
    fov_x = 2.0 * math.atan(math.tan(fov_y / 2.0) * aspect_x)
    projection = perspective(fov_y, aspect_y, NEAR, FAR)
    planes = frustum_planes(fov_x, fov_y)
    view = look_at(camera.position, add(camera.position, camera.direction), Vec3(0.0, 1.0, 0.0))
    projected: list[RenderTriangle] = []

    for mesh in meshes:
        world = translation_matrix(mesh.translation)
        for rotation in (
            rotation_x(mesh.rotation.x),
            rotation_y(mesh.rotation.y),
            rotation_z(mesh.rotation.z),
        ):
            world = mat4_mul(world, rotation)
        world = mat4_mul(world, scale_matrix(mesh.scale))

        for face in mesh.faces:
            camera_points = []
            for index in face.vertices:
                point = mesh.vertices[index]
                transformed = mat4_mul_vec4(world, Vec4(point.x, point.y, point.z, 1.0))
                camera_points.append(mat4_mul_vec4(view, transformed))

            points3 = [Vec3(point.x, point.y, point.z) for point in camera_points]
            normal = normalize(cross(subtract(points3[1], points3[0]), subtract(points3[2], points3[0])))
            if cull_backfaces and dot(normal, multiply(points3[0], -1.0)) < 0:
                continue

            polygon = clip_polygon(list(zip(points3, face.texcoords)), planes)
            for index in range(1, len(polygon) - 1):
                clipped = (polygon[0], polygon[index], polygon[index + 1])
                screen_points = []
                for point, _ in clipped:
                    projected_point = mat4_mul_vec4(projection, Vec4(point.x, point.y, point.z, 1.0))
                    if projected_point.w == 0:
                        break
                    inverse_w = 1.0 / projected_point.w
                    screen_points.append(
                        Vec4(
                            (projected_point.x * inverse_w + 1.0) * width / 2.0,
                            (-projected_point.y * inverse_w + 1.0) * height / 2.0,
                            projected_point.z * inverse_w,
                            projected_point.w,
                        )
                    )
                if len(screen_points) != 3:
                    continue
                intensity = -dot(normal, Vec3(*LIGHT_DIRECTION))
                projected.append(
                    RenderTriangle(
                        tuple(screen_points),
                        tuple(item[1] for item in clipped), # type: ignore
                        shade(face.color, intensity),
                        mesh,
                    )
                )
    return projected


class FrameBuffer:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 4)
        self.depth = [1.0] * (width * height)

    def clear(self, color: int = 0xFF000000) -> None:
        rgba = bytes(((color >> 16) & 255, (color >> 8) & 255, color & 255, (color >> 24) & 255))
        self.pixels[:] = rgba * (self.width * self.height)
        self.depth[:] = [1.0] * (self.width * self.height)

    def pixel(self, x: int, y: int, color: int) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        offset = (y * self.width + x) * 4
        self.pixels[offset] = (color >> 16) & 255
        self.pixels[offset + 1] = (color >> 8) & 255
        self.pixels[offset + 2] = color & 255
        self.pixels[offset + 3] = (color >> 24) & 255

    def line(self, start: tuple[int, int], end: tuple[int, int], color: int) -> None:
        x0, y0 = start
        x1, y1 = end
        delta_x, delta_y = x1 - x0, y1 - y0
        length = max(abs(delta_x), abs(delta_y))
        if length == 0:
            self.pixel(x0, y0, color)
            return
        x_step, y_step = delta_x / length, delta_y / length
        x, y = float(x0), float(y0)
        for _ in range(length + 1):
            self.pixel(round(x), round(y), color)
            x += x_step
            y += y_step

    def sample_texture(self, mesh: Mesh, u: float, v: float) -> int:
        texture_width, texture_height = mesh.texture_size
        tex_x = abs(int(u * texture_width)) % texture_width
        tex_y = abs(int(v * texture_height)) % texture_height
        offset = (tex_y * texture_width + tex_x) * 4
        red, green, blue, alpha = mesh.texture_pixels[offset : offset + 4]
        return (alpha << 24) | (red << 16) | (green << 8) | blue

    def fill_triangle(self, triangle: RenderTriangle, textured: bool) -> None:
        a, b, c = (
            Vec4(int(point.x), int(point.y), point.z, point.w)
            for point in triangle.points
        )
        min_x = max(0, math.floor(min(a.x, b.x, c.x)))
        max_x = min(self.width - 1, math.ceil(max(a.x, b.x, c.x)))
        min_y = max(0, math.floor(min(a.y, b.y, c.y)))
        max_y = min(self.height - 1, math.ceil(max(a.y, b.y, c.y)))
        area = (c.x - a.x) * (b.y - a.y) - (c.y - a.y) * (b.x - a.x)
        if area == 0:
            return

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                alpha = ((c.x - x) * (b.y - y) - (c.y - y) * (b.x - x)) / area
                beta = ((a.x - x) * (c.y - y) - (a.y - y) * (c.x - x)) / area
                gamma = 1.0 - alpha - beta
                if min(alpha, beta, gamma) < 0:
                    continue

                reciprocal_w = alpha / a.w + beta / b.w + gamma / c.w
                depth = 1.0 - reciprocal_w
                pixel_index = y * self.width + x
                if depth >= self.depth[pixel_index]:
                    continue

                if textured:
                    if reciprocal_w == 0:
                        continue
                    u = (
                        alpha * triangle.texcoords[0].x / a.w
                        + beta * triangle.texcoords[1].x / b.w
                        + gamma * triangle.texcoords[2].x / c.w
                    ) / reciprocal_w
                    v = (
                        alpha * triangle.texcoords[0].y / a.w
                        + beta * triangle.texcoords[1].y / b.w
                        + gamma * triangle.texcoords[2].y / c.w
                    ) / reciprocal_w
                    color = self.sample_texture(triangle.mesh, u, 1.0 - v)
                else:
                    color = triangle.color

                self.depth[pixel_index] = depth
                self.pixel(x, y, color)


RENDER_METHODS = ("wire-vertex", "wire", "fill", "fill-wire", "textured", "textured-wire")


def update_camera_controls(camera: Camera, pressed_keys: set[int], delta_time: float) -> None:
    if pygame.K_w in pressed_keys:
        camera.pitch += 3.0 * delta_time
    if pygame.K_s in pressed_keys:
        camera.pitch -= 3.0 * delta_time
    if pygame.K_RIGHT in pressed_keys:
        camera.yaw += delta_time
    if pygame.K_LEFT in pressed_keys:
        camera.yaw -= delta_time
    if pygame.K_UP in pressed_keys:
        camera.position = add(camera.position, multiply(camera.direction, 5.0 * delta_time))
    if pygame.K_DOWN in pressed_keys:
        camera.position = subtract(camera.position, multiply(camera.direction, 5.0 * delta_time))


def render_frame(
    meshes: list[Mesh],
    camera: Camera,
    width: int = WIDTH,
    height: int = HEIGHT,
    render_method: str = "textured",
    cull_backfaces: bool = True,
) -> FrameBuffer:
    framebuffer = FrameBuffer(width, height)
    framebuffer.clear()
    for y in range(0, height, 10):
        for x in range(0, width, 10):
            framebuffer.pixel(x, y, 0xFF444444)

    triangles = project_triangles(meshes, camera, width, height, cull_backfaces)
    filled = render_method in ("fill", "fill-wire")
    textured = render_method in ("textured", "textured-wire")
    for triangle in triangles:
        if filled or textured:
            framebuffer.fill_triangle(triangle, textured)
        if render_method in ("wire", "wire-vertex", "fill-wire", "textured-wire"):
            points = triangle.points
            for index in range(3):
                start = points[index]
                end = points[(index + 1) % 3]
                framebuffer.line((int(start.x), int(start.y)), (int(end.x), int(end.y)), 0xFFFFFFFF)
        if render_method == "wire-vertex":
            for point in triangle.points:
                for y in range(int(point.y) - 3, int(point.y) + 3):
                    for x in range(int(point.x) - 3, int(point.x) + 3):
                        framebuffer.pixel(x, y, 0xFF0000FF)
    return framebuffer


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive Python software 3D renderer")
    parser.add_argument("--width", type=int, default=WIDTH, help="internal framebuffer width")
    parser.add_argument("--height", type=int, default=HEIGHT, help="internal framebuffer height")
    args = parser.parse_args()
    if args.width <= 0 or args.height <= 0:
        parser.error("framebuffer dimensions must be positive")

    pygame.init()
    window = pygame.display.set_mode((args.width * 3, args.height * 3), pygame.RESIZABLE)
    pygame.display.set_caption("3D Software Renderer")
    clock = pygame.time.Clock()
    camera = Camera()
    meshes = make_scene()
    render_method = "textured"
    cull_backfaces = True
    running = True
    previous_time = time.perf_counter()

    while running:
        current_time = time.perf_counter()
        delta_time = min(current_time - previous_time, 0.1)
        previous_time = current_time
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif pygame.K_1 <= event.key <= pygame.K_6:
                    render_method = RENDER_METHODS[event.key - pygame.K_1]
                elif event.key == pygame.K_c:
                    cull_backfaces = True
                elif event.key == pygame.K_x:
                    cull_backfaces = False

        pressed = pygame.key.get_pressed()
        camera_keys = (pygame.K_w, pygame.K_s, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN)
        update_camera_controls(camera, {key for key in camera_keys if pressed[key]}, delta_time)
        frame = render_frame(
            meshes,
            camera,
            args.width,
            args.height,
            render_method,
            cull_backfaces,
        )
        image = pygame.image.frombuffer(frame.pixels, (args.width, args.height), "RGBA")
        window.blit(pygame.transform.scale(image, window.get_size()), (0, 0))
        pygame.display.flip()
        clock.tick(120)

    pygame.quit()


if __name__ == "__main__":
    main()
