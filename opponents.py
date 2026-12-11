'''
Author: Nicholas boulos
Last Updated: 12/10/2026

This file contains the global experimental configurations for the opponents features..
'''

from champ_stats import Champion


SQUISHY = Champion(
    name="Squishy",

    hp=2200,
    armor=70,
    magic_resist=40,

    ad=120,
    base_attack_speed=0.85,
    attack_speed_ratio=0.85,

    attack_range=550
)


BRUISER = Champion(
    name="Bruiser",

    hp=3200,
    armor=140,
    magic_resist=60,

    ad=160,
    base_attack_speed=0.75,
    attack_speed_ratio=0.75,

    attack_range=175
)


ARMOR_TANK = Champion(
    name="Armor Tank",

    hp=4200,
    armor=280,
    magic_resist=100,

    ad=110,
    base_attack_speed=0.60,
    attack_speed_ratio=0.60,

    attack_range=175
)


ASSASSIN = Champion(
    name="Assassin",

    hp=2400,
    armor=90,
    magic_resist=50,

    ad=230,
    base_attack_speed=1.0,
    attack_speed_ratio=1.0,

    attack_range=175
)


OPPONENTS = [
    SQUISHY,
    BRUISER,
    ARMOR_TANK,
    ASSASSIN
]