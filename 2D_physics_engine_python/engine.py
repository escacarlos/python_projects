from __future__ import annotations

from dataclasses import dataclass, field
import math


@dataclass
class Vec2:
    x: float = 0.0
    y: float = 0.0

    def __add__(self, other: Vec2) -> Vec2:
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2) -> Vec2:
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vec2:
        return Vec2(self.x * scalar, self.y * scalar)

    __rmul__ = __mul__

    def __truediv__(self, scalar: float) -> Vec2:
        if scalar == 0:
            raise ZeroDivisionError("Cannot divide a vector by zero")
        return Vec2(self.x / scalar, self.y / scalar)

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

    def dot(self, other: Vec2) -> float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: Vec2) -> float:
        return self.x * other.y - self.y * other.x

    def magnitude_squared(self) -> float:
        return self.dot(self)

    def magnitude(self) -> float:
        return math.sqrt(self.magnitude_squared())

    def normalized(self) -> Vec2:
        length = self.magnitude()
        return self / length if length > 1e-12 else Vec2()

    def rotated(self, angle: float) -> Vec2:
        cosine, sine = math.cos(angle), math.sin(angle)
        return Vec2(cosine * self.x - sine * self.y, sine * self.x + cosine * self.y)

    def perpendicular(self) -> Vec2:
        return Vec2(-self.y, self.x)


@dataclass(frozen=True)
class Circle:
    radius: float

    def moment_of_inertia(self) -> float:
        return 0.5 * self.radius * self.radius


@dataclass(frozen=True)
class Polygon:
    vertices: tuple[Vec2, ...]

    def __post_init__(self) -> None:
        if len(self.vertices) < 3:
            raise ValueError("A polygon needs at least three vertices")

    @property
    def width(self) -> float:
        return max(vertex.x for vertex in self.vertices) - min(vertex.x for vertex in self.vertices)

    @property
    def height(self) -> float:
        return max(vertex.y for vertex in self.vertices) - min(vertex.y for vertex in self.vertices)

    def moment_of_inertia(self) -> float:
        numerator = 0.0
        denominator = 0.0
        for index, vertex in enumerate(self.vertices):
            following = self.vertices[(index + 1) % len(self.vertices)]
            cross = abs(vertex.cross(following))
            numerator += cross * (vertex.dot(vertex) + following.dot(following) + vertex.dot(following))
            denominator += cross
        return numerator / (6.0 * denominator) if denominator else 0.0

    def world_vertices(self, position: Vec2, rotation: float) -> list[Vec2]:
        return [vertex.rotated(rotation) + position for vertex in self.vertices]


def box(width: float, height: float) -> Polygon:
    half_width, half_height = width / 2.0, height / 2.0
    return Polygon((
        Vec2(-half_width, -half_height),
        Vec2(half_width, -half_height),
        Vec2(half_width, half_height),
        Vec2(-half_width, half_height),
    ))


@dataclass
class Particle:
    position: Vec2
    mass: float
    radius: float = 6.0
    velocity: Vec2 = field(default_factory=Vec2)
    force: Vec2 = field(default_factory=Vec2)

    @property
    def inverse_mass(self) -> float:
        return 1.0 / self.mass if self.mass else 0.0

    def add_force(self, force: Vec2) -> None:
        self.force = self.force + force

    def integrate(self, dt: float) -> None:
        if self.mass:
            self.velocity = self.velocity + self.force * (dt / self.mass)
            self.position = self.position + self.velocity * dt
        self.force = Vec2()


@dataclass
class Body:
    shape: Circle | Polygon
    position: Vec2
    mass: float
    velocity: Vec2 = field(default_factory=Vec2)
    rotation: float = 0.0
    angular_velocity: float = 0.0
    force: Vec2 = field(default_factory=Vec2)
    torque: float = 0.0
    restitution: float = 1.0
    friction: float = 0.7
    texture: str | None = None
    colliding: bool = False

    @property
    def inverse_mass(self) -> float:
        return 1.0 / self.mass if self.mass else 0.0

    @property
    def moment_of_inertia(self) -> float:
        return self.shape.moment_of_inertia() * self.mass

    @property
    def inverse_inertia(self) -> float:
        inertia = self.moment_of_inertia
        return 1.0 / inertia if inertia else 0.0

    @property
    def is_static(self) -> bool:
        return self.inverse_mass == 0.0

    def add_force(self, force: Vec2) -> None:
        self.force = self.force + force

    def apply_impulse(self, impulse: Vec2, arm: Vec2 | None = None) -> None:
        if self.is_static:
            return
        self.velocity = self.velocity + impulse * self.inverse_mass
        if arm is not None:
            self.angular_velocity += arm.cross(impulse) * self.inverse_inertia

    def local_to_world(self, point: Vec2) -> Vec2:
        return point.rotated(self.rotation) + self.position

    def world_to_local(self, point: Vec2) -> Vec2:
        return (point - self.position).rotated(-self.rotation)

    def integrate_forces(self, dt: float) -> None:
        if not self.is_static:
            self.velocity = self.velocity + self.force * (self.inverse_mass * dt)
            self.angular_velocity += self.torque * self.inverse_inertia * dt
        self.force = Vec2()
        self.torque = 0.0

    def integrate_velocity(self, dt: float) -> None:
        if not self.is_static:
            self.position = self.position + self.velocity * dt
            self.rotation += self.angular_velocity * dt


@dataclass
class Contact:
    a: Body
    b: Body
    normal: Vec2
    depth: float
    point: Vec2

    def resolve(self) -> None:
        total_inverse_mass = self.a.inverse_mass + self.b.inverse_mass
        if total_inverse_mass == 0.0:
            return

        correction = self.normal * (max(self.depth - 0.01, 0.0) / total_inverse_mass)
        self.a.position = self.a.position - correction * self.a.inverse_mass
        self.b.position = self.b.position + correction * self.b.inverse_mass

        arm_a = self.point - self.a.position
        arm_b = self.point - self.b.position
        velocity_a = self.a.velocity + arm_a.perpendicular() * self.a.angular_velocity
        velocity_b = self.b.velocity + arm_b.perpendicular() * self.b.angular_velocity
        relative_velocity = velocity_a - velocity_b
        normal_speed = relative_velocity.dot(self.normal)
        if normal_speed <= 0.0:
            return

        arm_a_cross_normal = arm_a.cross(self.normal)
        arm_b_cross_normal = arm_b.cross(self.normal)
        denominator = (
            total_inverse_mass
            + arm_a_cross_normal * arm_a_cross_normal * self.a.inverse_inertia
            + arm_b_cross_normal * arm_b_cross_normal * self.b.inverse_inertia
        )
        if denominator <= 1e-12:
            return

        restitution = min(self.a.restitution, self.b.restitution)
        normal_impulse = -(1.0 + restitution) * normal_speed / denominator
        impulse = self.normal * normal_impulse
        self.a.apply_impulse(impulse, arm_a)
        self.b.apply_impulse(-impulse, arm_b)

        velocity_a = self.a.velocity + arm_a.perpendicular() * self.a.angular_velocity
        velocity_b = self.b.velocity + arm_b.perpendicular() * self.b.angular_velocity
        relative_velocity = velocity_a - velocity_b
        tangent_velocity = relative_velocity - self.normal * relative_velocity.dot(self.normal)
        tangent = tangent_velocity.normalized()
        if tangent.magnitude_squared() == 0.0:
            return
        tangent_denominator = (
            total_inverse_mass
            + (arm_a.cross(tangent) ** 2) * self.a.inverse_inertia
            + (arm_b.cross(tangent) ** 2) * self.b.inverse_inertia
        )
        if tangent_denominator <= 1e-12:
            return
        friction_impulse = -relative_velocity.dot(tangent) / tangent_denominator
        friction_limit = abs(normal_impulse) * math.sqrt(max(0.0, self.a.friction * self.b.friction))
        friction_impulse = max(-friction_limit, min(friction_impulse, friction_limit))
        friction = tangent * friction_impulse
        self.a.apply_impulse(friction, arm_a)
        self.b.apply_impulse(-friction, arm_b)


def _project_polygon(vertices: list[Vec2], axis: Vec2) -> tuple[float, float]:
    projections = [vertex.dot(axis) for vertex in vertices]
    return min(projections), max(projections)


def _project_circle(position: Vec2, radius: float, axis: Vec2) -> tuple[float, float]:
    center = position.dot(axis)
    return center - radius, center + radius


def collide(a: Body, b: Body) -> Contact | None:
    axes: list[Vec2] = []
    vertices_a = a.shape.world_vertices(a.position, a.rotation) if isinstance(a.shape, Polygon) else None
    vertices_b = b.shape.world_vertices(b.position, b.rotation) if isinstance(b.shape, Polygon) else None

    for vertices in (vertices_a, vertices_b):
        if vertices:
            axes.extend((vertices[(i + 1) % len(vertices)] - vertices[i]).perpendicular().normalized()
                        for i in range(len(vertices)))
    if isinstance(a.shape, Circle) and vertices_b:
        closest = min(vertices_b, key=lambda vertex: (vertex - a.position).magnitude_squared())
        axes.append((closest - a.position).normalized())
    if isinstance(b.shape, Circle) and vertices_a:
        closest = min(vertices_a, key=lambda vertex: (vertex - b.position).magnitude_squared())
        axes.append((closest - b.position).normalized())
    if isinstance(a.shape, Circle) and isinstance(b.shape, Circle):
        axes.append((b.position - a.position).normalized())

    if not axes:
        return None

    minimum_overlap = math.inf
    best_axis = Vec2()
    for axis in axes:
        if axis.magnitude_squared() <= 1e-12:
            continue
        projection_a = (
            _project_circle(a.position, a.shape.radius, axis)
            if isinstance(a.shape, Circle)
            else _project_polygon(vertices_a or [], axis)
        )
        projection_b = (
            _project_circle(b.position, b.shape.radius, axis)
            if isinstance(b.shape, Circle)
            else _project_polygon(vertices_b or [], axis)
        )
        overlap = min(
            projection_a[1] - projection_b[0],
            projection_b[1] - projection_a[0],
        )
        if overlap < 0:
            return None
        if overlap < minimum_overlap:
            minimum_overlap = overlap
            best_axis = axis

    if (b.position - a.position).dot(best_axis) < 0:
        best_axis = -best_axis
    support_a = _support(a, best_axis, b.position)
    support_b = _support(b, -best_axis, a.position)
    return Contact(a, b, best_axis, minimum_overlap, (support_a + support_b) * 0.5)


def _support(body: Body, direction: Vec2, toward: Vec2) -> Vec2:
    if isinstance(body.shape, Circle):
        return body.position + direction * body.shape.radius
    vertices = body.shape.world_vertices(body.position, body.rotation)
    maximum = max(vertex.dot(direction) for vertex in vertices)
    face = [vertex for vertex in vertices if maximum - vertex.dot(direction) <= 1e-6]
    if len(face) == 1:
        return face[0]

    start, end = face[0], face[1]
    edge = end - start
    edge_length_squared = edge.magnitude_squared()
    if edge_length_squared == 0.0:
        return start
    fraction = max(0.0, min(1.0, (toward - start).dot(edge) / edge_length_squared))
    return start + edge * fraction


@dataclass
class DistanceJoint:
    a: Body
    b: Body
    anchor_a: Vec2
    anchor_b: Vec2

    @classmethod
    def at_world_point(cls, a: Body, b: Body, point: Vec2) -> DistanceJoint:
        return cls(a, b, a.world_to_local(point), b.world_to_local(point))

    def solve(self) -> None:
        world_a = self.a.local_to_world(self.anchor_a)
        world_b = self.b.local_to_world(self.anchor_b)
        error = world_b - world_a
        total_inverse_mass = self.a.inverse_mass + self.b.inverse_mass
        if total_inverse_mass == 0.0:
            return
        correction = error * (0.25 / total_inverse_mass)
        self.a.position = self.a.position + correction * self.a.inverse_mass
        self.b.position = self.b.position - correction * self.b.inverse_mass

        relative_velocity = self.b.velocity - self.a.velocity
        axis = error.normalized()
        speed = relative_velocity.dot(axis)
        if speed:
            impulse = axis * (speed / total_inverse_mass)
            self.a.apply_impulse(impulse)
            self.b.apply_impulse(-impulse)


@dataclass
class PhysicsWorld:
    gravity: float = 9.8
    bodies: list[Body] = field(default_factory=list)
    joints: list[DistanceJoint] = field(default_factory=list)

    def step(self, dt: float) -> list[Contact]:
        for body in self.bodies:
            body.colliding = False
            body.add_force(Vec2(0.0, body.mass * self.gravity * 50.0))
            body.integrate_forces(dt)
        for body in self.bodies:
            body.integrate_velocity(dt)

        contacts: list[Contact] = []
        for index, a in enumerate(self.bodies):
            for b in self.bodies[index + 1:]:
                contact = collide(a, b)
                if contact is not None:
                    a.colliding = b.colliding = True
                    contacts.append(contact)
                    contact.resolve()
        for _ in range(10):
            for joint in self.joints:
                joint.solve()
        return contacts


def spring_force(
    position: Vec2,
    other: Vec2,
    rest_length: float,
    stiffness: float,
    velocity: Vec2 | None = None,
    other_velocity: Vec2 | None = None,
    damping: float = 0.0,
) -> Vec2:
    displacement = position - other
    direction = displacement.normalized()
    relative_speed = ((velocity or Vec2()) - (other_velocity or Vec2())).dot(direction)
    magnitude = -stiffness * (displacement.magnitude() - rest_length) - damping * relative_speed
    return direction * magnitude


def drag_force(velocity: Vec2, coefficient: float) -> Vec2:
    speed_squared = velocity.magnitude_squared()
    return velocity.normalized() * (-coefficient * speed_squared)


def contain_particle(particle: Particle, width: int, height: int) -> None:
    if particle.position.x - particle.radius <= 0:
        particle.position.x = particle.radius
        particle.velocity.x *= -0.9
    elif particle.position.x + particle.radius >= width:
        particle.position.x = width - particle.radius
        particle.velocity.x *= -0.9
    if particle.position.y - particle.radius <= 0:
        particle.position.y = particle.radius
        particle.velocity.y *= -0.9
    elif particle.position.y + particle.radius >= height:
        particle.position.y = height - particle.radius
        particle.velocity.y *= -0.9


def contain_circle(body: Body, width: int, height: int) -> None:
    if not isinstance(body.shape, Circle):
        return
    radius = body.shape.radius
    if body.position.x - radius <= 0:
        body.position.x = radius
        body.velocity.x *= -0.9
    elif body.position.x + radius >= width:
        body.position.x = width - radius
        body.velocity.x *= -0.9
    if body.position.y - radius <= 0:
        body.position.y = radius
        body.velocity.y *= -0.9
    elif body.position.y + radius >= height:
        body.position.y = height - radius
        body.velocity.y *= -0.9
