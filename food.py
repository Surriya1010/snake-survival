# food.py
# The Food parent class and its child classes.
# This file shows INHERITANCE (child classes reuse Food)
# and POLYMORPHISM (each child has its own version of apply()).

import random
import pygame
from settings import CELL_SIZE, HUD_HEIGHT, WHITE, RED, GOLD, PURPLE, ICE_BLUE


class Food:

    def __init__(self, position):
        self.position = position
        self.color = WHITE
        self.name = "Food"

    def apply(self, game):
        # Each child class replaces this method with its own effect.
        pass

    def draw(self, screen):
        x, y = self.position
        centre = (x * CELL_SIZE + CELL_SIZE // 2,
                  y * CELL_SIZE + CELL_SIZE // 2 + HUD_HEIGHT)
        pygame.draw.circle(screen, self.color, centre, CELL_SIZE // 2 - 2)


class NormalFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = RED
        self.name = "Apple"

    def apply(self, game):
        game.snake.grow(1)
        gained = game.scoreboard.add_food_points(10)
        game.show_message("Apple +" + str(gained))


class GoldenFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = GOLD
        self.name = "Golden Apple"

    def apply(self, game):
        game.snake.grow(1)
        gained = game.scoreboard.add_food_points(30)
        game.show_message("Golden Apple +" + str(gained))


class PoisonFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = PURPLE
        self.name = "Poison Apple"

    def apply(self, game):
        game.scoreboard.lose_points(20)
        game.scoreboard.break_combo()

        survived = game.snake.shrink(2)
        if survived:
            game.show_message("Poison! -20 points, -2 segments")
        else:
            game.end_game("Poisoned! The snake was too short to survive.")


class IceFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = ICE_BLUE
        self.name = "Ice Food"

    def apply(self, game):
        game.powerup.start_ice()
        gained = game.scoreboard.add_food_points(5)
        game.show_message("Frozen! Slow for 5 seconds +" + str(gained))


def create_random_food(position):
    # Pick a food type using percentages:
    # 60% normal, 15% golden, 15% poison, 10% ice
    chance = random.randint(1, 100)

    if chance <= 60:
        return NormalFood(position)
    elif chance <= 75:
        return GoldenFood(position)
    elif chance <= 90:
        return PoisonFood(position)
    else:
        return IceFood(position)
