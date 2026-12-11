# gametime.py - my own clock for the game.
# pygame's clock keeps running when you pause, which messed up the ice/ghost timers.
# this one only counts while the snake is actually moving, so pausing is fair.

current = 0       # milliseconds played so far
wall_current = 0  # the walls' clock - this one keeps going even when you pause


def now():
    return current


def wall_now():
    return wall_current
