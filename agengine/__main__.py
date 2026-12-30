"""Entry point: python -m agengine [--repl|--demo|--eval]"""

from __future__ import annotations

import argparse
import json

from .agent_tools import AgentTools
from .cli import AgentCLI
from .physics import Physics
from .scene import Scene


def demo() -> None:
    """A short agent-driven session showing UE-style tools in action."""
    scene = Scene("Demo")
    tools = AgentTools(scene, Physics())

    calls = [
        ("spawn_actor", {"name": "Player", "location": [0, 0, 50], "tag": "player"}),
        ("spawn_actor", {"name": "Enemy1", "location": [100, 0, 50], "tag": "enemy"}),
        ("spawn_actor", {"name": "Enemy2", "location": [200, 0, 50], "tag": "enemy"}),
        ("add_physics_body", {"name_or_id": "Player", "shape": "sphere", "radius": 0.6}),
        ("apply_impulse", {"name_or_id": "Player", "impulse": [10, 0, 0]}),
        ("tick", {}),
        ("raycast", {"origin": [0, 0, 50], "direction": [1, 0, 0], "distance": 200}),
        ("world_state", {}),
    ]
    for tool, args in calls:
        print(f"> {tool} {args}")
        print(json.dumps(getattr(tools, tool)(**args)))


def eval_run() -> int:
    scene = Scene("Test")
    tools = AgentTools(scene, Physics())

    # spawn + transform round trip
    r = tools.spawn_actor("Cube", location=[1, 2, 3])
    assert r["ok"], r
    assert r["transform"]["location"] == [1.0, 2.0, 3.0]

    r = tools.set_transform("Cube", location=[9, 9, 9])
    assert r["ok"], r
    g = tools.get_transform("Cube")
    assert g["ok"] and g["transform"]["location"] == [9.0, 9.0, 9.0]

    # destroy removes actor & physics body
    tools.add_physics_body("Cube")
    r = tools.destroy_actor("Cube")
    assert r["ok"], r
    assert tools.get_actor("Cube")["ok"] is False

    # raycast hits a placed actor
    tools.spawn_actor("Target", location=[50, 0, 0])
    tools.add_physics_body("Target")
    hit = tools.raycast(origin=[0, 0, 0], direction=[1, 0, 0], distance=100)
    assert hit["ok"] and hit["hit"] and hit["actor"] == "Target", hit

    # tag query
    tools.tag_actor("Target", "boss")
    listed = tools.list_actors(tag="boss")
    assert any(a["name"] == "Target" for a in listed["actors"]), listed

    # tick advances simulation
    tools.spawn_actor("Falling", location=[0, 0, 10])
    tools.add_physics_body("Falling")
    before = tools.get_transform("Falling")["transform"]["location"][2]
    tools.tick(dt=0.1)
    after = tools.get_transform("Falling")["transform"]["location"][2]
    assert after < before, (before, after)

    print("eval: all checks passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agengine",
                                     description="Headless agent-friendly game engine")
    parser.add_argument("--repl", action="store_true", help="interactive agent terminal (default)")
    parser.add_argument("--demo", action="store_true", help="run a short agent-driven demo")
    parser.add_argument("--eval", action="store_true", help="run a self-check and exit")
    args = parser.parse_args(argv)

    if args.eval:
        return eval_run()
    if args.demo:
        demo()
        return 0
    AgentCLI().repl()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
