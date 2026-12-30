"""Lightweight headless physics: AABB/sphere overlap, raycast, Euler integration.

Runs on the CPU with numpy. Good enough for agent-driven gameplay prototypes;
not a substitute for Chaos/PhysX (and never claimed to be).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .math import Transform, Vector3

@dataclass
class RigidBody:
    velocity: Vector3 = Vector3.zero()
    mass: float = 1.0
    gravity_scale: float = 1.0
    linear_damping: float = 0.0  # 0..1 per second
    kinematic: bool = False


@dataclass
class CollisionShape:
    kind: str = "sphere"  # "sphere" or "box"
    radius: float = 0.5
    half_extents: Vector3 = Vector3(0.5, 0.5, 0.5)


@dataclass
class HitResult:
    hit: bool = False
    actor: str | None = None
    entity: int | None = None
    location: Vector3 = Vector3.zero()
    normal: Vector3 = Vector3.zero()
    distance: float = 0.0


class Physics:
    def __init__(self, gravity: Vector3 = Vector3(0, 0, -9.81)) -> None:
        self.gravity = gravity
        self.bodies: dict[int, RigidBody] = {}
        self.shapes: dict[int, CollisionShape] = {}

    def add_body(self, eid: int, body: RigidBody | None = None,
                 shape: CollisionShape | None = None) -> None:
        self.bodies[eid] = body or RigidBody()
        self.shapes[eid] = shape or CollisionShape()

    def remove_body(self, eid: int) -> None:
        self.bodies.pop(eid, None)
        self.shapes.pop(eid, None)

    def step(self, scene, dt: float) -> None:
        """Integrate transforms for all bodies with a Transform component."""
        for eid, body in list(self.bodies.items()):
            if body.kinematic:
                continue
            tr_data = scene.world.get_component(eid, "Transform")
            if tr_data is None:
                continue
            loc = Vector3.from_iter(tr_data["location"])
            rot = Vector3.from_iter(tr_data["rotation"])
            sca = Vector3.from_iter(tr_data["scale"])
            # apply gravity
            acc = self.gravity * body.gravity_scale
            body.velocity = body.velocity + acc * dt
            # damping
            if body.linear_damping > 0:
                body.velocity = body.velocity * (1.0 - min(1.0, body.linear_damping * dt))
            new_loc = loc + body.velocity * dt
            scene.set_transform(eid, Transform(new_loc, rot, sca))

    # --- queries ---------------------------------------------------------

    def raycast(self, scene, origin: Vector3, direction: Vector3,
                distance: float = 1000.0) -> HitResult:
        dir_n = direction.normalized()
        o = np.array([origin.x, origin.y, origin.z], dtype=float)
        d = np.array([dir_n.x, dir_n.y, dir_n.z], dtype=float)
        best: HitResult = HitResult()
        best.distance = distance
        for eid, shape in self.shapes.items():
            hit, t, normal = self._shape_raycast(o, d, eid, shape, scene)
            if hit and t < best.distance:
                hit_loc = o + d * t
                best = HitResult(
                    hit=True,
                    actor=scene._names.get(eid),
                    entity=eid,
                    location=Vector3(float(hit_loc[0]), float(hit_loc[1]), float(hit_loc[2])),
                    normal=Vector3.from_iter(normal),
                    distance=float(t),
                )
        return best

    def overlaps(self, scene, location: Vector3, shape: CollisionShape) -> list[int]:
        """Return entity ids whose shapes overlap the given shape at location."""
        o = np.array([location.x, location.y, location.z], dtype=float)
        hits = []
        for eid, other in self.shapes.items():
            tr_data = scene.world.get_component(eid, "Transform")
            if tr_data is None:
                continue
            c = np.array([tr_data["location"][0], tr_data["location"][1],
                          tr_data["location"][2]], dtype=float)
            if self._shapes_overlap(o, shape, c, other):
                hits.append(eid)
        return hits

    # --- internals -------------------------------------------------------

    def _shape_raycast(self, o, d, eid, shape, scene) -> tuple[bool, float, np.ndarray]:
        tr_data = scene.world.get_component(eid, "Transform")
        if tr_data is None:
            return False, 0.0, np.zeros(3)
        c = np.array([tr_data["location"][0], tr_data["location"][1],
                      tr_data["location"][2]], dtype=float)
        if shape.kind == "sphere":
            return self._ray_sphere(o, d, c, shape.radius)
        if shape.kind == "box":
            return self._ray_box(o, d, c, shape.half_extents)
        return False, 0.0, np.zeros(3)

    @staticmethod
    def _ray_sphere(o, d, c, radius) -> tuple[bool, float, np.ndarray]:
        oc = o - c
        b = oc.dot(d)
        c_val = oc.dot(oc) - radius * radius
        disc = b * b - c_val
        if disc < 0:
            return False, 0.0, np.zeros(3)
        t = -b - math.sqrt(disc)
        if t < 0:
            t = -b + math.sqrt(disc)
        if t < 0:
            return False, 0.0, np.zeros(3)
        hit = o + d * t
        normal = (hit - c)
        normal = normal / np.linalg.norm(normal)
        return True, float(t), normal

    @staticmethod
    def _ray_box(o, d, c, half) -> tuple[bool, float, np.ndarray]:
        tmin, tmax = -np.inf, np.inf
        normal = np.zeros(3)
        for i in range(3):
            if abs(d[i]) < 1e-9:
                if o[i] < c[i] - half.to_list()[i] or o[i] > c[i] + half.to_list()[i]:
                    return False, 0.0, np.zeros(3)
            else:
                inv = 1.0 / d[i]
                t1 = (c[i] - half.to_list()[i] - o[i]) * inv
                t2 = (c[i] + half.to_list()[i] - o[i]) * inv
                t1, t2 = min(t1, t2), max(t1, t2)
                tmin = max(tmin, t1)
                tmax = min(tmax, t2)
                if tmin > tmax:
                    return False, 0.0, np.zeros(3)
        if tmax < 0 or tmin > tmax:
            return False, 0.0, np.zeros(3)
        t = tmin if tmin >= 0 else tmax
        hit = o + d * t
        # rough face normal
        local = (hit - c) / np.array(half.to_list())
        ax = int(np.argmax(np.abs(local)))
        normal = np.zeros(3)
        normal[ax] = 1.0 if local[ax] > 0 else -1.0
        return True, float(t), normal

    @staticmethod
    def _shapes_overlap(o, shape_a, c, shape_b) -> bool:
        if shape_a.kind == "sphere" and shape_b.kind == "sphere":
            dist = np.linalg.norm(o - c)
            return dist <= (shape_a.radius + shape_b.radius)
        if shape_a.kind == "box" and shape_b.kind == "box":
            a = np.array(shape_a.half_extents.to_list())
            b = np.array(shape_b.half_extents.to_list())
            return bool(np.all(np.abs(o - c) <= (a + b)))
        # sphere-box
        if shape_a.kind == "sphere":
            sphere_c, radius = o, shape_a.radius
            box_c, box_h = c, np.array(shape_b.half_extents.to_list())
        else:
            sphere_c, radius = c, shape_b.radius
            box_c, box_h = o, np.array(shape_a.half_extents.to_list())
        closest = np.clip(sphere_c, box_c - box_h, box_c + box_h)
        return bool(np.linalg.norm(sphere_c - closest) <= radius)
