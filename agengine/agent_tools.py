"""Unreal-style tools exposed to AI agents.

Every tool takes plain JSON-serializable arguments and returns a plain
JSON-serializable result dict. An agent terminal (or any LLM function-calling
host) can drive the whole engine through these calls alone.
"""

from __future__ import annotations

from typing import Any

from .math import Transform, Vector3
from .physics import CollisionShape, HitResult, Physics, RigidBody
from .scene import Scene


class AgentTools:
    def __init__(self, scene: Scene, physics: Physics | None = None) -> None:
        self.scene = scene
        self.physics = physics or Physics()

    # ---- actor lifecycle ------------------------------------------------

    def spawn_actor(self, name: str,
                    location: list[float] | None = None,
                    rotation: list[float] | None = None,
                    scale: list[float] | None = None,
                    tag: str | None = None) -> dict[str, Any]:
        """Spawn a new named actor. Returns {ok, id, name, transform}."""
        try:
            tr = Transform(
                location=Vector3.from_iter(location or (0, 0, 0)),
                rotation=Vector3.from_iter(rotation or (0, 0, 0)),
                scale=Vector3.from_iter(scale or (1, 1, 1)),
            )
            eid = self.scene.spawn_actor(name, tr)
            if tag:
                self.scene.tag(eid, tag)
            return {"ok": True, "id": eid, "name": name, "transform": tr.to_dict()}
        except KeyError as exc:
            return {"ok": False, "error": str(exc)}

    def destroy_actor(self, name_or_id: str | int) -> dict[str, Any]:
        eid = self.scene.get_entity(name_or_id)
        ok = self.scene.destroy_actor(name_or_id)
        if ok and eid is not None:
            self.physics.remove_body(eid)
        return {"ok": ok}

    def get_actor(self, name_or_id: str | int) -> dict[str, Any]:
        eid = self.scene.get_entity(name_or_id)
        if eid is None:
            return {"ok": False, "error": f"Actor not found: {name_or_id!r}"}
        tr = self.scene.get_transform(eid)
        return {
            "ok": True,
            "id": eid,
            "name": self.scene._names.get(eid),
            "transform": tr.to_dict() if tr else None,
        }

    def list_actors(self, name_contains: str = "", tag: str | None = None
                    ) -> dict[str, Any]:
        ids = self.scene.find_actors(name_contains, tag)
        return {"ok": True,
                "actors": [self.get_actor(i) for i in ids]}

    def tag_actor(self, name_or_id: str | int, tag: str) -> dict[str, Any]:
        try:
            self.scene.tag(name_or_id, tag)
            return {"ok": True}
        except KeyError as exc:
            return {"ok": False, "error": str(exc)}

    # ---- transform ------------------------------------------------------

    def set_transform(self, name_or_id: str | int,
                      location: list[float] | None = None,
                      rotation: list[float] | None = None,
                      scale: list[float] | None = None) -> dict[str, Any]:
        try:
            eid = self.scene._require(name_or_id)
            cur = self.scene.get_transform(eid) or Transform()
            new = Transform(
                location=Vector3.from_iter(location or cur.location.to_list()),
                rotation=Vector3.from_iter(rotation or cur.rotation.to_list()),
                scale=Vector3.from_iter(scale or cur.scale.to_list()),
            )
            self.scene.set_transform(eid, new)
            return {"ok": True, "id": eid, "transform": new.to_dict()}
        except KeyError as exc:
            return {"ok": False, "error": str(exc)}

    def get_transform(self, name_or_id: str | int) -> dict[str, Any]:
        tr = self.scene.get_transform(name_or_id)
        if tr is None:
            return {"ok": False, "error": f"Actor not found: {name_or_id!r}"}
        return {"ok": True, "transform": tr.to_dict()}

    # ---- components -----------------------------------------------------

    def add_component(self, name_or_id: str | int, ctype: str,
                      properties: dict[str, Any] | None = None
                      ) -> dict[str, Any]:
        try:
            self.scene.add_component(name_or_id, ctype, properties or {})
            return {"ok": True}
        except KeyError as exc:
            return {"ok": False, "error": str(exc)}

    def get_component(self, name_or_id: str | int, ctype: str
                      ) -> dict[str, Any]:
        data = self.scene.get_component(name_or_id, ctype)
        if data is None:
            return {"ok": False, "error": f"No {ctype} on {name_or_id!r}"}
        return {"ok": True, "component": ctype, "data": data}

    # ---- physics --------------------------------------------------------

    def add_physics_body(self, name_or_id: str | int,
                         mass: float = 1.0, gravity_scale: float = 1.0,
                         kinematic: bool = False,
                         shape: str = "sphere", radius: float = 0.5,
                         half_extents: list[float] | None = None
                         ) -> dict[str, Any]:
        try:
            eid = self.scene._require(name_or_id)
        except KeyError as exc:
            return {"ok": False, "error": str(exc)}
        if shape == "box":
            col_shape = CollisionShape(kind="box",
                                       half_extents=Vector3.from_iter(half_extents or (0.5, 0.5, 0.5)))
        else:
            col_shape = CollisionShape(kind="sphere", radius=radius)
        body = RigidBody(mass=mass, gravity_scale=gravity_scale, kinematic=kinematic)
        self.physics.add_body(eid, body, col_shape)
        return {"ok": True, "id": eid, "shape": shape}

    def apply_impulse(self, name_or_id: str | int, impulse: list[float]) -> dict[str, Any]:
        eid = self.scene.get_entity(name_or_id)
        if eid is None:
            return {"ok": False, "error": f"Actor not found: {name_or_id!r}"}
        body = self.physics.bodies.get(eid)
        if body is None:
            return {"ok": False, "error": "No physics body on actor"}
        body.velocity = body.velocity + Vector3.from_iter(impulse) / body.mass
        return {"ok": True, "id": eid}

    def raycast(self, origin: list[float], direction: list[float],
                distance: float = 1000.0) -> dict[str, Any]:
        hit = self.physics.raycast(self.scene,
                                   Vector3.from_iter(origin),
                                   Vector3.from_iter(direction),
                                   distance)
        return {
            "ok": True,
            "hit": hit.hit,
            "actor": hit.actor,
            "entity": hit.entity,
            "location": hit.location.to_list(),
            "normal": hit.normal.to_list(),
            "distance": hit.distance,
        }

    def overlap(self, location: list[float], shape: str = "sphere",
                radius: float = 0.5,
                half_extents: list[float] | None = None
                ) -> dict[str, Any]:
        col = CollisionShape(kind=shape, radius=radius,
                             half_extents=Vector3.from_iter(half_extents or (0.5, 0.5, 0.5)))
        ids = self.physics.overlaps(self.scene, Vector3.from_iter(location), col)
        return {"ok": True, "entities": ids,
                "actors": [self.scene._names.get(i) for i in ids]}

    # ---- simulation -----------------------------------------------------

    def tick(self, dt: float = 1 / 60) -> dict[str, Any]:
        """Advance the physics simulation one step."""
        self.physics.step(self.scene, dt)
        return {"ok": True, "dt": dt, "actors": len(self.scene.all_actors())}

    def world_state(self) -> dict[str, Any]:
        return {
            "ok": True,
            "scene": self.scene.name,
            "actors": self.scene.all_actors(),
            "physics_bodies": list(self.physics.bodies.keys()),
        }
