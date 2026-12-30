# agengine — headless, agent-friendly game engine core

A tiny, dependency-light (numpy only) headless engine that exposes Unreal-style
actor/component tools to AI agents over a JSON-line CLI. Runs in Termux on
Android and in any agent terminal.

## Honest scope

This is a **lightweight orchestration core**, not a AAA renderer. There is no
GPU pipeline, no navigation mesh, no Chaos/PhysX. "AAA-grade" games come from
agents authoring worlds through it (spawning actors, physics, raycasts,
gameplay loops), not from the engine itself being Unreal. Think of it as a
headless Unreal *tool surface* in ~700 lines of Python.

## What it gives agents

Every tool is JSON-in / JSON-out:

- `spawn_actor`, `destroy_actor`, `get_actor`, `list_actors`, `tag_actor`
- `set_transform`, `get_transform`
- `add_component`, `get_component`
- `add_physics_body`, `apply_impulse`
- `raycast`, `overlap`
- `tick`, `world_state`

An LLM (or any function-calling host) can call these to build and simulate a
game world without rendering.

## Install (Termux)

```bash
pkg install python numpy
# agengine has no other dependencies
```

## Run

Interactive agent terminal:
```bash
python -m agengine
```
Then paste JSON tool calls, one per line:
```
{"tool":"spawn_actor","args":{"name":"Player","location":[0,0,50],"tag":"player"}}
{"tool":"add_physics_body","args":{"name_or_id":"Player","shape":"sphere","radius":0.6}}
{"tool":"apply_impulse","args":{"name_or_id":"Player","impulse":[10,0,0]}}
{"tool":"tick","args":{}}
{"tool":"world_state","args":{}}
```

Bare commands: `state`, `actors`, `tick [N]`, `help`, `quit`.

Self-check:
```bash
python -m agengine --eval
```

Short demo:
```bash
python -m agengine --demo
```

Agent-driven example (no LLM, shows the loop):
```bash
python examples/agent_demo.py
```

## Piping into an agent terminal

`agengine` speaks JSON-lines on stdin/stdout, so any agent shell can drive it:

```bash
while read -r line; do echo "$line" | python -m agengine; done
```

## Files

- `agengine/math.py` — Vector3/Transform
- `agengine/ecs.py` — entity/component store
- `agengine/scene.py` — named actors, tags, queries
- `agengine/physics.py` — AABB/sphere overlap, raycast, Euler integration
- `agengine/agent_tools.py` — the Unreal-style agent tool surface
- `agengine/headless.py` — fixed-timestep headless loop
- `agengine/cli.py` — JSON-lines agent terminal
- `examples/agent_demo.py` — agent-like loop driving the engine
- `examples/short_game.py` — complete short headless game (Corridor Escape)
- `DEMO.md` — full demo writeup + recorded session
- `docs/demo.md` — captured game session

## Short game / demo

A complete playable short game built entirely on the agent tool surface:
`examples/short_game.py` (Corridor Escape — reach the goal before enemies catch
you). Full writeup + recorded session in `DEMO.md` and `docs/demo.md`.

```bash
python3 examples/short_game.py
```


## Shortcut / limit

`shortcut: single-threaded fixed-timestep CPU physics with sphere/AABB shapes only; upgrade when you need rigid-body constraints, convex hulls, or a GPU renderer.`
