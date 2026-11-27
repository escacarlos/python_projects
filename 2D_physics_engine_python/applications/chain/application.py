import pygame

from app_base import Application, BACKGROUND
from engine import Particle, Vec2, contain_particle, drag_force, spring_force


class DemoApplication(Application):
    def setup(self) -> None:
        self.anchor = Vec2(self.width / 2.0, 30.0)
        self.rest_length = 15.0
        self.stiffness = 300.0
        self.push_force = Vec2()
        self.mouse_cursor = Vec2()
        self.dragging = False
        self.particles = [
            Particle(Vec2(self.anchor.x, self.anchor.y + index * self.rest_length), 2.0)
            for index in range(15)
        ]

    def events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_UP:
                    self.push_force.y = -2500.0
                elif event.key == pygame.K_DOWN:
                    self.push_force.y = 2500.0
                elif event.key == pygame.K_LEFT:
                    self.push_force.x = -2500.0
                elif event.key == pygame.K_RIGHT:
                    self.push_force.x = 2500.0
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    self.push_force.y = 0.0
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self.push_force.x = 0.0
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_cursor = Vec2(*event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.dragging:
                self.dragging = True
                self.mouse_cursor = Vec2(*event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
                self.dragging = False
                last = self.particles[-1]
                pull = last.position - self.mouse_cursor
                last.velocity = pull.normalized() * (pull.magnitude() * 5.0)

    def update(self, dt: float) -> None:
        for particle in self.particles:
            particle.add_force(self.push_force)
            particle.add_force(drag_force(particle.velocity, 0.002))
            particle.add_force(Vec2(0.0, particle.mass * 9.8 * 50.0))
        damping = 0.2 * 2.0 * (self.stiffness * 1.0) ** 0.5
        first = self.particles[0]
        first.add_force(spring_force(
            first.position, self.anchor, self.rest_length, self.stiffness,
            first.velocity, damping=damping,
        ))
        for current, previous in zip(self.particles[1:], self.particles):
            reduced_mass = 1.0 / (current.inverse_mass + previous.inverse_mass)
            damping = 0.2 * 2.0 * (self.stiffness * reduced_mass) ** 0.5
            force = spring_force(
                current.position, previous.position, self.rest_length, self.stiffness,
                current.velocity, previous.velocity, damping,
            )
            current.add_force(force)
            previous.add_force(-force)
        for particle in self.particles:
            particle.integrate(dt)
            contain_particle(particle, self.width, self.height)

    def render(self) -> None:
        self.screen.fill(BACKGROUND)
        if self.dragging:
            self.draw_line(self.particles[-1].position, self.mouse_cursor, (0, 0, 255))
        self.draw_circle(self.anchor, 5, (0, 17, 85))
        self.draw_line(self.anchor, self.particles[0].position, (49, 49, 49))
        for previous, current in zip(self.particles, self.particles[1:]):
            self.draw_line(previous.position, current.position, (49, 49, 49))
        for particle in self.particles:
            self.draw_circle(particle.position, particle.radius, (238, 187, 0))
