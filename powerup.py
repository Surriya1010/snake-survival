# powerup.py - boost energy, the ice slow down and ghost mode.
# also works out how fast the snake should go

import gametime
from settings import (MAX_ENERGY, BOOST_DRAIN, BOOST_SPEED_BONUS, GHOST_TIME,
                      ICE_SPEED_PENALTY, ICE_DURATION, MIN_SPEED)


class PowerUp:

    def __init__(self):
        self.reset()

    def reset(self):
        self.energy = MAX_ENERGY
        self.boosting = False
        self.ice_end_time = 0
        self.ghost_end_time = 0

    def update(self, shift_held):
        # energy doesn't come back on its own anymore, you have to eat
        self.boosting = shift_held and self.energy > 0
        if self.boosting:
            self.energy = max(0, self.energy - BOOST_DRAIN)

    def add_energy(self, amount):
        self.energy = min(MAX_ENERGY, self.energy + amount)

    def start_ice(self):
        self.ice_end_time = gametime.now() + ICE_DURATION

    def is_frozen(self):
        return gametime.now() < self.ice_end_time

    def start_ghost(self):
        self.ghost_end_time = gametime.now() + GHOST_TIME

    def is_ghost(self):
        return gametime.now() < self.ghost_end_time

    def get_speed(self, base_speed):
        # speed = squares moved per second
        speed = base_speed
        if self.boosting:
            speed += BOOST_SPEED_BONUS
        if self.is_frozen():
            speed -= ICE_SPEED_PENALTY
        return max(MIN_SPEED, speed)
