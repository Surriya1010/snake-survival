# hisss! – A Snake Survival Game

A snake game I made with Python, Pygame and OOP.
Eat food, grow, survive... but the walls keep closing in, so sometimes
you have to cut off your own tail to get out of trouble.

## How to run

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux / Mac:  source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Controls

| Key | What it does |
|---|---|
| Arrows / WASD | Move (hold two at once to go diagonal) |
| SHIFT (hold) | Boost – uses energy, eat food to get it back |
| X | Cut 3 tail pieces: they turn into rocks and you can pass through yourself for 2 s (-20 points, 2 uses, need 6+ pieces) |
| SPACE | Pause |
| F11 | Full screen |
| ESC | Menu / quit |
| R / M | After game over: play again / menu |

## Rules

- There are always **two foods**: a safe red apple and a gamble (gold, poison or ice).

| Food | Effect |
|---|---|
| Red apple | +10 points, +1 piece |
| Golden apple | +30 points, +3 pieces |
| Poison apple | -20 points, -2 pieces, combo lost |
| Ice | +5 points, slower for 5 s |

- Every food gives back 25 energy. Energy doesn't refill on its own.
- Eat again within 3 seconds for a combo (up to x3 points).
- The walls close in every **5 foods or 30 seconds** (max 5 times). The clock at the top counts down to it.
- Hitting a wall, a rock or yourself costs one of your 3 lives.
- Rocks made from your tail show as an outline for 1 second, then crumble after 15 seconds.

## Files

| File | What's in it |
|---|---|
| main.py | starts the game |
| game.py | `Game` – the main loop, owns all the other objects |
| snake.py | `Snake` – moving, growing, shrinking, drawing |
| food.py | `Food` + `NormalFood`, `GoldenFood`, `PoisonFood`, `IceFood` (inheritance / polymorphism) |
| arena.py | `Arena` – floor and the closing walls |
| obstacle.py | `Obstacle` – rocks |
| powerup.py | `PowerUp` – energy, boost, ice, ghost |
| scoreboard.py | `ScoreBoard` – score, combo, high score saved in JSON |
| display.py | `GameDisplay` – menu, top bar, pause and game over screens |
| gametime.py | a clock that stops when you pause |
| settings.py | all the numbers and colours |
| sounds/ | 4 small sound effects |
