# scoreboard.py - score, combos, the end screen stats and the high score file

import json
import os
import gametime
from settings import COMBO_TIME, MAX_MULTIPLIER

HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.json")


class ScoreBoard:

    def __init__(self):
        self.high_score = self.load_high_score()
        self.reset()

    def reset(self):
        self.score = 0
        self.combo = 0            # how many foods in a row (fast enough)
        self.best_combo = 0
        self.food_eaten = 0
        self.last_food_time = 0

    def get_multiplier(self):
        return max(1, min(self.combo, MAX_MULTIPLIER))

    def add_food_points(self, points):
        # ate it within 3 seconds of the last one? combo goes up
        if self.combo > 0 and gametime.now() - self.last_food_time <= COMBO_TIME:
            self.combo += 1
        else:
            self.combo = 1
        self.last_food_time = gametime.now()
        self.best_combo = max(self.best_combo, self.combo)

        gained = points * self.get_multiplier()
        self.score += gained
        return gained

    def lose_points(self, points):
        self.score = max(0, self.score - points)

    def break_combo(self):
        self.combo = 0

    def update(self):
        if gametime.now() - self.last_food_time > COMBO_TIME:
            self.combo = 0

    def load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r") as file:
                return json.load(file)["high_score"]
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            return 0    # no file yet (first time playing) or it got messed up

    def save_high_score(self):
        # True = new record, so the end screen can say so
        if self.score > self.high_score:
            self.high_score = self.score
            with open(HIGH_SCORE_FILE, "w") as file:
                json.dump({"high_score": self.high_score}, file)
            return True
        return False
