import math
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from applications.final.application import DemoApplication as FinalApplication
from applications.soft_body.application import DemoApplication as SoftBodyApplication


class ApplicationStabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.screen = pygame.display.set_mode((1280, 720))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_soft_body_starts_without_a_spring_energy_spike(self) -> None:
        application = SoftBodyApplication(self.screen)
        application.setup()

        application.update(1.0 / 60.0)

        fastest_particle = max(particle.velocity.magnitude() for particle in application.particles)
        self.assertLess(fastest_particle, 100.0)

    def test_final_scene_remains_bounded_as_initial_stack_settles(self) -> None:
        application = FinalApplication(self.screen)
        application.setup()

        for _ in range(180):
            application.update(1.0 / 60.0)

        velocities = [body.velocity.magnitude() for body in application.world.bodies]
        self.assertTrue(all(math.isfinite(speed) for speed in velocities))
        self.assertLess(max(velocities), 800.0)


if __name__ == "__main__":
    unittest.main()
