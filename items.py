'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

Defines the item objects for all items available for purchase. Also defines the item class for all item objects and the apply_item function for updating
champ stats based on build items.
'''

from dataclasses import dataclass
from champ_stats import Champion

@dataclass(frozen=True)
class Item:
    name: str
    cost: int

    ad: float = 0.0
    attack_speed: float = 0.0

    hp: float = 0.0
    armor: float = 0.0
    magic_resist: float = 0.0

    crit_chance: float = 0.0
    crit_damage: float = 0.0

    armor_pen_flat: float = 0.0
    armor_pen_percent: float = 0.0

    lifesteal: float = 0.0

    item_group: str | None = None

    #passive related fields
    on_hit_physical: float = 0.0
    on_hit_magical: float = 0.0

    current_hp_on_hit_percent: float = 0.0

    every_n_hits: int = 0
    every_n_hit_damage: float = 0.0

    execute_threshold: float = 0.0

'''
Applies item statistics to the given champion statistics

@params:
champion: Champion = champion object containing the features to be updated
build: list = list of item objects to apply statistics to the champion feature vector

@returns:
- result: Champion = resulting copy of feature vector after item stats are applied
'''
def apply_build(champion: Champion, build: list[Item]) -> Champion:
    result = champion.copy()

    result.items = list(build)

    total_bonus_attack_speed = 0.0

    for item in build:

        result.hp += item.hp
        result.armor += item.armor
        result.magic_resist += item.magic_resist

        result.ad += item.ad

        total_bonus_attack_speed += item.attack_speed

        result.crit_chance += item.crit_chance
        result.crit_damage += item.crit_damage

        result.armor_pen_flat += item.armor_pen_flat
        result.armor_pen_percent += item.armor_pen_percent

        result.lifesteal += item.lifesteal

    result.attack_speed = (champion.base_attack_speed + champion.attack_speed_ratio * total_bonus_attack_speed)

    result.crit_chance = min(result.crit_chance, 1.0)

    return result

ITEMS = [

    Item(
        name="Blade of the Ruined King",
        cost=3200,
        ad=40,
        attack_speed=0.25,
        lifesteal=0.10
    ),

    Item(
        name="Bloodthirster",
        cost=3400,
        ad=80,
        lifesteal=0.15
    ),

    Item(
        name="Essence Reaver",
        cost=3050,
        ad=50,
        crit_chance=0.25
    ),

    Item(
        name="Guardian Angel",
        cost=3200,
        ad=55,
        armor=45
    ),

    Item(
        name="Guinsoo's Rageblade",
        cost=3000,
        ad=30,
        attack_speed=0.25
    ),

    Item(
        name="Immortal Shieldbow",
        cost=3000,
        ad=55,
        crit_chance=0.25
    ),

    Item(
        name="Infinity Edge",
        cost=3500,
        ad=75,
        crit_chance=0.25,
        crit_damage=0.30
    ),

    Item(
        name="Kraken Slayer",
        cost=3000,
        ad=45,
        attack_speed=0.40
    ),

    Item(
        name="Lord Dominik's Regards",
        cost=3300,
        ad=35,
        crit_chance=0.25,
        armor_pen_percent=0.35,
        item_group="Fatality"
    ),

    Item(
        name="Manamune",
        cost=2900,
        ad=35
    ),

    Item(
        name="Maw of Malmortius",
        cost=3100,
        ad=60,
        magic_resist=40
    ),

    Item(
        name="Mercurial Scimitar",
        cost=3200,
        ad=50,
        magic_resist=35,
        lifesteal=0.10
    ),

    Item(
        name="Mortal Reminder",
        cost=3000,
        ad=35,
        crit_chance=0.25,
        armor_pen_percent=0.30,
        item_group="Fatality"
    ),

    Item(
        name="Nashor's Tooth",
        cost=2900,
        attack_speed=0.50
    ),

    Item(
        name="Navori Flickerblade",
        cost=2650,
        attack_speed=0.40,
        crit_chance=0.25
    ),

    Item(
        name="Phantom Dancer",
        cost=2650,
        attack_speed=0.65,
        crit_chance=0.25
    ),

    Item(
        name="Rapid Firecannon",
        cost=2650,
        attack_speed=0.35,
        crit_chance=0.25
    ),

    Item(
        name="Runaan's Hurricane",
        cost=2650,
        attack_speed=0.40,
        crit_chance=0.25
    ),

    Item(
        name="Statikk Shiv",
        cost=3000,
        ad=45,
        attack_speed=0.30
    ),

    Item(
        name="Terminus",
        cost=3000,
        ad=30,
        attack_speed=0.35
    ),

    Item(
        name="The Collector",
        cost=3000,
        ad=50,
        crit_chance=0.25,
        armor_pen_flat=10
    ),

    Item(
        name="Wit's End",
        cost=2800,
        attack_speed=0.50,
        magic_resist=45
    ),

    Item(
        name="Yun Tal Wildarrows",
        cost=3000,
        ad=50,
        attack_speed=0.45,
        crit_chance=0.0
    )
]