# settings.py
# All the fixed numbers of the game are kept in one place,
# so they are easy to find and change while testing.

# ---------------- Window and grid ----------------
CELL_SIZE = 20          # size of one square in pixels
GRID_WIDTH = 30         # number of columns
GRID_HEIGHT = 28        # number of rows
HUD_HEIGHT = 60         # space at the top for score, lives and energy

WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE                   # 600
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE + HUD_HEIGHT    # 620

# ---------------- Colours (Red, Green, Blue) ----------------
BACKGROUND = (25, 25, 25)
HUD_BACKGROUND = (40, 40, 40)
WHITE = (255, 255, 255)
GREY = (150, 150, 150)

SNAKE_HEAD_COLOR = (90, 230, 110)
SNAKE_BODY_COLOR = (40, 170, 70)
SNAKE_FROZEN_COLOR = (150, 210, 255)   # body colour while ice is active

RED = (220, 50, 50)          # normal apple
GOLD = (255, 200, 0)         # golden apple
PURPLE = (160, 70, 210)      # poison apple
ICE_BLUE = (100, 200, 255)   # ice food

OBSTACLE_COLOR = (110, 110, 120)
ENERGY_COLOR = (255, 170, 0)

# ---------------- Game rules ----------------
START_LIVES = 3

COMBO_TIME = 3000          # milliseconds allowed between two foods to keep a combo
MAX_MULTIPLIER = 3         # the score multiplier cannot go higher than x3

MAX_SACRIFICES = 2         # tail sacrifice can be used twice per game
SACRIFICE_MIN_LENGTH = 8   # snake must have at least 8 segments
SACRIFICE_SEGMENTS = 5     # segments removed by a sacrifice
SACRIFICE_POINTS = 20      # points removed by a sacrifice

# ---------------- Energy and speed ----------------
MAX_ENERGY = 100
BOOST_DRAIN = 2            # energy used per move while boosting
ENERGY_REGEN = 1           # energy gained per move while not boosting
BOOST_SPEED_BONUS = 5      # extra moves per second while boosting
ICE_SPEED_PENALTY = 4      # fewer moves per second while frozen
ICE_DURATION = 5000        # ice lasts 5 seconds
MIN_SPEED = 4              # the snake can never be slower than this
