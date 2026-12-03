# snake.py
# The Snake class: movement, growing, shrinking and collisions with itself/walls.

import pygame
from settings import (CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT, BACKGROUND,
                      SNAKE_HEAD_COLOR, SNAKE_BODY_COLOR, SNAKE_FROZEN_COLOR)


class Snake:

    def __init__(self, start_x, start_y):
        # Remember the starting cell so we can reset the snake after losing a life
        self.start_x = start_x
        self.start_y = start_y
        self.reset()

    def reset(self):
        # The body is a list of (column, row) positions.
        # body[0] is the head, the last item is the tail.
        self.body = [(self.start_x, self.start_y),
                     (self.start_x - 1, self.start_y),
                     (self.start_x - 2, self.start_y)]

        # direction = the way the snake really moved last time
        # next_direction = the way the player wants to go next
        self.direction = (1, 0)
        self.next_direction = (1, 0)

        # how many segments are still waiting to be added
        self.segments_to_grow = 0

    def set_direction(self, new_direction):
        # The snake is not allowed to turn straight back into its own body.
        # We compare with self.direction (the last real move), so pressing
        # two keys very quickly cannot make the snake reverse.
        opposite = (-self.direction[0], -self.direction[1])
        if new_direction != opposite:
            self.next_direction = new_direction

    def move(self):
        self.direction = self.next_direction

        head_x, head_y = self.body[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        # Add the new head at the front of the list
        self.body.insert(0, new_head)

        # Remove the tail, unless the snake is growing
        if self.segments_to_grow > 0:
            self.segments_to_grow -= 1
        else:
            self.body.pop()

    def grow(self, amount):
        self.segments_to_grow += amount

    def shrink(self, amount):
        # Returns False if the snake is too short to lose that many segments.
        if len(self.body) - amount < 1:
            return False

        for i in range(amount):
            self.body.pop()
        return True

    def get_head(self):
        return self.body[0]

    def get_length(self):
        return len(self.body)

    def hits_wall(self):
        x, y = self.body[0]
        return x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT

    def hits_itself(self):
        # The head hits the body if the head position appears again in the rest of the list
        return self.body[0] in self.body[1:]

    def draw(self, screen, frozen):
        for i in range(len(self.body)):
            x, y = self.body[i]

            if i == 0:
                colour = SNAKE_HEAD_COLOR
            elif frozen:
                colour = SNAKE_FROZEN_COLOR
            else:
                colour = SNAKE_BODY_COLOR

            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, colour, rect)
            # thin outline so each segment can be seen
            pygame.draw.rect(screen, BACKGROUND, rect, 1)
