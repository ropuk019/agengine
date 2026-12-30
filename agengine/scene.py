"""Scene: named actors + transforms on top of the ECS world."""

from __future__ import annotations

from typing import Any

from .ecs import World
from .math import Transform, Vector3


class Scene:
    def __init__(self, name: str = "Default") -> None:
        self.name = name
        self.world = World()
        # actor_name -> entity_id
        self._by_name: dict[str, int] = {}
        # tag -> set of entity ids
        self._tags: dict[str, set[int]] = {}
        # entity_id -> actor name
        self._names: dict[int, str] = {}

    # --- actors ---------------------------------------------------------

    def spawn_actor(self, name: str, transform: Transform | None = None) -> int:
        if name in self._by_name:
            raise KeyError(f"Actor '{name}' already exists")
        eid = self.world.spawn()
        self.world.add_component(eid, "Transform", (transform or Transform()).to_dict())
        self._by_name[name] = eid
        self._names[eid] = name
        return eid

    def destroy_actor(self, name_or_id: str | int) -> bool:
        eid = self._resolve(name_or_id)
        if eid is None:
            return False
        name = self._names.pop(eid, None)
        if name:
            self._by_name.pop(name, None)
            for tag in list(self._tags):
                self._tags[tag].discard(eid)
        return self.world.destroy(eid)

    def has_actor(self, name_or_id: str | int) -> bool:
        return self._resolve(name_or_id) is not None

    def get_entity(self, name_or_id: str | int) -> int | None:
        return self._resolve(name_or_id)

    def _resolve(self, name_or_id: str | int) -> int | None:
        if isinstance(name_or_id, int):
            return name_or_id if self.world.has_entity(name_or_id) else None
        return self._by_name.get(name_or_id)

    # --- components ------------------------------------------------------

    def add_component(self, name_or_id: str | int, ctype: str, data: dict[str, Any]) -> None:
        eid = self._require(name_or_id)
        self.world.add_component(eid, ctype, data)

    def get_component(self, name_or_id: str | int, ctype: str) -> dict[str, Any] | None:
        eid = self._resolve(name_or_id)
        if eid is None:
            return None
        return self.world.get_component(eid, ctype)

    def set_transform(self, name_or_id: str | int, transform: Transform | dict) -> None:
        eid = self._require(name_or_id)
        if isinstance(transform, dict):
            transform = Transform.from_dict(transform)
        self.world.add_component(eid, "Transform", transform.to_dict())

    def get_transform(self, name_or_id: str | int) -> Transform | None:
        data = self.get_component(name_or_id, "Transform")
        if data is None:
            return None
        return Transform.from_dict(data)

    # --- tags / queries --------------------------------------------------

    def tag(self, name_or_id: str | int, tag: str) -> None:
        eid = self._require(name_or_id)
        self._tags.setdefault(tag, set()).add(eid)

    def untag(self, name_or_id: str | int, tag: str) -> None:
        eid = self._resolve(name_or_id)
        if eid is None:
            return
        self._tags.get(tag, set()).discard(eid)

    def actors_with_tag(self, tag: str) -> list[int]:
        return sorted(self._tags.get(tag, set()))

    def find_actors(self, name_contains: str = "", tag: str | None = None) -> list[int]:
        result: set[int] | None = None
        if tag is not None:
            result = set(self.actors_with_tag(tag))
        for name, eid in self._by_name.items():
            if name_contains and name_contains not in name:
                continue
            if result is not None and eid not in result:
                continue
            if result is None:
                result = set()
            result.add(eid)
        return sorted(result if result is not None else [])

    def all_actors(self) -> list[dict[str, Any]]:
        out = []
        for name in sorted(self._by_name):
            eid = self._by_name[name]
            tr = self.get_transform(eid)
            out.append({"name": name, "id": eid, "transform": tr.to_dict() if tr else None})
        return out

    def _require(self, name_or_id: str | int) -> int:
        eid = self._resolve(name_or_id)
        if eid is None:
            raise KeyError(f"Actor not found: {name_or_id!r}")
        return eid
