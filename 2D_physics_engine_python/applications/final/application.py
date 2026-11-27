import math
import pygame

from app_base import Application, BACKGROUND
from engine import Body, Circle, DistanceJoint, PhysicsWorld, Polygon, Vec2, box


class DemoApplication(Application):
    def setup(self) -> None:
        self.debug = False
        self.scale = min(self.width / 1920.0, self.height / 1080.0)
        self.offset = Vec2(
            (self.width - 1920.0 * self.scale) / 2.0,
            (self.height - 1080.0 * self.scale) / 2.0,
        )
        self.world = PhysicsWorld(gravity=9.8 * self.scale)
        self.background = pygame.transform.smoothscale(
            self.texture("angrybirds/background.png"), self.screen.get_size()
        )

        bird = Body(Circle(self.size(45)), self.point(100, 760), 3.0, texture="angrybirds/bird-red.png")
        self.world.bodies.append(bird)
        floor = Body(box(self.size(1870), self.size(50)), self.point(960, 830), 0.0)
        left_wall = Body(box(self.size(50), self.size(880)), self.point(0, 505), 0.0)
        right_wall = Body(box(self.size(50), self.size(880)), self.point(1920, 505), 0.0)
        self.world.bodies.extend((floor, left_wall, right_wall))

        for index in range(1, 5):
            body = Body(box(self.size(50), self.size(50)), self.point(600, 830 - index * 55), 10.0 / index, texture="angrybirds/wood-box.png", friction=0.9, restitution=0.1)
            self.world.bodies.append(body)

        plank1 = Body(box(self.size(50), self.size(150)), self.point(980, 730), 5.0, texture="angrybirds/wood-plank-solid.png", restitution=0.1)
        plank2 = Body(box(self.size(50), self.size(150)), self.point(1140, 730), 5.0, texture="angrybirds/wood-plank-solid.png", restitution=0.1)
        plank3 = Body(box(self.size(250), self.size(25)), self.point(1060, 630), 2.0, texture="angrybirds/wood-plank-cracked.png", restitution=0.1)
        self.world.bodies.extend((plank1, plank2, plank3))

        triangle = Polygon((
            Vec2(self.size(30), self.size(30)),
            Vec2(self.size(-30), self.size(30)),
            Vec2(0, self.size(-30)),
        ))
        self.world.bodies.append(Body(triangle, self.point(1060, 580), 0.5, texture="angrybirds/wood-triangle.png", restitution=0.1))

        for column in range(5):
            for row in range(column):
                position = self.point(1060 + 200 + column * 50 - row * 25, 830 - 50 - row * 52)
                body = Body(box(self.size(50), self.size(50)), position, 5.0 / (row + 1), texture="angrybirds/wood-box.png", friction=0.9, restitution=0.0)
                self.world.bodies.append(body)

        start = Body(box(self.size(80), self.size(20)), self.point(200, 200), 0.0, texture="angrybirds/rock-bridge-anchor.png")
        self.world.bodies.append(start)
        previous = floor
        for index in range(1, 11):
            position = self.point(200 + 30 + index * 33, 220)
            mass = 0.0 if index == 10 else 3.0
            step = Body(Circle(self.size(15)), position, mass, texture="angrybirds/wood-bridge-step.png", restitution=0.1)
            self.world.bodies.append(step)
            self.world.joints.append(DistanceJoint.at_world_point(previous, step, step.position))
            previous = step
        end = Body(box(self.size(80), self.size(20)), self.point(200 + 30 + 10 * 33 + 60, 200), 0.0, texture="angrybirds/rock-bridge-anchor.png")
        self.world.bodies.append(end)

        pigs = (
            (Circle(self.size(30)), self.point(1060, 780), 3.0, "angrybirds/pig-1.png"),
            (Circle(self.size(30)), self.point(1540, 780), 3.0, "angrybirds/pig-2.png"),
            (Circle(self.size(30)), self.point(1600, 780), 3.0, "angrybirds/pig-1.png"),
            (Circle(self.size(30)), self.point(220, 130), 1.0, "angrybirds/pig-2.png"),
        )
        self.world.bodies.extend(Body(shape, position, mass, texture=texture, restitution=0.1) for shape, position, mass, texture in pigs)
        self.contacts = []

    def size(self, value: float) -> float:
        return value * self.scale

    def point(self, x: float, y: float) -> Vec2:
        return Vec2(self.offset.x + x * self.scale, self.offset.y + y * self.scale)

    def events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_d:
                    self.debug = not self.debug
                elif event.key == pygame.K_UP:
                    self.world.bodies[0].apply_impulse(Vec2(0.0, -self.size(600.0)))
                elif event.key == pygame.K_LEFT:
                    self.world.bodies[0].apply_impulse(Vec2(-self.size(400.0), 0.0))
                elif event.key == pygame.K_RIGHT:
                    self.world.bodies[0].apply_impulse(Vec2(self.size(400.0), 0.0))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                position = Vec2(*event.pos)
                if event.button == 1:
                    body = Body(box(self.size(60), self.size(60)), position, 1.0, texture="angrybirds/rock-box.png", friction=0.9, restitution=0.1)
                elif event.button == 3:
                    body = Body(Circle(self.size(30)), position, 1.0, texture="angrybirds/rock-round.png", friction=0.4, restitution=0.1)
                else:
                    continue
                self.world.bodies.append(body)

    def update(self, dt: float) -> None:
        self.contacts = self.world.step(dt)

    def render(self) -> None:
        self.screen.blit(self.background, (0, 0))
        for body in self.world.bodies:
            if isinstance(body.shape, Circle):
                if body.texture and not self.debug:
                    diameter = body.shape.radius * 2
                    self.draw_texture(body.texture, body.position, (diameter, diameter), body.rotation)
                elif self.debug:
                    self.draw_circle(body.position, body.shape.radius, (0, 0, 255), 1)
                    direction = Vec2(math.cos(body.rotation), math.sin(body.rotation))
                    self.draw_line(body.position, body.position + direction * body.shape.radius, (0, 0, 255))
            else:
                vertices = body.shape.world_vertices(body.position, body.rotation)
                if body.texture and not self.debug:
                    self.draw_texture(body.texture, body.position, (body.shape.width, body.shape.height), body.rotation)
                elif self.debug:
                    pygame.draw.polygon(self.screen, (0, 0, 255), [(round(v.x), round(v.y)) for v in vertices], 1)
        for contact in self.contacts:
            self.draw_circle(contact.point, 3, (0, 255, 255))
            self.draw_line(contact.point, contact.point + contact.normal * 15, (0, 255, 255))
