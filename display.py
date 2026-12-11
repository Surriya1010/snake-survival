# display.py - everything that draws text and screens (menu, top bar, pause, game over)

import pygame
from settings import (WINDOW_WIDTH, WINDOW_HEIGHT, HUD_HEIGHT, MAX_ENERGY, MAX_SHRINKS,
                      HUD_BACKGROUND, PANEL, GOLD_TRIM, TEXT, MUTED, BAR_BACK,
                      ENERGY_COLOR, ICE_BLUE, WARNING_RED, APPLE_RED, EASY_GREEN)
from food import NormalFood, GoldenFood, PoisonFood, IceFood
from obstacle import Obstacle


class GameDisplay:

    def __init__(self, screen):
        self.screen = screen
        # None = pygame's built in font, so it looks the same on any computer
        self.title_font = pygame.font.SysFont(None, 72)
        self.big_font = pygame.font.SysFont(None, 40)
        self.font = pygame.font.SysFont(None, 28)
        self.small_font = pygame.font.SysFont(None, 20)

    def draw_text(self, text, font, colour, x, y, centered=False):
        image = font.render(text, True, colour)
        rect = image.get_rect()
        if centered:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(image, rect)

    def draw_panel(self, rect, colour=GOLD_TRIM):
        # dark box with two coloured borders, I use this for every box in the game
        pygame.draw.rect(self.screen, PANEL, rect, border_radius=6)
        pygame.draw.rect(self.screen, colour, rect, 2, border_radius=6)
        pygame.draw.rect(self.screen, colour, rect.inflate(-10, -10), 1, border_radius=4)

    def draw_dark_overlay(self):
        # half see-through black layer so the text on top is easier to read
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

    def format_time(self, seconds):
        # e.g. 75 -> "1:15"
        rest = seconds % 60
        if rest < 10:
            return str(seconds // 60) + ":0" + str(rest)
        return str(seconds // 60) + ":" + str(rest)

    # ---------- top bar ----------
    def draw_hud(self, game):
        pygame.draw.rect(self.screen, HUD_BACKGROUND, (0, 0, WINDOW_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, GOLD_TRIM, (0, HUD_HEIGHT - 2), (WINDOW_WIDTH, HUD_HEIGHT - 2), 2)
        score = game.scoreboard
        small = self.small_font

        self.draw_text("SCORE", small, MUTED, 12, 11)
        self.draw_text(str(score.score), self.font, TEXT, 66, 7)
        self.draw_text("BEST", small, MUTED, 140, 11)
        self.draw_text(str(score.high_score), self.font, TEXT, 182, 7)

        # the big clock counts down to the next time the walls close in.
        # once the walls can't close any more it just shows how long you've survived
        if game.arena.border < MAX_SHRINKS:
            label = "WALLS IN"
            seconds = max(0, game.next_shrink_at - game.get_wall_seconds())
        else:
            label = "TIME"
            seconds = game.get_survival_seconds()
        self.draw_text(label, small, MUTED, 250, 11)
        self.draw_text(self.format_time(seconds), self.big_font, GOLD_TRIM, 355, 20, True)

        self.draw_text("LIVES", small, MUTED, 410, 11)
        for i in range(game.lives):
            pygame.draw.circle(self.screen, APPLE_RED, (460 + i * 14, 17), 5)
        self.draw_text(game.difficulty.upper(), small, MUTED, 520, 11)

        # second line: energy bar, combo, sacrifices left and what's active right now
        self.draw_text("SHIFT", small, MUTED, 12, 40)
        pygame.draw.rect(self.screen, BAR_BACK, (55, 43, 90, 8), border_radius=4)
        energy_width = int(90 * game.powerup.energy / MAX_ENERGY)
        pygame.draw.rect(self.screen, ENERGY_COLOR, (55, 43, energy_width, 8), border_radius=4)

        self.draw_text("COMBO x" + str(score.get_multiplier()), small, GOLD_TRIM, 160, 40)
        self.draw_text("X LEFT: " + str(game.sacrifices_left), small, TEXT, 260, 40)

        effects = ""
        if game.powerup.boosting:
            effects += "BOOST  "
        if game.powerup.is_frozen():
            effects += "ICE  "
        if game.powerup.is_ghost():
            effects += "GHOST"
        self.draw_text(effects, small, ICE_BLUE, 350, 40)
        if game.arena.is_warning():
            self.draw_text("WALLS CLOSING!", small, WARNING_RED, 480, 40)

    def draw_message(self, text):
        # messages go in the last line of the top bar, so they never cover the snake
        self.draw_text(text, self.small_font, TEXT, WINDOW_WIDTH // 2, 70, True)

    # ---------- screens ----------
    def draw_menu(self, high_score):
        centre = WINDOW_WIDTH // 2
        self.draw_panel(pygame.Rect(40, 25, WINDOW_WIDTH - 80, 570))
        self.draw_text("hisss!", self.title_font, GOLD_TRIM, centre, 95, True)

        # the three difficulty cards
        # each card gets its own colour: green = easy, yellow = medium, red = hard
        cards = [("1", "EASY", "8 moves / sec", EASY_GREEN),
                 ("2", "MEDIUM", "10 moves / sec", GOLD_TRIM),
                 ("3", "HARD", "13 moves / sec", WARNING_RED)]
        for i in range(3):
            number, name, speed, colour = cards[i]
            card = pygame.Rect(70 + i * 160, 155, 140, 70)
            self.draw_panel(card, colour)
            self.draw_text(number, self.small_font, colour, card.x + 12, card.y + 10)
            self.draw_text(name, self.font, colour, card.centerx, card.y + 30, True)
            self.draw_text(speed, self.small_font, MUTED, card.centerx, card.y + 52, True)
        self.draw_text("PRESS 1, 2 OR 3 TO START", self.small_font, GOLD_TRIM, centre, 248, True)

        # food list - I just make a food object and let it draw itself
        foods = [(NormalFood((0, 0)), "APPLE", "+10 / grow 1"),
                 (GoldenFood((0, 0)), "GOLD", "+30 / grow 3"),
                 (PoisonFood((0, 0)), "POISON", "-20 / shrink 2"),
                 (IceFood((0, 0)), "ICE", "+5 / slow 5 s")]
        for i in range(4):
            food, name, effect = foods[i]
            x = 135 + i * 110
            food.draw_at(self.screen, (x, 290))
            self.draw_text(name, self.small_font, TEXT, x, 315, True)
            self.draw_text(effect, self.small_font, MUTED, x, 333, True)

        Obstacle().draw_rock(self.screen, (158, 370))
        self.draw_text("Rock, wall or your own body = -1 life", self.small_font, TEXT, 176, 364)

        controls = ["Arrows / WASD - move (hold two for diagonal)",
                    "SHIFT - boost, eat food to get energy back",
                    "X - cut 3 tail pieces: they turn to rocks, 2 s ghost",
                    "Walls close in every 5 foods or 30 seconds!",
                    "SPACE - pause     F11 - full screen     ESC - quit"]
        y = 415
        for line in controls:
            self.draw_text(line, self.small_font, MUTED, centre, y, True)
            y += 24

        self.draw_text("BEST " + str(high_score), self.font, GOLD_TRIM, centre, 560, True)

    def draw_pause(self):
        self.draw_dark_overlay()
        self.draw_panel(pygame.Rect(150, 250, 300, 110))
        self.draw_text("PAUSED", self.big_font, GOLD_TRIM, WINDOW_WIDTH // 2, 288, True)
        self.draw_text("Press SPACE to continue", self.small_font, MUTED, WINDOW_WIDTH // 2, 328, True)

    def draw_game_over(self, game):
        self.draw_dark_overlay()
        centre = WINDOW_WIDTH // 2
        score = game.scoreboard
        self.draw_panel(pygame.Rect(80, 90, 440, 450))

        self.draw_text("RUN COMPLETE", self.big_font, GOLD_TRIM, centre, 140, True)
        self.draw_text(game.end_reason, self.small_font, MUTED, centre, 180, True)
        pygame.draw.line(self.screen, GOLD_TRIM, (130, 205), (470, 205), 1)
        self.draw_text("FINAL SCORE", self.small_font, GOLD_TRIM, centre, 228, True)
        self.draw_text(str(score.score), self.title_font, TEXT, centre, 268, True)

        stats = [(str(score.food_eaten), "FOOD"), (str(score.best_combo), "BEST COMBO"),
                 (self.format_time(game.survival_time), "TIME")]
        for i in range(3):
            value, label = stats[i]
            self.draw_text(value, self.big_font, TEXT, 190 + i * 110, 330, True)
            self.draw_text(label, self.small_font, MUTED, 190 + i * 110, 360, True)

        self.draw_text("BEST " + str(score.high_score), self.font, TEXT, centre, 405, True)
        if game.new_record:
            self.draw_text("NEW HIGH SCORE!", self.font, GOLD_TRIM, centre, 435, True)

        self.draw_panel(pygame.Rect(130, 470, 340, 40))
        self.draw_text("R  PLAY AGAIN     M  MENU     ESC  QUIT", self.small_font, TEXT, centre, 490, True)
