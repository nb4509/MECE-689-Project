'''
Author: Nicholas Boulos
Last Upated: 12/10/20226

This program defines the functions for the brute force optimizer. Particularly it finds the list of best items
for an enemy and ensures the build is legal.
'''

from itertools import combinations

from combat_sim import evaluate_build

'''
This function takes in parameters of Caitlyn's base stats, the enemy, items, build size, and simulation time to find the
most optimal build for maximizing combat performance against a certain enemy.

@params:
- items: Takes list of Item objects
- build_size: int = amount of items available to build
- base_caitlyn: Champion = Champion object configured with Caitlyn's base stats
- enemy: Champion = Champion object configured for a certain opposing champion class's stats
- max_time: int = 15.0 (default) Max amount of time per fight before the fight terminates

@returns:
- best_build: list = list of Item objects that performs the best in evaluation
- best_score: float = total reward function output for the build
- best_result: float = resulting time to kill from the build
- best_components: 
'''
def brute_force_best_build(items, build_size, base_caitlyn, enemy, max_time=15.0,):

    #Initialize variables for storing best values
    best_score = float("-inf")
    best_build = None
    best_result = None
    best_components = None

    for build in combinations(items, build_size):
        #Skipping invalid builds
        if not is_valid_build(build):
            continue

        #Evaluate a build
        score, result, components = evaluate_build(base_caitlyn, list(build), enemy, max_time=max_time,)

        #If the score is greater than best score update best variables
        if score > best_score:
            best_score = score
            best_build = list(build)
            best_result = result
            best_components = components

    #Return the best variables
    return (best_build, best_score, best_result, best_components)
'''
This function receives a build and checks to ensure items that share a group are not
together in a build.

@params:
- build: list = list of item objects to check for invalid combinations

@returns:
- boolean
'''
def is_valid_build(build):

    #Seen groups
    seen_groups = set()

    #for each item in build check if it's in seeen groups then add that items group if it has one and has not been seen
    for item in build:

        if item.item_group is None:
            continue

        if item.item_group in seen_groups:
            return False

        seen_groups.add(item.item_group)

    return True