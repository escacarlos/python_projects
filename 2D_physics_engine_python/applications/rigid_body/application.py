import math
import pygame

from app_base import Application, BACKGROUND
from engine import Body, Circle, PhysicsWorld, Vec2, contain_circle


class DemoApplication(Application):
    def setup(self) -> None:
        self.world = PhysicsWorld()
        self.dragged_ball = Body(Circle(100), Vec2(3000, 1300), 0.0)
        self.large_ball = Body(Circle(200), Vec2(self.width / 2.0, self.height / 2.0), 0.0)
        self.body = Body(Circle(50), Vec2(500, 100), 1.0)
        self.world.bodies.extend((self.dragged_ball, self.large_ball, self.body))
        self.contacts = []

    def events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.type == pygame.MOUSEMOTION:
                self.dragged_ball.position = Vec2(*event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                ball = Body(Circle(40), Vec2(*event.pos), 1.0, restitution=0.8)
                self.world.bodies.append(ball)

    def update(self, dt: float) -> None:
        for body in self.world.bodies:
            body.torque += 200.0
            body.add_force(Vec2(100.0, 0.0))
        self.contacts = self.world.step(dt)
        for body in self.world.bodies:
            contain_circle(body, self.width, self.height)

    def render(self) -> None:
        self.screen.fill(BACKGROUND)
        for body in self.world.bodies:
            color = (0, 0, 255) if body.colliding else (255, 255, 255)
            self.draw_circle(body.position, body.shape.radius, color, 1)
            direction = Vec2(math.cos(body.rotation), math.sin(body.rotation))
            self.draw_line(body.position, body.position + direction * body.shape.radius, color)
        for contact in self.contacts:
            self.draw_circle(contact.point, 3, (255, 0, 255))
            self.draw_line(contact.point, contact.point + contact.normal * 15, (255, 0, 255))
