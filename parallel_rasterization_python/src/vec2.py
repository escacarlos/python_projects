import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec2:
    x: float
    y: float

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, factor: float) -> "Vec2":
        return Vec2(self.x * factor, self.y * factor)

    def __truediv__(self, factor: float) -> "Vec2":
        return Vec2(self.x / factor, self.y / factor)

    def length(self) -> float:
        return math.sqrt(self.x * self.x + self.y * self.y)

    def dot(self, other: "Vec2") -> float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: "Vec2") -> float:
        return self.x * other.y - self.y * other.x

    def normalized(self) -> "Vec2":
        length = self.length()
        if length == 0:
            return Vec2(0.0, 0.0)
        return self / length

    def rotate(self, center: "Vec2", angle: float) -> "Vec2":
        offset = self - center
        cosine = math.cos(angle)
        sine = math.sin(angle)
        return Vec2(
            offset.x * cosine - offset.y * sine + center.x,
            offset.x * sine + offset.y * cosine + center.y,
        )
