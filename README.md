# Snake Survival – Risk & Reward Edition

A Snake game made with Python, Pygame and Object-Oriented Programming.
Collect food, grow the snake and earn points while avoiding hazards.
Sometimes surviving means making a trade-off, like sacrificing part of your tail.

## How to run

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux / Mac:  source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Controls

| Key | Action |
|---|---|
| Arrows / WASD | Move |
| SHIFT (hold) | Boost (uses energy) |
| X | Sacrifice 5 tail segments: -20 points, energy refilled (needs 8+ segments, 2 uses) |
| SPACE | Pause |
| F11 | Full screen |
| ESC | Menu / quit |
| R / M | After game over: play again / menu |

## Food

| Food | Effect |
|---|---|
| Red apple | +10 points, +1 segment |
| Golden apple | +30 points, +1 segment |
| Poison apple | -20 points, -2 segments, breaks the combo |
| Ice food | +5 points, slows the snake for 5 seconds |

Hitting a wall, a rock or your own body costs one of your 3 lives.
Eating food within 3 seconds of the last one builds a combo (up to x3 points).

## Classes

| Class | File | Job |
|---|---|---|
| Game | game.py | Main controller, uses all the other objects |
| Snake | snake.py | Movement, growing, shrinking, collisions |
| Food, NormalFood, GoldenFood, PoisonFood, IceFood | food.py | Food types (inheritance + polymorphism) |
| ScoreBoard | scoreboard.py | Score, combo, statistics, high score saved in JSON |
| Obstacle | obstacle.py | Rock placement |
| PowerUp | powerup.py | Boost energy and ice effect |
| GameDisplay | display.py | Menu, top bar, pause and game over screens |

All game numbers (speeds, points, timers) are in `settings.py`.
