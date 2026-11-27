import unittest

from engine import Body, Circle, Particle, PhysicsWorld, Vec2, box, collide, spring_force


class ParticleTests(unittest.TestCase):
    def test_integrate_applies_force_and_clears_accumulated_force(self) -> None:
        particle = Particle(Vec2(), 2.0)
        particle.add_force(Vec2(4.0, 0.0))

        particle.integrate(0.5)

        self.assertAlmostEqual(particle.velocity.x, 1.0)
        self.assertAlmostEqual(particle.position.x, 0.5)
        self.assertEqual(particle.force, Vec2())


class CollisionTests(unittest.TestCase):
    def test_circle_collision_separates_dynamic_body_from_static_body(self) -> None:
        fixed = Body(Circle(10.0), Vec2(), 0.0)
        moving = Body(Circle(10.0), Vec2(15.0, 0.0), 1.0, velocity=Vec2(-5.0, 0.0))
        world = PhysicsWorld(gravity=0.0, bodies=[fixed, moving])

        contacts = world.step(0.01)

        self.assertEqual(len(contacts), 1)
        self.assertEqual(fixed.position, Vec2())
        self.assertGreater(moving.position.x, 19.0)
        self.assertGreaterEqual(moving.velocity.x, 0.0)

    def test_polygon_circle_collision_is_detected(self) -> None:
        wall = Body(box(40.0, 20.0), Vec2(), 0.0)
        ball = Body(Circle(8.0), Vec2(22.0, 0.0), 1.0)

        contact = collide(wall, ball)

        self.assertIsNotNone(contact)
        self.assertGreater(contact.normal.x, 0.0)
        self.assertGreater(contact.depth, 0.0)

    def test_separated_shapes_do_not_collide(self) -> None:
        first = Body(box(20.0, 20.0), Vec2(), 1.0)
        second = Body(Circle(5.0), Vec2(30.0, 0.0), 1.0)

        self.assertIsNone(collide(first, second))

    def test_polygon_contact_point_stays_near_the_overlapping_faces(self) -> None:
        floor = Body(box(1870.0, 50.0), Vec2(960.0, 830.0), 0.0)
        crate = Body(box(50.0, 50.0), Vec2(1460.0, 804.0), 1.0)

        contact = collide(floor, crate)

        self.assertIsNotNone(contact)
        self.assertLess(abs(contact.point.x - crate.position.x), 30.0)

    def test_friction_does_not_increase_collision_energy(self) -> None:
        fixed = Body(Circle(10.0), Vec2(), 0.0)
        moving = Body(Circle(10.0), Vec2(0.0, 19.0), 1.0, velocity=Vec2(5.0, -5.0))
        contact = collide(fixed, moving)
        initial_energy = 0.5 * moving.mass * moving.velocity.magnitude_squared()

        contact.resolve()

        final_energy = 0.5 * moving.mass * moving.velocity.magnitude_squared()
        self.assertLessEqual(final_energy, initial_energy)


class SpringTests(unittest.TestCase):
    def test_spring_at_its_rest_length_applies_no_force(self) -> None:
        force = spring_force(Vec2(200.0, 0.0), Vec2(), 200.0, 1500.0)

        self.assertEqual(force, Vec2())


if __name__ == "__main__":
    unittest.main()
