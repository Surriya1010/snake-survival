# scoreboard.py
# The ScoreBoard class: score, combo multiplier, statistics and the saved high score.

import json
import os
import pygame
from settings import COMBO_TIME, MAX_MULTIPLIER

# highscore.json is saved in the same folder as this file
HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.json")


class ScoreBoard:

    def __init__(self):
        self.high_score = self.load_high_score()
        self.reset()

    def reset(self):
        self.score = 0
        self.combo = 0            # how many foods eaten quickly one after another
        self.best_combo = 0
        self.food_eaten = 0
        self.last_food_time = 0   # time (ms) when the last food was eaten

    def get_multiplier(self):
        if self.combo < 1:
            return 1
        return min(self.combo, MAX_MULTIPLIER)

    def add_food_points(self, points):
        now = pygame.time.get_ticks()

        # Was this food eaten soon enough after the previous one?
        if self.combo > 0 and now - self.last_food_time <= COMBO_TIME:
            self.combo += 1
        else:
            self.combo = 1

        self.last_food_time = now

        if self.combo > self.best_combo:
            self.best_combo = self.combo

        gained = points * self.get_multiplier()
        self.score += gained
        return gained

    def lose_points(self, points):
        self.score -= points
        if self.score < 0:
            self.score = 0

    def break_combo(self):
        self.combo = 0

    def update(self):
        # The combo ends if too much time has passed since the last food
        if self.combo > 0 and pygame.time.get_ticks() - self.last_food_time > COMBO_TIME:
            self.combo = 0

    def load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r") as file:
                data = json.load(file)
                return data["high_score"]
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            # No file yet (first game) or the file is broken
            return 0

    def save_high_score(self):
        # Returns True if a new record was set
        if self.score > self.high_score:
            self.high_score = self.score
            with open(HIGH_SCORE_FILE, "w") as file:
                json.dump({"high_score": self.high_score}, file)
            return True
        return False
