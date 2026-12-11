# snake.py - the Snake class. moving (8 ways), growing, shrinking and drawing it

import pygame
from settings import (cell_centre, SNAKE_OUTLINE, SNAKE_HEAD, SNAKE_PATTERN,
                      SNAKE_GLOW, GOLD_TRIM, WHITE, BLACK)


class Snake:

    def __init__(self, start_x, start_y):
        self.start_x = start_x
        self.start_y = start_y
        self.reset()

    def reset(self):
        # the body is just a list of (column, row) squares, body[0] is the head
        self.body = [(self.start_x, self.start_y),
                     (self.start_x - 1, self.start_y),
                     (self.start_x - 2, self.start_y)]
        # direction is (dx, dy), so (1, -1) means up and to the right
        self.direction = (1, 0)         # the last real move
        self.next_direction = (1, 0)    # what the player wants next
        self.segments_to_grow = 0

    def set_direction(self, new_direction):
        # can't turn straight back into yourself, that would be instant death
        opposite = (-self.direction[0], -self.direction[1])
        if new_direction != opposite:
            self.next_direction = new_direction

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        self.body.insert(0, (head_x + self.direction[0], head_y + self.direction[1]))

        # drop the last piece of tail, unless we still have some growing to do
        if self.segments_to_grow > 0:
            self.segments_to_grow -= 1
        else:
            self.body.pop()

    def grow(self, amount):
        self.segments_to_grow += amount

    def shrink(self, amount):
        # gives back the pieces it cut off (sacrifice needs them for the rocks).
        # None means the snake is too short to lose that many
        if len(self.body) - amount < 1:
            return None
        removed = []
        for i in range(amount):
            removed.append(self.body.pop())
        return removed

    def get_head(self):
        return self.body[0]

    def get_length(self):
        return len(self.body)

    def hits_itself(self):
        return self.body[0] in self.body[1:]

    # ---------- drawing ----------
    def draw(self, screen, body_colour, glowing):
        centres = []
        for segment in self.body:
            centres.append(cell_centre(segment))

        # I draw thick lines between the pieces so the snake looks like one tube.
        # first a dark one, then a thinner coloured one on top = an outline
        if glowing:
            self.draw_tube(screen, centres, SNAKE_GLOW, 24)
        self.draw_tube(screen, centres, SNAKE_OUTLINE, 16)
        self.draw_tube(screen, centres, body_colour, 12)

        # little dots on every other piece, kind of looks like scales
        for i in range(1, len(centres), 2):
            pygame.draw.circle(screen, SNAKE_PATTERN, centres[i], 2)

        self.draw_head(screen, centres[0])

    def draw_tube(self, screen, centres, colour, width):
        for i in range(len(centres) - 1):
            line_width = width
            if i == len(centres) - 2:
                line_width = width - 5      # thinner last piece = pointed tail
            pygame.draw.line(screen, colour, centres[i], centres[i + 1], line_width)
            pygame.draw.circle(screen, colour, centres[i], width // 2)

    def draw_head(self, screen, centre):
        x, y = centre
        dx, dy = self.direction
        pygame.draw.circle(screen, SNAKE_OUTLINE, centre, 11)
        pygame.draw.circle(screen, SNAKE_HEAD, centre, 9)
        pygame.draw.circle(screen, GOLD_TRIM, centre, 9, 2)

        # the eyes go either side of the direction we're moving.
        # (-dy, dx) is the direction turned 90 degrees, that gives me 'sideways'
        for side in (1, -1):
            eye = (x + dx * 3 - dy * 4 * side, y + dy * 3 + dx * 4 * side)
            pygame.draw.circle(screen, WHITE, eye, 3)
            pygame.draw.circle(screen, BLACK, eye, 1)
