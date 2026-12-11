'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

This program defines the champion object that contains champion feature vectors and defines the global Caitlyn base champion object and base
statistics.
'''

from dataclasses import dataclass, replace, field


@dataclass
class Champion:
    name: str

    #Defensive stats
    hp: float
    armor: float
    magic_resist: float

    #Offensive stats
    ad: float
    base_attack_speed: float
    attack_speed_ratio: float
    attack_speed: float = field(init=False)

    crit_chance: float = 0.0
    crit_damage: float = 1.75

    armor_pen_flat: float = 0.0
    armor_pen_percent: float = 0.0

    lifesteal: float = 0.0

    #Positional stats
    attack_range: float = 0.0
    move_speed: float = 325.0

    items: list = field(default_factory=list)

    def __post_init__(self):
        self.attack_speed = self.base_attack_speed


    def copy(self):
        return replace(self)

CAITLYN = Champion(
    name="Caitlyn",

    hp=2200,
    armor=80,
    magic_resist=40,

    ad=110,
    base_attack_speed=0.681,
    attack_speed_ratio=0.625,
    crit_chance=0.0,
    crit_damage=1.75,

    attack_range=650,
    move_speed=325
)