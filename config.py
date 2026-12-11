'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

Global experimental configuration that can be changed for experimental extensions or frozen for experimental reproducibility.
'''

from opponents import (SQUISHY, BRUISER, ARMOR_TANK, ASSASSIN)

EXPERIMENT_OPPONENTS = [SQUISHY, BRUISER, ARMOR_TANK, ASSASSIN]

POPULAR_BUILD_NAMES = ["The Collector", "Infinity Edge", "Lord Dominik's Regards", "Rapid Firecannon", "Guardian Angel", "Bloodthirster"]

MAX_ITEMS = 6
MAX_COMBAT_TIME = 15.0

SEEDS = [10, 20, 30, 40, 50]

TUNING_TIMESTEPS = 100_000
FINAL_TIMESTEPS = 250_000

RANDOM_BASELINE_EPISODES = 1000