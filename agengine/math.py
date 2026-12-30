"""Tiny numpy-backed 3D math used by the engine.

Kept dependency-free apart from numpy (already on the phone). Vectors are
immutable value objects so agents can pass them around as plain lists/dicts.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

import numpy as np


@dataclass(frozen=True)
class Vector3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    @classmethod
    def zero(cls) -> "Vector3":
        return cls(0.0, 0.0, 0.0)

    @classmethod
    def one(cls) -> "Vector3":
        return cls(1.0, 1.0, 1.0)

    @classmethod
    def from_iter(cls, vals: Iterable[float]) -> "Vector3":
        v = list(vals)
        if len(v) != 3:
            raise ValueError(f"Vector3 needs exactly 3 values, got {len(v)}")
        return cls(float(v[0]), float(v[1]), float(v[2]))

    def to_list(self) -> list[float]:
        return [self.x, self.y, self.z]

    def __add__(self, other: "Vector3") -> "Vector3":
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vector3") -> "Vector3":
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> "Vector3":
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)

    def __rmul__(self, scalar: float) -> "Vector3":
        return self * scalar

    def __truediv__(self, scalar: float) -> "Vector3":
        if scalar == 0.0:
            raise ZeroDivisionError("Vector3 division by zero")
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)

    def dot(self, other: "Vector3") -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vector3") -> "Vector3":
        return Vector3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def length(self) -> float:
        return math.sqrt(self.dot(self))

    def normalized(self) -> "Vector3":
        n = self.length()
        if n == 0.0:
            return Vector3.zero()
        return self * (1.0 / n)


@dataclass(frozen=True)
class Transform:
    location: Vector3 = Vector3.zero()
    rotation: Vector3 = Vector3.zero()  # Euler degrees (pitch, yaw, roll)
    scale: Vector3 = Vector3.one()

    def to_dict(self) -> dict:
        return {
            "location": self.location.to_list(),
            "rotation": self.rotation.to_list(),
            "scale": self.scale.to_list(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Transform":
        return cls(
            location=Vector3.from_iter(d.get("location", (0, 0, 0))),
            rotation=Vector3.from_iter(d.get("rotation", (0, 0, 0))),
            scale=Vector3.from_iter(d.get("scale", (1, 1, 1))),
        )
