# settings.py - all the numbers and colours live here.
# easier to balance the game when I don't have to hunt through every file

import pygame

# ---------------- Window and grid ----------------
CELL_SIZE = 20
GRID_WIDTH = 30         # columns
GRID_HEIGHT = 28        # rows
HUD_HEIGHT = 84         # top bar (the last line of it is for messages)
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE                   # 600
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE + HUD_HEIGHT    # 644

# ---------------- Colours (Red, Green, Blue) ----------------
# dark background, but everything you need to see is bright so it stands out
BACKGROUND = (10, 10, 18)
HUD_BACKGROUND = (16, 16, 28)
PANEL = (20, 20, 34)
FLOOR_1 = (16, 16, 26)
FLOOR_2 = (22, 22, 36)
WALL_1 = (120, 40, 160)          # purple walls
WALL_2 = (100, 30, 135)
GOLD_TRIM = (255, 205, 70)       # bright yellow for borders and titles
TEXT = (245, 245, 255)
MUTED = (140, 190, 255)          # light blue for the small labels
BAR_BACK = (45, 45, 70)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WARNING_RED = (255, 70, 90)
EASY_GREEN = (80, 230, 120)

SNAKE_OUTLINE = (10, 60, 30)
SNAKE_BODY = (70, 230, 110)
SNAKE_HEAD = (170, 255, 120)
SNAKE_PATTERN = (20, 120, 60)
SNAKE_FROZEN = (110, 220, 255)   # while ice is active
SNAKE_GHOST = (200, 200, 230)    # while ghost mode is active
SNAKE_GLOW = (120, 255, 170)     # while boosting

APPLE_RED = (255, 60, 70)
GOLDEN = (255, 215, 0)
POISON_PURPLE = (190, 90, 255)
ICE_BLUE = (120, 230, 255)
LEAF = (80, 220, 90)
ROCK = (255, 140, 60)            # orange spiky rocks = danger
ROCK_DARK = (150, 60, 20)
ENERGY_COLOR = (60, 230, 255)

# ---------------- Game rules ----------------
START_LIVES = 3
COMBO_TIME = 3000          # ms allowed between two foods to keep a combo
MAX_MULTIPLIER = 3

MAX_SACRIFICES = 2         # X can be used twice per game
SACRIFICE_MIN_LENGTH = 6
SACRIFICE_SEGMENTS = 3     # cut tail segments turn into rocks
SACRIFICE_POINTS = 20
GHOST_TIME = 2000          # pass through your own body for 2 s
ROCK_WARNING = 1000        # a new rock is only an outline for 1 s
ROCK_LIFETIME = 15000      # then it crumbles after 15 s

SHRINK_EVERY = 5           # walls close in every 5 foods...
SHRINK_SECONDS = 30        # ...or every 30 seconds, whichever comes first
MAX_SHRINKS = 5
SHRINK_WARNING = 3000      # the closing ring flashes for 3 s

# ---------------- Energy and speed ----------------
MAX_ENERGY = 100
BOOST_DRAIN = 2            # energy used per move while boosting
ENERGY_PER_FOOD = 25       # the only way to get energy back is to eat
BOOST_SPEED_BONUS = 5
ICE_SPEED_PENALTY = 4
ICE_DURATION = 5000
MIN_SPEED = 4


# ---------------- turning a grid square into pixels ----------------
def cell_centre(position):
    x, y = position
    return (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2 + HUD_HEIGHT)


def cell_rect(position):
    x, y = position
    return pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT, CELL_SIZE, CELL_SIZE)
