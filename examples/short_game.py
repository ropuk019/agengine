"""Short headless game: Corridor Escape.

A complete, scripted game built entirely on agengine's agent tool surface.
Player must reach the goal at the end of a corridor while enemies chase.
No renderer, no input — just JSON-lines game state printed each tick, so any
agent terminal can watch or drive it.

Run: python3 examples/short_game.py
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agengine import AgentTools, Scene
from agengine.math import Vector3
from agengine.physics import Physics

GOAL = Vector3(120, 0, 0)
GOAL_RADIUS = 4.0
ENEMY_SPEED = 10.0
PLAYER_SPEED = 8.0
MAX_TICKS = 40


class CorridorEscape:
    def __init__(self) -> None:
        self.scene = Scene("CorridorEscape")
        self.tools = AgentTools(self.scene, Physics())
        self.tick = 0
        self.result = None  # "win" | "lose" | "ongoing"

    def setup(self) -> None:
        self.tools.spawn_actor("Player", location=[0, 0, 0], tag="player")
        self.tools.add_physics_body("Player", shape="sphere", radius=0.7)
        self.tools.spawn_actor("Goal", location=GOAL.to_list(), tag="goal")
        # enemies spread behind the player, chasing down the corridor
        for i, ex in enumerate([-35, -65, -95]):
            name = f"Enemy{i+1}"
            self.tools.spawn_actor(name, location=[ex, 0, 0], tag="enemy")
            self.tools.add_physics_body(name, shape="sphere", radius=0.7)

    def player_move(self) -> None:
        tr = self.tools.get_transform("Player")["transform"]
        loc = Vector3.from_iter(tr["location"])
        to_goal = GOAL - loc
        dist = to_goal.length()
        if dist <= GOAL_RADIUS:
            return
        step = to_goal.normalized() * min(PLAYER_SPEED, dist)
        self.tools.set_transform("Player", location=(loc + step).to_list())

    def enemy_move(self) -> None:
        ptr = self.tools.get_transform("Player")["transform"]
        ploc = Vector3.from_iter(ptr["location"])
        for i in range(1, 4):
            name = f"Enemy{i}"
            etr = self.tools.get_transform(name)["transform"]
            eloc = Vector3.from_iter(etr["location"])
            to_player = ploc - eloc
            d = to_player.length()
            if d == 0:
                continue
            step = to_player.normalized() * min(ENEMY_SPEED, d)
            self.tools.set_transform(name, location=(eloc + step).to_list())

    def check_collisions(self) -> bool:
        ptr = self.tools.get_transform("Player")["transform"]
        ploc = Vector3.from_iter(ptr["location"])
        for i in range(1, 4):
            name = f"Enemy{i}"
            etr = self.tools.get_transform(name)["transform"]
            eloc = Vector3.from_iter(etr["location"])
            if (ploc - eloc).length() < 1.4:
                return True
        return False

    def check_goal(self) -> bool:
        tr = self.tools.get_transform("Player")["transform"]
        loc = Vector3.from_iter(tr["location"])
        return (loc - GOAL).length() <= GOAL_RADIUS

    def tick_once(self) -> dict:
        self.tick += 1
        events = []
        self.player_move()
        if self.check_goal():
            self.result = "win"
            events.append("PLAYER REACHED THE GOAL — WIN")
            return {"tick": self.tick, "events": events, "result": self.result}
        self.enemy_move()
        if self.check_collisions():
            self.result = "lose"
            events.append("ENEMY CAUGHT THE PLAYER — GAME OVER")
            return {"tick": self.tick, "events": events, "result": self.result}
        if self.tick >= MAX_TICKS:
            self.result = "timeout"
            events.append("TIME RUN OUT — DRAW")
        return {"tick": self.tick, "events": events, "result": self.result}

    def state_line(self) -> dict:
        tr = self.tools.get_transform("Player")["transform"]
        return {
            "player": tr["location"],
            "enemies": [
                self.tools.get_transform(f"Enemy{i}")["transform"]["location"]
                for i in range(1, 4)
            ],
        }


def main() -> None:
    game = CorridorEscape()
    game.setup()

    lines = []
    lines.append("# Corridor Escape — headless game demo (agengine)")
    lines.append("")
    lines.append("A complete short game built on agengine's Unreal-style agent tools,")
    lines.append("running fully headless in Termux. Player (scripted) must reach the goal")
    lines.append("at (120, 0, 0) while 3 enemies chase. JSON-lines state printed per tick.")
    lines.append("")
    lines.append("## Setup")
    lines.append(json.dumps(game.tools.world_state(), indent=None))
    lines.append("")

    while game.result is None:
        res = game.tick_once()
        lines.append(f"## Tick {res['tick']}")
        if res["events"]:
            for e in res["events"]:
                lines.append(f"- {e}")
        lines.append("State: " + json.dumps(game.state_line(), indent=None))
        lines.append("")
        if res["result"]:
            game.result = res["result"]

    lines.append("## Result")
    lines.append(f"- **{game.result.upper()}** after {game.tick} ticks")
    lines.append("")
    lines.append("## Final state")
    lines.append(json.dumps(game.tools.world_state(), indent=None))

    print("\n".join(lines))


if __name__ == "__main__":
    main()
