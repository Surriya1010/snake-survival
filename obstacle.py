# obstacle.py
# The Obstacle class: places rocks on the grid and checks if the snake hits one.

import random
import pygame
from settings import CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT, OBSTACLE_COLOR, BACKGROUND


class Obstacle:

    def __init__(self):
        self.positions = []

    def generate(self, count, blocked_positions):
        # Place 'count' obstacles on random free cells.
        # blocked_positions are cells where obstacles are not allowed.
        self.positions = []

        while len(self.positions) < count:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            position = (x, y)

            if position in blocked_positions or position in self.positions:
                continue    # try again

            self.positions.append(position)

    def is_hit(self, position):
        return position in self.positions

    def draw(self, screen):
        for position in self.positions:
            x, y = position
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, OBSTACLE_COLOR, rect)
            # draw an X on the rock so it looks dangerous
            pygame.draw.line(screen, BACKGROUND, rect.topleft, rect.bottomright, 2)
            pygame.draw.line(screen, BACKGROUND, rect.topright, rect.bottomleft, 2)
