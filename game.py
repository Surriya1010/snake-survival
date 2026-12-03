# game.py
# The Game class is the main controller. It does not do everything itself:
# it HAS a Snake, a ScoreBoard, Obstacles, a PowerUp and a GameDisplay
# and asks each of them to do its own job (this is COMPOSITION).

import random
import pygame

from settings import (WINDOW_WIDTH, WINDOW_HEIGHT, GRID_WIDTH, GRID_HEIGHT, BACKGROUND,
                      START_LIVES, MAX_SACRIFICES, SACRIFICE_MIN_LENGTH,
                      SACRIFICE_SEGMENTS, SACRIFICE_POINTS)
from snake import Snake
from food import create_random_food
from scoreboard import ScoreBoard
from obstacle import Obstacle
from powerup import PowerUp
from display import GameDisplay


class Game:

    def __init__(self):
        pygame.init()
        # SCALED: we always draw on a 600 x 620 surface and Pygame stretches it
        # to fit the window, so the game looks the same on every screen size.
        # RESIZABLE: the player can drag the window corner to make it bigger.
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT),
                                              pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Snake Survival - Risk & Reward Edition")
        self.clock = pygame.time.Clock()
        self.running = True

        # state can be "menu", "playing" or "game_over"
        self.state = "menu"

        # The objects the game is made of (composition)
        self.snake = Snake(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.scoreboard = ScoreBoard()
        self.obstacles = Obstacle()
        self.powerup = PowerUp()
        self.display = GameDisplay(self.screen)
        self.food = None

        self.difficulty = "Medium"
        self.base_speed = 10

        # a short text shown at the bottom of the screen
        self.message = ""
        self.message_end_time = 0

    # ---------------- Starting and ending ----------------
    def start_game(self, difficulty):
        self.difficulty = difficulty

        # Difficulty changes the speed and the number of obstacles
        if difficulty == "Easy":
            self.base_speed = 8
            obstacle_count = 4
        elif difficulty == "Medium":
            self.base_speed = 10
            obstacle_count = 8
        else:
            self.base_speed = 13
            obstacle_count = 14

        self.snake.reset()
        self.scoreboard.reset()
        self.powerup.reset()
        self.obstacles.generate(obstacle_count, self.get_start_lane())
        self.spawn_food()

        self.lives = START_LIVES
        self.sacrifices_left = MAX_SACRIFICES

        self.paused = False
        self.waiting = True          # wait for the first arrow key
        self.start_time = pygame.time.get_ticks()
        self.paused_time = 0         # total time spent paused (not counted)
        self.pause_start = 0
        self.survival_time = 0
        self.end_reason = ""
        self.new_record = False
        self.message = ""

        self.state = "playing"

    def get_start_lane(self):
        # The middle three rows are kept free of obstacles,
        # so the snake never starts in front of a rock.
        lane = []
        middle_row = GRID_HEIGHT // 2
        for row in range(middle_row - 1, middle_row + 2):
            for col in range(GRID_WIDTH):
                lane.append((col, row))
        return lane

    def end_game(self, reason):
        self.end_reason = reason
        self.survival_time = self.get_survival_seconds()
        self.new_record = self.scoreboard.save_high_score()
        self.state = "game_over"

    def lose_life(self, reason):
        self.lives -= 1

        if self.lives <= 0:
            self.end_game(reason)
            return

        # Back to the start with a short snake, then wait for the player
        self.snake.reset()
        self.scoreboard.break_combo()
        self.waiting = True
        self.show_message(reason + " -1 life")

        # make sure the food is not under the new snake
        if self.food.position in self.snake.body:
            self.spawn_food()

    # ---------------- Helpers ----------------
    def spawn_food(self):
        # Keep choosing random cells until we find an empty one
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            position = (x, y)

            if position not in self.snake.body and not self.obstacles.is_hit(position):
                self.food = create_random_food(position)
                return

    def show_message(self, text):
        self.message = text
        self.message_end_time = pygame.time.get_ticks() + 1500

    def get_survival_seconds(self):
        if self.state == "game_over":
            return self.survival_time

        now = pygame.time.get_ticks()
        if self.paused:
            now = self.pause_start
        return (now - self.start_time - self.paused_time) // 1000

    def toggle_pause(self):
        self.paused = not self.paused

        if self.paused:
            self.pause_start = pygame.time.get_ticks()
        else:
            # Push the timers forward so the pause does not use up
            # the ice effect, the combo window or the survival time.
            paused_for = pygame.time.get_ticks() - self.pause_start
            self.paused_time += paused_for
            self.powerup.ice_end_time += paused_for
            self.scoreboard.last_food_time += paused_for
            self.message_end_time += paused_for

    def sacrifice_tail(self):
        if self.sacrifices_left == 0:
            self.show_message("No sacrifices left!")
            return
        if self.snake.get_length() < SACRIFICE_MIN_LENGTH:
            self.show_message("Too short! Need " + str(SACRIFICE_MIN_LENGTH) + " segments")
            return

        self.snake.shrink(SACRIFICE_SEGMENTS)
        self.scoreboard.lose_points(SACRIFICE_POINTS)
        self.powerup.refill_energy()
        self.sacrifices_left -= 1
        self.show_message("Tail sacrificed! Energy refilled")

    def turn(self, direction):
        if self.paused:
            return
        self.snake.set_direction(direction)
        self.waiting = False

    # ---------------- Main loop parts ----------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                # F11 works on every screen: switch between window and full screen
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif self.state == "menu":
                    self.handle_menu_keys(event.key)
                elif self.state == "playing":
                    self.handle_playing_keys(event.key)
                elif self.state == "game_over":
                    self.handle_game_over_keys(event.key)

    def handle_menu_keys(self, key):
        if key == pygame.K_1:
            self.start_game("Easy")
        elif key == pygame.K_2:
            self.start_game("Medium")
        elif key == pygame.K_3:
            self.start_game("Hard")
        elif key == pygame.K_ESCAPE:
            self.running = False

    def handle_playing_keys(self, key):
        if key == pygame.K_UP or key == pygame.K_w:
            self.turn((0, -1))
        elif key == pygame.K_DOWN or key == pygame.K_s:
            self.turn((0, 1))
        elif key == pygame.K_LEFT or key == pygame.K_a:
            self.turn((-1, 0))
        elif key == pygame.K_RIGHT or key == pygame.K_d:
            self.turn((1, 0))
        elif key == pygame.K_SPACE and not self.waiting:
            self.toggle_pause()
        elif key == pygame.K_x and not self.paused and not self.waiting:
            self.sacrifice_tail()
        elif key == pygame.K_ESCAPE:
            self.state = "menu"

    def handle_game_over_keys(self, key):
        if key == pygame.K_r:
            self.start_game(self.difficulty)
        elif key == pygame.K_m:
            self.state = "menu"
        elif key == pygame.K_ESCAPE:
            self.running = False

    def update(self):
        if self.state != "playing" or self.paused or self.waiting:
            return

        keys = pygame.key.get_pressed()
        shift_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        self.powerup.update(shift_held)
        self.scoreboard.update()

        self.snake.move()
        head = self.snake.get_head()

        # Collisions: each one costs a life
        if self.snake.hits_wall():
            self.lose_life("You hit the wall!")
            return
        if self.snake.hits_itself():
            self.lose_life("You bit yourself!")
            return
        if self.obstacles.is_hit(head):
            self.lose_life("You hit a rock!")
            return

        # Eating food. We do not need to know which type it is:
        # every food object has its own apply() method (polymorphism).
        if head == self.food.position:
            self.scoreboard.food_eaten += 1
            self.food.apply(self)
            if self.state == "playing":
                self.spawn_food()

    def draw(self):
        self.screen.fill(BACKGROUND)

        if self.state == "menu":
            self.display.draw_menu(self.scoreboard.high_score)
        else:
            self.obstacles.draw(self.screen)
            self.food.draw(self.screen)
            self.snake.draw(self.screen, self.powerup.is_frozen())
            self.display.draw_hud(self)

            if self.state == "playing":
                if pygame.time.get_ticks() < self.message_end_time:
                    self.display.draw_message(self.message)
                if self.paused:
                    self.display.draw_pause()
                elif self.waiting:
                    self.display.draw_waiting()
            else:
                self.display.draw_game_over(self)

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()

            # The snake moves one cell per frame, so the frame rate IS the snake's speed.
            if self.state == "playing" and not self.paused and not self.waiting:
                self.clock.tick(self.powerup.get_speed(self.base_speed))
            else:
                self.clock.tick(30)

        pygame.quit()
