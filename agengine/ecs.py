"""Minimal Entity Component System.

Entities are integer IDs. Components are plain dicts keyed by component type
name, stored per-type for cache-friendly iteration. No inheritance, no
archetypes — just enough to attach data/behaviour to actors.
"""

from __future__ import annotations

from typing import Any


class World:
    def __init__(self) -> None:
        self._next_id = 1
        self._entities: set[int] = set()
        # component_type_name -> {entity_id: component_dict}
        self._components: dict[str, dict[int, dict[str, Any]]] = {}

    def spawn(self) -> int:
        eid = self._next_id
        self._next_id += 1
        self._entities.add(eid)
        return eid

    def destroy(self, eid: int) -> bool:
        if eid not in self._entities:
            return False
        self._entities.discard(eid)
        for store in self._components.values():
            store.pop(eid, None)
        return True

    def has_entity(self, eid: int) -> bool:
        return eid in self._entities

    def add_component(self, eid: int, ctype: str, data: dict[str, Any]) -> None:
        if eid not in self._entities:
            raise KeyError(f"Entity {eid} does not exist")
        store = self._components.setdefault(ctype, {})
        store[eid] = dict(data)

    def get_component(self, eid: int, ctype: str) -> dict[str, Any] | None:
        return self._components.get(ctype, {}).get(eid)

    def remove_component(self, eid: int, ctype: str) -> bool:
        store = self._components.get(ctype)
        if store is None:
            return False
        return store.pop(eid, None) is not None

    def entities_with(self, *ctypes: str) -> list[int]:
        if not ctypes:
            return sorted(self._entities)
        smallest = min(ctypes, key=lambda c: len(self._components.get(c, {})))
        candidates = set(self._components.get(smallest, {}))
        for c in ctypes:
            candidates &= set(self._components.get(c, {}))
        candidates &= self._entities
        return sorted(candidates)

    def all_entities(self) -> list[int]:
        return sorted(self._entities)

    def component_count(self) -> int:
        return sum(len(s) for s in self._components.values())
