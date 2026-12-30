"""Agent terminal CLI: JSON-lines protocol over stdin/stdout.

Usage:
    python -m agengine              # interactive REPL
    echo '{"tool":"spawn_actor","args":{"name":"Player"}}' | python -m agengine

Each input line is either a JSON tool call {"tool":..., "args":...} or a
bare command (state, actors, tick, help, quit). Results print as one JSON
object per line, so any agent terminal can pipe in and out.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from .agent_tools import AgentTools
from .headless import HeadlessRunner
from .scene import Scene
from .physics import Physics


class AgentCLI:
    def __init__(self) -> None:
        self.runner = HeadlessRunner(Scene(), Physics())

    def handle(self, line: str) -> dict[str, Any]:
        line = line.strip()
        if not line:
            return {"ok": True}
        low = line.lower()
        if low in ("quit", "exit", "q"):
            return {"ok": True, "bye": True}
        if low == "help":
            return {"ok": True, "tools": sorted(_TOOL_NAMES),
                    "hint": 'Send {"tool":"<name>","args":{...}} per line'}
        if low == "state":
            return self.runner.tools.world_state()
        if low == "actors":
            return self.runner.tools.list_actors()
        if low.startswith("tick"):
            parts = low.split()
            n = int(parts[1]) if len(parts) > 1 else 1
            results = [self.runner.tick() for _ in range(n)]
            return {"ok": True, "ticks": n, "last": results[-1] if results else None}

        # JSON tool call
        try:
            call = json.loads(line)
        except json.JSONDecodeError as exc:
            return {"ok": False, "error": f"Invalid JSON: {exc}"}
        if not isinstance(call, dict) or "tool" not in call:
            return {"ok": False, "error": 'Expected {"tool": "...", "args": {}}'}
        tool_name = call["tool"]
        args = call.get("args", {}) or {}
        if not isinstance(args, dict):
            return {"ok": False, "error": '"args" must be an object'}
        fn = getattr(self.runner.tools, tool_name, None)
        if fn is None:
            return {"ok": False, "error": f"Unknown tool: {tool_name}"}
        try:
            return fn(**args)
        except TypeError as exc:
            return {"ok": False, "error": f"Bad arguments for {tool_name}: {exc}"}
        except Exception as exc:  # keep one agent call from killing the session
            return {"ok": False, "error": f"{tool_name} failed: {exc}"}

    def repl(self) -> None:
        print("agengine headless agent terminal. Type 'help' or send JSON tool calls. Ctrl-D to quit.")
        while True:
            try:
                line = input("> ")
            except EOFError:
                print()
                break
            result = self.handle(line)
            if result.pop("bye", False):
                break
            print(json.dumps(result))

    def run_once(self, line: str) -> dict[str, Any]:
        return self.handle(line)


_TOOL_NAMES = [
    "spawn_actor", "destroy_actor", "get_actor", "list_actors", "tag_actor",
    "set_transform", "get_transform",
    "add_component", "get_component",
    "add_physics_body", "apply_impulse", "raycast", "overlap",
    "tick", "world_state",
]
