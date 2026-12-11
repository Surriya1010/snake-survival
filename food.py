# food.py - Food is the parent class and every food type inherits from it.
# each one has its own apply(), so the game can just call food.apply() (polymorphism)

import random
import pygame
from settings import (cell_centre, ENERGY_PER_FOOD, WHITE, LEAF,
                      APPLE_RED, GOLDEN, POISON_PURPLE, ICE_BLUE)


class Food:

    def __init__(self, position):
        self.position = position
        self.color = WHITE
        self.sound = "eat"

    def apply(self, game):
        pass    # the child classes fill this in

    def draw(self, screen):
        self.draw_at(screen, cell_centre(self.position))

    def draw_at(self, screen, centre):
        # apple = circle + little white shine + a leaf on top
        x, y = centre
        pygame.draw.circle(screen, self.color, centre, 8)
        pygame.draw.circle(screen, WHITE, (x - 3, y - 3), 2)
        pygame.draw.line(screen, LEAF, (x, y - 7), (x + 4, y - 11), 3)


class NormalFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = APPLE_RED

    def apply(self, game):
        game.snake.grow(1)
        game.powerup.add_energy(ENERGY_PER_FOOD)
        game.show_message("Apple +" + str(game.scoreboard.add_food_points(10)))


class GoldenFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = GOLDEN

    def apply(self, game):
        game.snake.grow(3)      # more points but you get long fast - risky with the walls
        game.powerup.add_energy(ENERGY_PER_FOOD)
        game.show_message("Golden +" + str(game.scoreboard.add_food_points(30)) + ", +3 segments")


class PoisonFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = POISON_PURPLE
        self.sound = "bad"

    def apply(self, game):
        game.scoreboard.lose_points(20)
        game.scoreboard.break_combo()
        if game.snake.shrink(2) is None:
            game.end_game("Poisoned! The snake was too short to survive.")
        else:
            game.show_message("Poison! -20 points, -2 segments")


class IceFood(Food):

    def __init__(self, position):
        super().__init__(position)
        self.color = ICE_BLUE

    def apply(self, game):
        game.powerup.start_ice()
        game.powerup.add_energy(ENERGY_PER_FOOD)
        game.show_message("Frozen for 5 s +" + str(game.scoreboard.add_food_points(5)))

    def draw_at(self, screen, centre):
        # ice looks different so I override the drawing too
        x, y = centre
        points = [(x, y - 9), (x + 7, y), (x, y + 9), (x - 7, y)]
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, WHITE, points, 1)


def create_special_food(position):
    # the second food is the gamble one: 40% gold, 35% poison, 25% ice
    chance = random.randint(1, 100)
    if chance <= 40:
        return GoldenFood(position)
    elif chance <= 75:
        return PoisonFood(position)
    else:
        return IceFood(position)
