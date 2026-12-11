# arena.py - the floor and the walls that keep closing in

import pygame
import gametime
from settings import (cell_rect, CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT,
                      MAX_SHRINKS, SHRINK_WARNING, FLOOR_1, FLOOR_2, WALL_1, WALL_2,
                      GOLD_TRIM, WARNING_RED)


class Arena:

    def __init__(self):
        self.reset()

    def reset(self):
        self.border = 0          # how many rings have closed in so far
        self.shrink_time = 0     # when the next ring closes, 0 means not counting down

    def start_warning(self):
        if self.border < MAX_SHRINKS and self.shrink_time == 0:
            self.shrink_time = gametime.wall_now() + SHRINK_WARNING
            return True
        return False

    def is_warning(self):
        return self.shrink_time != 0

    def update(self):
        # returns True on the frame the walls actually move
        if self.is_warning() and gametime.wall_now() >= self.shrink_time:
            self.border += 1
            self.shrink_time = 0
            return True
        return False

    def is_wall(self, position):
        x, y = position
        return (x < self.border or x >= GRID_WIDTH - self.border or
                y < self.border or y >= GRID_HEIGHT - self.border)

    def draw(self, screen):
        # checkerboard floor inside, sandy wall blocks outside
        for x in range(GRID_WIDTH):
            for y in range(GRID_HEIGHT):
                colours = (FLOOR_1, FLOOR_2)
                if self.is_wall((x, y)):
                    colours = (WALL_1, WALL_2)
                pygame.draw.rect(screen, colours[(x + y) % 2], cell_rect((x, y)))

        # gold line around the bit you can still play in
        size = self.border * CELL_SIZE
        play_area = pygame.Rect(size, HUD_HEIGHT + size,
                                GRID_WIDTH * CELL_SIZE - 2 * size, GRID_HEIGHT * CELL_SIZE - 2 * size)
        pygame.draw.rect(screen, GOLD_TRIM, play_area, 2)

        # flash the next ring red (on/off every 250ms) so the player sees it coming
        if self.is_warning() and (gametime.wall_now() // 250) % 2 == 0:
            pygame.draw.rect(screen, WARNING_RED, play_area, CELL_SIZE)
