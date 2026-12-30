# agengine Demo — Corridor Escape

A complete short game built entirely on **[agengine](../README.md)**, the
headless, agent-friendly game engine core. It runs in Termux on Android and in
any agent terminal — no GPU, no renderer, just Unreal-style actor/component
tools exposed as JSON-in / JSON-out calls that AI agents can drive.

## The game: Corridor Escape

**Goal:** Reach the goal at `(120, 0, 0)` before the chasing enemies catch you.

- **Player** (scripted, stands in for an AI agent): moves toward the goal at
  `8 units/tick`.
- **3 Enemies**: spawn behind the player at `(-35, 0, 0)`, `(-65, 0, 0)`,
  `(-95, 0, 0)` and chase the player at `10 units/tick` — faster than the
  player, so the win is a close race.
- **Win**: player reaches the goal radius.
- **Lose**: any enemy reaches within `1.4 units` of the player.
- **Timeout**: 40 ticks.

Every tick prints the full JSON game state, so an agent terminal can watch,
record, or even take over the player's decisions via the engine's tool surface.

## Engine tools the game uses

| Call | Purpose in the game |
|------|---------------------|
| `spawn_actor` | Player, Goal, 3 Enemies |
| `add_physics_body` | Sphere colliders on player & enemies |
| `set_transform` | Move player & enemies each tick |
| `get_transform` | Read positions for collision / goal checks |
| `tick` / `world_state` | Advance sim, dump full state |

Collision and goal checks are plain distance math in the game loop; the engine
handles the scene, transforms, and state. An LLM agent can swap in for the
scripted player by calling `set_transform("Player", …)` each tick based on
`world_state()`.

## How to run

```bash
# self-check (engine)
python3 -m agengine --eval

# run the short game headless
python3 examples/short_game.py

# pipe the game into any agent terminal / capture it
python3 examples/short_game.py | tee docs/demo.md
```

## Recorded demo session

The transcript below is the actual output of `python3 examples/short_game.py`
(run on this Android/Termux machine, Python 3.14 + numpy only).

> See [`docs/demo.md`](docs/demo.md) for the full captured session.

## Result

**WIN — player reached the goal at tick 15**, with Enemy1 at `(105, 0, 0)`
just 15 units behind and closing. A close, agent-driven race decided entirely
through the engine's JSON tool surface.

## Extending it

- Replace the scripted `player_move()` with an LLM function-calling loop that
  reads `world_state()` and calls `set_transform("Player", …)`.
- Add `raycast()` for line-of-sight, `overlap()` for area triggers, `tag_actor`
  for factions, and `apply_impulse()` for knockback.
- Render each tick's state to a text/ASCII map or forward it to any viewer.

---

Built with agengine — a lightweight headless engine for AI agents to access
Unreal-style tools in any terminal, including phone Termux.
