"""Headless engine runner: fixed-timestep simulation loop with no renderer."""

from __future__ import annotations

import signal
import sys
import time
from typing import Callable

from .agent_tools import AgentTools
from .physics import Physics
from .scene import Scene


class HeadlessRunner:
    def __init__(self, scene: Scene | None = None,
                 physics: Physics | None = None,
                 target_fps: float = 60.0) -> None:
        self.scene = scene or Scene()
        self.physics = physics or Physics()
        self.tools = AgentTools(self.scene, self.physics)
        self.target_fps = max(1.0, target_fps)
        self.dt = 1.0 / self.target_fps
        self._running = False
        self._on_tick: Callable[[float], None] | None = None

    def set_on_tick(self, cb: Callable[[float], None]) -> None:
        self._on_tick = cb

    def run_forever(self) -> None:
        """Block on the simulation loop until interrupted (Ctrl-C)."""
        self._running = True
        stop = {"flag": False}

        def handler(signum, frame):
            stop["flag"] = True

        signal.signal(signal.SIGINT, handler)
        signal.signal(signal.SIGTERM, handler)

        next_time = time.perf_counter()
        try:
            while self._running and not stop["flag"]:
                now = time.perf_counter()
                if now < next_time:
                    time.sleep(next_time - now)
                self.tick()
                next_time += self.dt
                # catch up if we fell behind badly
                if next_time < now:
                    next_time = now + self.dt
        finally:
            signal.signal(signal.SIGINT, signal.SIG_DFL)
            signal.signal(signal.SIGTERM, signal.SIG_DFL)

    def tick(self) -> dict:
        self.physics.step(self.scene, self.dt)
        if self._on_tick:
            self._on_tick(self.dt)
        return {"ok": True, "dt": self.dt, "actors": len(self.scene.all_actors())}

    def stop(self) -> None:
        self._running = False
