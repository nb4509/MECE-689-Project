'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

This program defines the class and functions for the custom gymnasium environment interface. Particularly, it defines the functions
for getting observations, resetting the environment, and stepping through the environmeent.
'''

import gymnasium as gym
from gymnasium import spaces

import numpy as np

from combat_sim import evaluate_build
from items import apply_build

class CaitlynBuildEnv(gym.Env):

    metadata = {"render_modes": []}
    '''
    Initialize class environment with needed variables

    @params:
    - self
    - items: list = list of item objects
    - opponents: list = list of champion objects
    - base_caitlyn: Champion = champion bject of Caitlyn
    - max_itemms: int = build limit
    - max_combat_time: float = combat time of the simulation
    '''
    def __init__(self, items, opponents, base_caitlyn, max_items=6, max_combat_time=15.0):

        super().__init__()
        self.max_episode_steps = 20
        self.steps = 0

        #Caitlyn Stats and Items
        self.items = items
        self.opponents = opponents
        self.base_caitlyn = (base_caitlyn)

        #Simulation Variables
        self.max_items = max_items
        self.max_combat_time = (max_combat_time)

        #Inittialize action space as discrete space of length for each item
        self.action_space = (spaces.Discrete(len(items)))

        #Initialize observation space as shape of base stats + items
        self.base_state_size = 18

        self.observation_space = (spaces.Box(low=0.0, high=1.0, shape=(self.base_state_size + len(items),), dtype=np.float32))

        self.build = []

        self.enemy = None

        self.current_score = 0.0

        self.current_result = None

        self.current_components = None

    '''
    This function resets the environment when called after episode is finished

    @params:
    - self
    - seed: int = Random seed
    
    @returns:
    - observation: tuple = observation tuple returned after getting an observation
    - info: dict = emmpty info dictionary after reset
    '''
    def reset(self, seed=None, options=None):

        super().reset(seed=seed)

        self.steps = 0                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                
        self.build = []

        enemy_index = (self.np_random.integers(0, len(self.opponents)))

        self.enemy = (self.opponents[enemy_index])

        (self.current_score, self.current_result, self.current_components) = evaluate_build(self.base_caitlyn, self.build, self.enemy, max_time=self.max_combat_time)

        observation = (self._get_observation())

        info = {"enemy":self.enemy.name, "current_score":self.current_score, "build": []}

        return observation, info

    '''
    This function returns a boolean if the action is valid or not
    @params:
    - self
    - action: int = item integer that is being chosen to purchase

    @returns:
    - boolean
    '''
    def _valid_purchase(self, action):

        if action < 0:
            return False

        if action >= len(self.items):
            return False

        item = self.items[action]

        # Can't buy the same item twice
        if item in self.build:
            return False

        # Can't exceed max build size
        if len(self.build) >= self.max_items:
            return False

        # Can't buy two items from the same restricted group
        if item.item_group is not None:
            for owned_item in self.build:
                if owned_item.item_group == item.item_group:
                    return False

        return True

    def get_valid_actions(self):

        return [
            action
            for action
            in range(len(self.items))
            if self._valid_purchase(action)
        ]

    '''
    Gets observation from the environment by applying item to Caitlyn's base stats and updating item vector

    @params:
    - self

    @returns:
    - observation: array = observation space
    '''
    def _get_observation(self):

        #Apply Build
        caitlyn = apply_build(self.base_caitlyn, self.build)

        #Initialize owned item vector
        owned_items = np.zeros(len(self.items), dtype=np.float32)

        #For items in build add to owned items vector
        for item in self.build:
            index = self.items.index(item)
            owned_items[index] = 1.0

        #Env Features
        base_features = np.array(
            [
                #Caitly Features
                caitlyn.hp / 5000.0,

                caitlyn.ad / 500.0,

                caitlyn.attack_speed / 3.0,

                caitlyn.armor / 400.0,

                caitlyn.magic_resist / 300.0,

                caitlyn.crit_chance,

                caitlyn.crit_damage / 3.0,

                caitlyn.armor_pen_flat / 100.0,

                caitlyn.armor_pen_percent,

                caitlyn.lifesteal,

                caitlyn.attack_range / 700.0,

                #Enemy Features

                self.enemy.hp / 6000.0,

                self.enemy.ad / 500.0,

                self.enemy.attack_speed / 3.0,

                self.enemy.armor / 400.0,

                self.enemy.magic_resist / 300.0,

                self.enemy.attack_range / 700.0,

                #Current Build State
                (self.max_items - len(self.build)) / self.max_items
            ], dtype=np.float32)

        observation = np.concatenate([base_features, owned_items])

        return np.clip(observation, 0.0, 1.0)

    '''
    Chooses a purchase then gets the observation and evaluates the build before updating the environment

    @params:
    - self
    - action: int = item that will be purchased from action space

    @returns:
    - observation: tuple = observation information such as reward, performance, and environment details
    '''
    def step(self, action):

        #Check if action is valid
        if not self._valid_purchase(action):
            return (self._get_observation(), -0.25, False, True, {"invalid_action": True, "attempted_item": self.items[action].name})

        #Previous Performance
        old_score = (self.current_score)

        #Purchase Item
        item = (self.items[action])
        self.build.append(item)

        #Evaluate build after purchase

        (new_score, result, components) = evaluate_build(self.base_caitlyn, self.build, self.enemy, max_time=self.max_combat_time)

        #Reward ater simulation
        reward = (new_score - old_score)

        #Update environment
        self.current_score = (new_score)
        self.current_result = (result)
        self.current_components = (components)

        #Termination
        terminated = (len(self.build) >= self.max_items)

        if not terminated:
            if len(self.get_valid_actions()) == 0:
                terminated = True

        truncated = False

        
        #Evaluation Info
        info = {
            "invalid_action":False,

            "item_bought":item.name,

            "purchase_number":len(self.build),

            "old_score":old_score,

            "new_score":new_score,

            "reward":reward,

            "winner":result.winner,

            "fight_time":result.duration,

            "caitlyn_hp_remaining":result.caitlyn_hp_remaining,

            "enemy_hp_remaining":result.enemy_hp_remaining,

            "reward_components":components,

            "build": [x.name for x in self.build]
        }

        return (self._get_observation(), reward, terminated, truncated, info)