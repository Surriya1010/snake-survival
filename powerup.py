# powerup.py
# The PowerUp class: boost energy and the ice (slow) effect.
# It also decides the snake's speed.

import pygame
from settings import (MAX_ENERGY, BOOST_DRAIN, ENERGY_REGEN, BOOST_SPEED_BONUS,
                      ICE_SPEED_PENALTY, ICE_DURATION, MIN_SPEED)


class PowerUp:

    def __init__(self):
        self.reset()

    def reset(self):
        self.energy = MAX_ENERGY
        self.boosting = False
        self.ice_end_time = 0     # time (ms) when the ice effect stops

    def update(self, shift_held):
        # Called once per move.
        if shift_held:
            if self.energy > 0:
                self.boosting = True
                self.energy -= BOOST_DRAIN
                if self.energy < 0:
                    self.energy = 0
            else:
                # out of energy: SHIFT does nothing
                self.boosting = False
        else:
            # energy only comes back when SHIFT is released
            self.boosting = False
            self.energy += ENERGY_REGEN
            if self.energy > MAX_ENERGY:
                self.energy = MAX_ENERGY

    def refill_energy(self):
        self.energy = MAX_ENERGY

    def start_ice(self):
        self.ice_end_time = pygame.time.get_ticks() + ICE_DURATION

    def is_frozen(self):
        return pygame.time.get_ticks() < self.ice_end_time

    def get_speed(self, base_speed):
        # Speed = how many cells the snake moves per second
        speed = base_speed

        if self.boosting:
            speed += BOOST_SPEED_BONUS
        if self.is_frozen():
            speed -= ICE_SPEED_PENALTY

        if speed < MIN_SPEED:
            speed = MIN_SPEED
        return speed
