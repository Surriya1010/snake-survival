# obstacle.py - the rocks. normal ones stay all game,
# the ones made from a cut-off tail crumble after a while

import random
import pygame
import gametime
from settings import (cell_centre, GRID_WIDTH, GRID_HEIGHT, ROCK, ROCK_DARK,
                      ROCK_WARNING, ROCK_LIFETIME)


class Obstacle:

    def __init__(self):
        self.positions = []     # normal rocks
        self.temporary = []     # tail rocks, saved as (position, time made)

    def generate(self, count, blocked_positions):
        self.positions = []
        self.temporary = []
        while len(self.positions) < count:
            position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if position not in blocked_positions and position not in self.positions:
                self.positions.append(position)

    def add_temporary(self, position):
        self.temporary.append((position, gametime.now()))

    def update(self):
        # throw away tail rocks that are too old
        remaining = []
        for rock in self.temporary:
            if gametime.now() - rock[1] < ROCK_LIFETIME:
                remaining.append(rock)
        self.temporary = remaining

    def is_solid(self, rock):
        # for the first second a new rock is just an outline so it's not unfair
        return gametime.now() - rock[1] >= ROCK_WARNING

    def is_hit(self, position):
        if position in self.positions:
            return True
        for rock in self.temporary:
            if rock[0] == position and self.is_solid(rock):
                return True
        return False

    def remove_inside_walls(self, arena):
        remaining = []
        for position in self.positions:
            if not arena.is_wall(position):
                remaining.append(position)
        self.positions = remaining

    def draw(self, screen):
        for position in self.positions:
            self.draw_rock(screen, cell_centre(position))
        for rock in self.temporary:
            self.draw_rock(screen, cell_centre(rock[0]), self.is_solid(rock))

    def draw_rock(self, screen, centre, solid=True):
        # spiky stone = a square with a diamond on top, so 8 spikes stick out
        x, y = centre
        diamond = [(x, y - 10), (x + 10, y), (x, y + 10), (x - 10, y)]
        if not solid:
            pygame.draw.polygon(screen, ROCK, diamond, 1)    # just an outline for now
            return
        pygame.draw.rect(screen, ROCK_DARK, (x - 7, y - 7, 14, 14))
        pygame.draw.polygon(screen, ROCK, diamond)
        pygame.draw.circle(screen, ROCK_DARK, centre, 3)
