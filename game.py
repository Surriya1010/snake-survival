# game.py - the main Game class.
# It doesn't do much by itself, it just owns the snake, food, arena etc.
# and tells each one when to do its job (composition).

import os
import random
import pygame
import gametime
from settings import (WINDOW_WIDTH, WINDOW_HEIGHT, GRID_WIDTH, GRID_HEIGHT, BACKGROUND,
                      START_LIVES, MAX_SACRIFICES, SACRIFICE_MIN_LENGTH, SACRIFICE_SEGMENTS,
                      SACRIFICE_POINTS, SHRINK_EVERY, SHRINK_SECONDS,
                      SNAKE_BODY, SNAKE_FROZEN, SNAKE_GHOST)
from snake import Snake
from food import NormalFood, create_special_food
from scoreboard import ScoreBoard
from arena import Arena
from obstacle import Obstacle
from powerup import PowerUp
from display import GameDisplay

# which way each key points (dx, dy)
DIRECTION_KEYS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}
SOUND_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")


class Game:

    def __init__(self):
        pygame.init()
        # I always draw on a 600x620 screen. SCALED makes pygame stretch it to
        # fit the window, so it isn't tiny on big monitors. RESIZABLE lets you drag it.
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT),
                                              pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("hisss!")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"     # "menu", "playing" or "game_over"

        self.snake = Snake(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.scoreboard = ScoreBoard()
        self.arena = Arena()
        self.obstacles = Obstacle()
        self.powerup = PowerUp()
        self.display = GameDisplay(self.screen)
        self.foods = []         # always 2: a normal apple and a special one
        self.sounds = self.load_sounds()

        self.difficulty = "Medium"
        self.base_speed = 10
        self.message = ""
        self.message_end_time = 0

    # ---------- sounds ----------
    def load_sounds(self):
        sounds = {}
        try:
            for name in ("eat", "bad", "crash", "whoosh", "walls"):
                sounds[name] = pygame.mixer.Sound(os.path.join(SOUND_FOLDER, name + ".wav"))
        except (pygame.error, FileNotFoundError):
            pass    # no speakers or no sound files - the game still works, just quiet
        return sounds

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    # ---------- starting / ending ----------
    def start_game(self, difficulty):
        self.difficulty = difficulty
        # harder = faster snake and more rocks
        if difficulty == "Easy":
            self.base_speed, rock_count = 8, 4
        elif difficulty == "Medium":
            self.base_speed, rock_count = 10, 8
        else:
            self.base_speed, rock_count = 13, 14

        gametime.current = 0
        gametime.wall_current = 0
        self.snake.reset()
        self.scoreboard.reset()
        self.powerup.reset()
        self.arena.reset()
        self.obstacles.generate(rock_count, self.get_start_lane())
        self.spawn_foods()

        self.lives = START_LIVES
        self.sacrifices_left = MAX_SACRIFICES
        self.next_shrink_at = SHRINK_SECONDS
        self.paused = False
        self.waiting = True     # don't move until the player presses a key
        self.survival_time = 0
        self.end_reason = ""
        self.new_record = False
        self.state = "playing"
        self.show_message("Press an arrow key to go")

    def get_start_lane(self):
        # I keep the middle 3 rows free of rocks so you never respawn into one
        lane = []
        middle = GRID_HEIGHT // 2
        for row in range(middle - 1, middle + 2):
            for col in range(GRID_WIDTH):
                lane.append((col, row))
        return lane

    def end_game(self, reason):
        self.end_reason = reason
        self.survival_time = self.get_survival_seconds()
        self.new_record = self.scoreboard.save_high_score()
        self.state = "game_over"

    def lose_life(self, reason):
        self.play("crash")
        self.lives -= 1
        if self.lives <= 0:
            self.end_game(reason)
            return

        self.snake.reset()
        self.scoreboard.break_combo()
        self.waiting = True
        self.paused = False     # the walls can get you while paused, so un-pause
        self.show_message(reason + " -1 life. Press an arrow key")
        for food in self.foods:
            if food.position in self.snake.body:
                self.spawn_foods()

    # ---------- small helpers ----------
    def get_free_cell(self):
        # keep picking random spots inside the walls until one is empty
        while True:
            x = random.randint(self.arena.border, GRID_WIDTH - 1 - self.arena.border)
            y = random.randint(self.arena.border, GRID_HEIGHT - 1 - self.arena.border)
            free = (x, y) not in self.snake.body and not self.obstacles.is_hit((x, y))
            for food in self.foods:
                if food.position == (x, y):
                    free = False
            if free:
                return (x, y)

    def spawn_foods(self):
        # one safe apple + one gamble (golden, poison or ice)
        self.foods = []
        self.foods.append(NormalFood(self.get_free_cell()))
        self.foods.append(create_special_food(self.get_free_cell()))

    def show_message(self, text):
        self.message = text
        self.message_end_time = gametime.now() + 1500

    def get_survival_seconds(self):
        return gametime.now() // 1000

    def get_wall_seconds(self):
        return gametime.wall_now() // 1000

    def start_wall_warning(self):
        if self.arena.start_warning():
            self.play("walls")
        self.next_shrink_at = self.get_wall_seconds() + SHRINK_SECONDS

    def close_walls(self):
        self.obstacles.remove_inside_walls(self.arena)
        for food in self.foods:
            if self.arena.is_wall(food.position):
                self.spawn_foods()
        for segment in self.snake.body:
            if self.arena.is_wall(segment):
                self.lose_life("The walls closed in on you!")
                return
        self.show_message("The walls closed in!")

    def sacrifice_tail(self):
        if self.sacrifices_left == 0:
            self.show_message("No sacrifices left!")
            return
        if self.snake.get_length() < SACRIFICE_MIN_LENGTH:
            self.show_message("Too short! You need " + str(SACRIFICE_MIN_LENGTH) + " pieces")
            return

        # the cut off tail turns into rocks (but not in the start lane)
        start_lane = self.get_start_lane()
        for position in self.snake.shrink(SACRIFICE_SEGMENTS):
            if position not in start_lane:
                self.obstacles.add_temporary(position)

        self.powerup.start_ghost()
        self.scoreboard.lose_points(SACRIFICE_POINTS)
        self.sacrifices_left -= 1
        self.play("whoosh")
        self.show_message("Tail cut! Ghost mode for 2 seconds")

    def read_held_arrows(self, keys):
        # if two arrows are held (like UP + RIGHT) the snake goes diagonal
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
        if dx != 0 or dy != 0:
            self.snake.set_direction((dx, dy))

    # ---------- main loop ----------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif self.state == "menu":
                    self.handle_menu_keys(event.key)
                elif self.state == "playing":
                    self.handle_playing_keys(event.key)
                else:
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
        # a quick tap is caught here, holding keys is checked in update()
        if key in DIRECTION_KEYS and not self.paused:
            self.snake.set_direction(DIRECTION_KEYS[key])
            self.waiting = False
        elif key == pygame.K_SPACE and not self.waiting:
            self.paused = not self.paused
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
        if self.state != "playing" or self.waiting:
            return

        # the walls also close in every 30 seconds, so you can't just play safe.
        # this runs even while paused - the walls don't wait for you
        if self.get_wall_seconds() >= self.next_shrink_at:
            self.start_wall_warning()
        if self.arena.update():
            self.close_walls()
        if self.paused or self.state != "playing" or self.waiting:
            return

        keys = pygame.key.get_pressed()
        self.read_held_arrows(keys)
        self.powerup.update(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        self.scoreboard.update()
        self.obstacles.update()

        self.snake.move()
        head = self.snake.get_head()

        if self.arena.is_wall(head):
            self.lose_life("You hit the wall!")
            return
        if self.snake.hits_itself() and not self.powerup.is_ghost():
            self.lose_life("You bit yourself!")
            return
        if self.obstacles.is_hit(head):
            self.lose_life("You hit a rock!")
            return

        # I don't need to check what type of food it is,
        # every food has its own apply() and sound (polymorphism)
        for food in self.foods:
            if head == food.position:
                self.scoreboard.food_eaten += 1
                self.play(food.sound)
                food.apply(self)
                if self.state == "playing":
                    self.spawn_foods()
                    if self.scoreboard.food_eaten % SHRINK_EVERY == 0:
                        self.start_wall_warning()
                break

    def draw(self):
        self.screen.fill(BACKGROUND)
        if self.state == "menu":
            self.display.draw_menu(self.scoreboard.high_score)
            pygame.display.flip()
            return

        self.arena.draw(self.screen)
        self.obstacles.draw(self.screen)
        for food in self.foods:
            food.draw(self.screen)

        # the snake changes colour so you can see what's going on
        colour = SNAKE_BODY
        if self.powerup.is_ghost():
            colour = SNAKE_GHOST
        elif self.powerup.is_frozen():
            colour = SNAKE_FROZEN
        self.snake.draw(self.screen, colour, self.powerup.boosting)
        self.display.draw_hud(self)

        if self.state == "game_over":
            self.display.draw_game_over(self)
        elif self.paused:
            self.display.draw_pause()
        elif gametime.now() < self.message_end_time:
            # the clock is stopped while waiting, so the message stays until you move
            self.display.draw_message(self.message)
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            # the snake moves one square per frame, so the frame rate IS the speed.
            # the game clock only goes forward while you're actually playing
            playing = self.state == "playing" and not self.waiting
            if playing and not self.paused:
                ms = self.clock.tick(self.powerup.get_speed(self.base_speed))
                gametime.current += ms
            else:
                ms = self.clock.tick(30)
            if playing:
                gametime.wall_current += ms     # the walls don't stop for a pause

        pygame.quit()
