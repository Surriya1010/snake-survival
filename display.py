# display.py
# The GameDisplay class: draws text, the top bar (HUD), menu, pause and game over screens.

import pygame
from settings import (WINDOW_WIDTH, WINDOW_HEIGHT, HUD_HEIGHT, MAX_ENERGY,
                      HUD_BACKGROUND, WHITE, GREY, ENERGY_COLOR, ICE_BLUE,
                      RED, GOLD, PURPLE, OBSTACLE_COLOR, SNAKE_HEAD_COLOR)


class GameDisplay:

    def __init__(self, screen):
        self.screen = screen
        # None = Pygame's default font, so it works on every computer
        self.big_font = pygame.font.SysFont(None, 64)
        self.font = pygame.font.SysFont(None, 32)
        self.small_font = pygame.font.SysFont(None, 24)

    def draw_text(self, text, font, colour, x, y, centered=False):
        image = font.render(text, True, colour)
        rect = image.get_rect()
        if centered:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(image, rect)

    def draw_dark_overlay(self):
        # A see-through black layer over the game
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(170)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

    # ---------------- Top bar ----------------
    def draw_hud(self, game):
        pygame.draw.rect(self.screen, HUD_BACKGROUND, (0, 0, WINDOW_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, GREY, (0, HUD_HEIGHT - 1), (WINDOW_WIDTH, HUD_HEIGHT - 1))

        score = game.scoreboard
        f = self.small_font

        # Line 1
        self.draw_text("Score: " + str(score.score), f, WHITE, 10, 8)
        self.draw_text("High: " + str(score.high_score), f, WHITE, 140, 8)
        self.draw_text("Lives: " + str(game.lives), f, RED, 270, 8)
        self.draw_text("Time: " + str(game.get_survival_seconds()) + "s", f, WHITE, 370, 8)
        self.draw_text(game.difficulty, f, GREY, 500, 8)

        # Line 2 - energy bar
        self.draw_text("Energy", f, WHITE, 10, 35)
        pygame.draw.rect(self.screen, GREY, (75, 36, 120, 14), 1)
        bar_width = int(118 * game.powerup.energy / MAX_ENERGY)
        pygame.draw.rect(self.screen, ENERGY_COLOR, (76, 37, bar_width, 12))

        # Line 2 - combo, sacrifices and effects
        combo_colour = GOLD if score.get_multiplier() > 1 else WHITE
        self.draw_text("Combo x" + str(score.get_multiplier()), f, combo_colour, 210, 35)
        self.draw_text("Sacrifice [X]: " + str(game.sacrifices_left), f, WHITE, 320, 35)

        if game.powerup.boosting:
            self.draw_text("BOOST", f, ENERGY_COLOR, 470, 35)
        if game.powerup.is_frozen():
            self.draw_text("ICE", f, ICE_BLUE, 540, 35)

    def draw_message(self, text):
        self.draw_text(text, self.font, WHITE, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30, True)

    # ---------------- Screens ----------------
    def draw_menu(self, high_score):
        centre = WINDOW_WIDTH // 2
        self.draw_text("SNAKE SURVIVAL", self.big_font, SNAKE_HEAD_COLOR, centre, 70, True)
        self.draw_text("Risk & Reward Edition", self.font, GREY, centre, 115, True)

        self.draw_text("Choose difficulty:", self.font, WHITE, centre, 170, True)
        self.draw_text("1 - Easy      2 - Medium      3 - Hard", self.font, GOLD, centre, 205, True)

        # Food legend
        y = 260
        legend = [(RED, "Apple: +10 points, +1 segment"),
                  (GOLD, "Golden Apple: +30 points, +1 segment"),
                  (PURPLE, "Poison Apple: -20 points, -2 segments"),
                  (ICE_BLUE, "Ice Food: +5 points, slows you for 5 s")]
        for item in legend:
            colour, text = item
            pygame.draw.circle(self.screen, colour, (130, y + 8), 8)
            self.draw_text(text, self.small_font, WHITE, 150, y)
            y += 28

        pygame.draw.rect(self.screen, OBSTACLE_COLOR, (122, y, 16, 16))
        self.draw_text("Rock / wall / your body: -1 life", self.small_font, WHITE, 150, y)

        # Controls
        y += 50
        controls = ["Arrows / WASD - move",
                    "SHIFT (hold) - boost, uses energy",
                    "X - sacrifice 5 segments: -20 points, energy refilled",
                    "SPACE - pause    F11 - full screen    ESC - menu / quit"]
        for line in controls:
            self.draw_text(line, self.small_font, GREY, centre, y, True)
            y += 26

        self.draw_text("High score: " + str(high_score), self.font, WHITE, centre, y + 30, True)

    def draw_waiting(self):
        self.draw_text("Press an arrow key to start", self.font, WHITE,
                       WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60, True)

    def draw_pause(self):
        self.draw_dark_overlay()
        self.draw_text("PAUSED", self.big_font, WHITE, WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20, True)
        self.draw_text("Press SPACE to continue", self.font, GREY,
                       WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30, True)

    def draw_game_over(self, game):
        self.draw_dark_overlay()
        centre = WINDOW_WIDTH // 2
        score = game.scoreboard

        self.draw_text("GAME OVER", self.big_font, RED, centre, 110, True)
        self.draw_text(game.end_reason, self.small_font, GREY, centre, 160, True)

        stats = ["Final score: " + str(score.score),
                 "Food collected: " + str(score.food_eaten),
                 "Highest combo: " + str(score.best_combo),
                 "Survival time: " + str(game.survival_time) + " seconds",
                 "High score: " + str(score.high_score)]
        y = 220
        for line in stats:
            self.draw_text(line, self.font, WHITE, centre, y, True)
            y += 40

        if game.new_record:
            self.draw_text("NEW HIGH SCORE!", self.font, GOLD, centre, y + 10, True)

        self.draw_text("R - play again    M - menu    ESC - quit", self.font, GREY,
                       centre, y + 70, True)
