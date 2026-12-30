# Corridor Escape — headless game demo (agengine)

A complete short game built on agengine's Unreal-style agent tools,
running fully headless in Termux. Player (scripted) must reach the goal
at (120, 0, 0) while 3 enemies chase. JSON-lines state printed per tick.

## Setup
{"ok": true, "scene": "CorridorEscape", "actors": [{"name": "Enemy1", "id": 3, "transform": {"location": [-35.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Enemy2", "id": 4, "transform": {"location": [-65.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Enemy3", "id": 5, "transform": {"location": [-95.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Goal", "id": 2, "transform": {"location": [120.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Player", "id": 1, "transform": {"location": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}], "physics_bodies": [1, 3, 4, 5]}

## Tick 1
State: {"player": [8.0, 0.0, 0.0], "enemies": [[-25.0, 0.0, 0.0], [-55.0, 0.0, 0.0], [-85.0, 0.0, 0.0]]}

## Tick 2
State: {"player": [16.0, 0.0, 0.0], "enemies": [[-15.0, 0.0, 0.0], [-45.0, 0.0, 0.0], [-75.0, 0.0, 0.0]]}

## Tick 3
State: {"player": [24.0, 0.0, 0.0], "enemies": [[-5.0, 0.0, 0.0], [-35.0, 0.0, 0.0], [-65.0, 0.0, 0.0]]}

## Tick 4
State: {"player": [32.0, 0.0, 0.0], "enemies": [[5.0, 0.0, 0.0], [-25.0, 0.0, 0.0], [-55.0, 0.0, 0.0]]}

## Tick 5
State: {"player": [40.0, 0.0, 0.0], "enemies": [[15.0, 0.0, 0.0], [-15.0, 0.0, 0.0], [-45.0, 0.0, 0.0]]}

## Tick 6
State: {"player": [48.0, 0.0, 0.0], "enemies": [[25.0, 0.0, 0.0], [-5.0, 0.0, 0.0], [-35.0, 0.0, 0.0]]}

## Tick 7
State: {"player": [56.0, 0.0, 0.0], "enemies": [[35.0, 0.0, 0.0], [5.0, 0.0, 0.0], [-25.0, 0.0, 0.0]]}

## Tick 8
State: {"player": [64.0, 0.0, 0.0], "enemies": [[45.0, 0.0, 0.0], [15.0, 0.0, 0.0], [-15.0, 0.0, 0.0]]}

## Tick 9
State: {"player": [72.0, 0.0, 0.0], "enemies": [[55.0, 0.0, 0.0], [25.0, 0.0, 0.0], [-5.0, 0.0, 0.0]]}

## Tick 10
State: {"player": [80.0, 0.0, 0.0], "enemies": [[65.0, 0.0, 0.0], [35.0, 0.0, 0.0], [5.0, 0.0, 0.0]]}

## Tick 11
State: {"player": [88.0, 0.0, 0.0], "enemies": [[75.0, 0.0, 0.0], [45.0, 0.0, 0.0], [15.0, 0.0, 0.0]]}

## Tick 12
State: {"player": [96.0, 0.0, 0.0], "enemies": [[85.0, 0.0, 0.0], [55.0, 0.0, 0.0], [25.0, 0.0, 0.0]]}

## Tick 13
State: {"player": [104.0, 0.0, 0.0], "enemies": [[95.0, 0.0, 0.0], [65.0, 0.0, 0.0], [35.0, 0.0, 0.0]]}

## Tick 14
State: {"player": [112.0, 0.0, 0.0], "enemies": [[105.0, 0.0, 0.0], [75.0, 0.0, 0.0], [45.0, 0.0, 0.0]]}

## Tick 15
- PLAYER REACHED THE GOAL — WIN
State: {"player": [120.0, 0.0, 0.0], "enemies": [[105.0, 0.0, 0.0], [75.0, 0.0, 0.0], [45.0, 0.0, 0.0]]}

## Result
- **WIN** after 15 ticks

## Final state
{"ok": true, "scene": "CorridorEscape", "actors": [{"name": "Enemy1", "id": 3, "transform": {"location": [105.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Enemy2", "id": 4, "transform": {"location": [75.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Enemy3", "id": 5, "transform": {"location": [45.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Goal", "id": 2, "transform": {"location": [120.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}, {"name": "Player", "id": 1, "transform": {"location": [120.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}], "physics_bodies": [1, 3, 4, 5]}
