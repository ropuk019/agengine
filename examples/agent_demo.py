"""Example: an AI-agent-like loop driving agengine through its tool interface.

This is not an LLM itself — it's a stand-in agent that decides which engine
tools to call. Swap the decision function for an LLM function-calling loop
and you have an agent authoring a game world in real time.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agengine import AgentTools, Scene
from agengine.physics import Physics


class Agent:
    """Tiny stand-in agent: spawns actors, gives one a body, then raycasts it."""

    def __init__(self) -> None:
        self.gave_body: set[str] = set()

    def decide(self, state: dict) -> dict | None:
        actors = {a["name"]: a for a in state.get("actors", [])}
        if "Player" not in actors:
            return {"tool": "spawn_actor",
                    "args": {"name": "Player", "location": [0, 0, 60], "tag": "player"}}
        if "Enemy" not in actors:
            return {"tool": "spawn_actor",
                    "args": {"name": "Enemy", "location": [120, 0, 60], "tag": "enemy"}}
        if "Target" not in actors:
            return {"tool": "spawn_actor",
                    "args": {"name": "Target", "location": [250, 0, 60], "tag": "target"}}
        if "Target" not in self.gave_body:
            target = actors["Target"]
            self.gave_body.add("Target")
            return {"tool": "add_physics_body",
                    "args": {"name_or_id": target["id"], "shape": "sphere", "radius": 0.6}}
        # Raycast from player toward the target (now a collider)
        return {"tool": "raycast",
                "args": {"origin": [0, 0, 60], "direction": [1, 0, 0], "distance": 400}}


def main() -> None:
    scene = Scene("AgentDemo")
    tools = AgentTools(scene, Physics())
    agent = Agent()

    print("=== agengine agent demo ===")
    for step in range(7):
        state = tools.world_state()
        call = agent.decide(state)
        if call is None:
            break
        result = getattr(tools, call["tool"])(**call["args"])
        print(f"\nstep {step + 1}: {call['tool']} {call['args']}")
        print(json.dumps(result, indent=None))

    print("\nFinal world:")
    print(json.dumps(tools.world_state(), indent=None))


if __name__ == "__main__":
    main()
