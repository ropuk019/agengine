"""agengine — headless, agent-friendly game engine core.

A tiny, dependency-light (numpy only) headless engine that exposes Unreal-style
actor/component tools to AI agents over a JSON-line CLI. Runs in Termux and any
agent terminal. Honest scope: this is a lightweight orchestration core, not a
AAA renderer — "AAA-grade" comes from agents authoring content through it, not
from the engine itself being Unreal.
"""

from .scene import Scene
from .agent_tools import AgentTools
from .headless import HeadlessRunner

__all__ = ["Scene", "AgentTools", "HeadlessRunner"]
__version__ = "0.1.0"
