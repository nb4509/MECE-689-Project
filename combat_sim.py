'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

This program defines all of the combat simulation functions for calculating damage and calculating combat performance.
'''

from dataclasses import dataclass
from items import apply_build
from champ_stats import Champion


@dataclass
class CombatResult:
    winner: str

    duration: float

    caitlyn_hp_remaining: float
    enemy_hp_remaining: float

    caitlyn_start_hp: float
    enemy_start_hp: float

'''
Calculate effective armor of champion after armor reduction

@params:
- defender: Champion = defending champion object
- attacker: Champion = attacking champion object reducing armor

@returns:
- Final armor multiplier
'''
def calculate_effective_armor(defender: Champion, attacker: Champion) -> float:
    armor = defender.armor

    #Percentage penetration
    armor *= (1.0 - attacker.armor_pen_percent)

    #Flat penetration
    armor -= attacker.armor_pen_flat

    return armor

'''
Calculates physical damage multiplier depending on the armor stat

@params:
- armor: float = armor modifying damage multiplier

@returns
- float = damage multiplier depending on defenders armor (reducing physical damage)
'''
def physical_damage_multiplier(armor: float) -> float:
    if armor >= 0:

        return (100.0 / (100.0 + armor))

    return (2.0 - 100.0 / (100.0 - armor))

'''
Calculate expected basic attack damage

@params:
- attacker: Champion = champion dealing damage
- defender: Champion = champion taking damage

@returns
- float = damage against the defender after armor reduces damage
'''
def expected_auto_damage(attacker: Champion, defender: Champion) -> float:

    #Expected critical strike chance
    normal_probability = (1.0 - attacker.crit_chance)
    crit_probability = (attacker.crit_chance)

    #Raw damage based on AD multiplied by crit
    expected_raw_damage = (attacker.ad * (normal_probability + crit_probability * attacker.crit_damage))

    #Armor reduction of damage
    effective_armor = (calculate_effective_armor(defender, attacker))
    multiplier = (physical_damage_multiplier(effective_armor))

    return (expected_raw_damage * multiplier)

'''
Calculates free attack time champions with a range advantage get

@params:
- attacker: Champion = champion dealing damage
- defender: Champion = champion taking damage
- closing_speed: float = time it takes for the champion to close on the champion with ranged advantage
- maximum_delay: float = if closing time takes to long cap free attack time at 2

@returns:
- float = either maximum free attack time or calculated free_time
'''
def calculate_free_attack_time(attacker: Champion, defender: Champion, closing_speed: float = 400.0, maximum_delay: float = 2.0) -> float:
    range_difference = (attacker.attack_range - defender.attack_range)

    if range_difference <= 0:
        return 0.0

    free_time = (range_difference / closing_speed)

    return min(free_time, maximum_delay)

'''
Step through the procedure of dealing damage between Caitlyn and her opponents until one wins or the simulation times out

@params:
- caitlyn: Champion = Caitlyn champion in the simulation (agent)
- enemy: Champion = opposing champion configuration
- max_time: float = maximum timing (s) simulation can take place over
- dt: float = delta t represents discrete time step the simulation steps through

@returns:
- CombatResults = CombatResults class containing all of the saved information on the outcome of the simulation
'''
def simulate_combat(caitlyn: Champion, enemy: Champion, max_time: float = 15.0, dt: float = 0.05) -> CombatResult:
    caitlyn_hp = caitlyn.hp
    enemy_hp = enemy.hp

    caitlyn_attack_timer = 0.0
    enemy_attack_timer = 0.0

    caitlyn_attack_interval = (1.0 / caitlyn.attack_speed)

    enemy_attack_interval = (1.0 / enemy.attack_speed)

    enemy_delay = (calculate_free_attack_time(caitlyn, enemy))

    current_time = 0.0

    while current_time < max_time:

        #Caitlyn attack clock
        caitlyn_attack_timer += dt

        #Enemy attack clock
        if current_time >= enemy_delay:
            enemy_attack_timer += dt

        #Caitlyn attacks
        if (caitlyn_attack_timer >= caitlyn_attack_interval):

            damage = expected_auto_damage(caitlyn, enemy)

            enemy_hp -= damage

            #Lifesteal
            healing = (damage * caitlyn.lifesteal)

            caitlyn_hp = min(caitlyn.hp, caitlyn_hp + healing)

            caitlyn_attack_timer -= (caitlyn_attack_interval)

        #Enemy death check
        if enemy_hp <= 0:

            return CombatResult(winner="caitlyn", duration=current_time, caitlyn_hp_remaining=max(caitlyn_hp, 0.0), enemy_hp_remaining=0.0, caitlyn_start_hp=caitlyn.hp, enemy_start_hp=enemy.hp)

        #Enemy attakcs
        if (current_time >= enemy_delay and enemy_attack_timer >= enemy_attack_interval):
            damage = expected_auto_damage(enemy, caitlyn)

            caitlyn_hp -= damage

            enemy_attack_timer -= (enemy_attack_interval)

        #Caitlyn death check
        if caitlyn_hp <= 0:

            return CombatResult(winner="enemy", duration=current_time, caitlyn_hp_remaining=0.0, enemy_hp_remaining=max(enemy_hp, 0.0), caitlyn_start_hp=caitlyn.hp, enemy_start_hp=enemy.hp)

        current_time += dt

    #Neither champion dies
    return CombatResult(winner="timeout", duration=max_time, caitlyn_hp_remaining=max(caitlyn_hp, 0.0), enemy_hp_remaining=max(enemy_hp, 0.0), caitlyn_start_hp=caitlyn.hp, enemy_start_hp=enemy.hp)

'''
Convert a combat result into a scalar score

@params:
- result: CombatResult = CombatResult object storing the last combat
- max_time: float = maximum simulation combat time

@returns
- score: float = total combat score performance after applying reward function
- components: dict = dictionary of all the weighted components of reward function
'''
def calculate_combat_score(result: CombatResult, max_time: float = 15.0):

    #Fight outcome
    if result.winner == "caitlyn":
        outcome = 1.0

    elif result.winner == "enemy":
        outcome = -1.0

    else:
        outcome = 0.0

    #Kill speed
    if result.winner == "caitlyn":
        kill_speed = max(0.0, 1.0 - result.duration / max_time)

    else:
        kill_speed = 0.0

    #Survival
    survival = (result.caitlyn_hp_remaining / result.caitlyn_start_hp)

    #Damage progress
    damage_progress = (1.0 - result.enemy_hp_remaining / result.enemy_start_hp)

    survival = min(max(survival, 0.0), 1.0)

    damage_progress = min(max(damage_progress, 0.0), 1.0)

    score = (1.00 * outcome + 0.60 * kill_speed + 0.25 * survival + 0.15 * damage_progress)

    components = {"outcome": outcome, "kill_speed": kill_speed, "survival": survival, "damage_progress": damage_progress, "combat_score": score}

    return score, components

def evaluate_build(base_caitlyn: Champion, build, enemy: Champion, max_time: float = 15.0):

    caitlyn = apply_build(base_caitlyn, build)

    result = simulate_combat(caitlyn, enemy, max_time=max_time)

    score, components = (calculate_combat_score(result, max_time=max_time))

    return (score, result, components)