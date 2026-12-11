'''
Author: Nicholas Boulos
Last Updated: 12/10/2026

This program defines all of the functions related to evaluating the RL policies and basline builds.
'''

import torch
import numpy as np
from brute_force import brute_force_best_build
from combat_sim import evaluate_build

'''
Predict legal actions using learned DQN policy

@params
- model: model = model policy being evaluated being evaluated
- obs: array = observation information
- env: env = gymnasium environment

@returns
- int = valid action
'''
def predict_best_valid_action_dqn(model, obs, env):
   

    obs_tensor, _ = model.policy.obs_to_tensor(obs)

    with torch.no_grad():
        q_values = model.q_net(obs_tensor)

    q_values = (q_values.cpu().numpy()[0])

    valid_actions = env.get_valid_actions()

    if len(valid_actions) == 0:
        raise RuntimeError("No valid actions remaining")

    return max(valid_actions, key=lambda action: q_values[action])

'''
Select the legal action with the highest PPO policy probability
@params
- model: model = model policy being evaluated being evaluated
- obs: array = observation information
- env: env = gymnasium environment

@returns
- int = valid action
'''
def predict_best_valid_action_ppo(model, obs, env):
    obs_tensor, _ = model.policy.obs_to_tensor(obs)

    with torch.no_grad():

        distribution = (model.policy.get_distribution(obs_tensor))

        logits = (distribution.distribution.logits.cpu().numpy()[0])

    valid_actions = env.get_valid_actions()

    if len(valid_actions) == 0:
        raise RuntimeError("No valid actions remaining")

    return max(valid_actions, key=lambda action: logits[action])

'''
Evaluates an RL policy

@params:
- model: model = model getting evaluated
- env: GymansiumEnvironment = gymnasium environment to be evaluated in
- algorithm: String = algorithm being evaluated
- training_seed: int = Random integer seed for training
- reset_seed: int = reset seed default 42

@returns:
- result: dict = results dictionary containing quantitative information about simulation
'''
def evaluate_rl_policy(model, env, algorithm, training_seed=None, reset_seed=42):
    algorithm = algorithm.upper()

    if algorithm not in {"DQN", "PPO"}:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    obs, reset_info = env.reset(seed=reset_seed)

    terminated = False
    truncated = False

    stage_scores = []
    stage_rewards = []
    build_sequence = []

    while not (terminated or truncated):
        if algorithm == "DQN":

            action = (predict_best_valid_action_dqn(model, obs, env))

        else:

            action = (predict_best_valid_action_ppo(model, obs, env))

        (obs, reward, terminated, truncated, info) = env.step(int(action))

        stage_rewards.append(float(reward))

        stage_scores.append(float(info["new_score"]))

        build_sequence.append(info["item_bought"])

    result = {
        "method": algorithm,

        "training_seed":
            training_seed,

        "opponent":
            reset_info["enemy"],

        "score":
            float(info["new_score"]),

        "winner":
            info["winner"],

        "ttk":
            (float(info["fight_time"]) if info["winner"] == "caitlyn" else np.nan),

        "fight_time":
            float(info["fight_time"]),

        "caitlyn_hp_remaining":
            float(info["caitlyn_hp_remaining"]),

        "enemy_hp_remaining":
            float(info["enemy_hp_remaining"]),

        "build":
            list(build_sequence),

        "stage_scores":
            list(stage_scores),

        "stage_rewards":
            list(stage_rewards),

        "average_stage_score":
            float(np.mean(stage_scores)),

        "cumulative_reward":
            float(np.sum(stage_rewards))
    }

    return result

'''
Evaluate an RL model against one fixed opponent

@params:
- model: model = model getting evaluated
- env: GymansiumEnvironment = gymnasium environment to be evaluated in
- opponent: Chammpion = opposing champion object
- algorithm: String = algorithm being evaluated
- training_seed: int = Random integer seed for training
- reset_seed: int = reset seed default 42

@returns:
- result: dict = results dictionary containing quantitative information about simulation
'''
def evaluate_rl_against_opponent(model, env, opponent, algorithm, training_seed=None, reset_seed=42):
    original_opponents = (env.opponents)

    try:
        env.opponents = [opponent]

        result = evaluate_rl_policy(model=model, env=env, algorithm=algorithm, training_seed=training_seed, reset_seed=reset_seed)

    finally:

        env.opponents = (original_opponents)

    return result

'''
Evaluate one trained RL model against every opponent independently

@params:
- model: model = model getting evaluated
- env: GymansiumEnvironment = gymnasium environment to be evaluated in
- opponent: lisit = list of opposing champion objects
- algorithm: String = algorithm being evaluated
- training_seed: int = Random integer seed for training
- reset_seed: int = reset seed default 42

@returns:
- results: list = list of results dictionary containing quantitative information about simulation
'''
def evaluate_rl_all_opponents(model, env, opponents, algorithm, training_seed=None, reset_seed=42,):

    results = []

    for opponent in opponents:

        result = (evaluate_rl_against_opponent(model=model, env=env, opponent=opponent, algorithm=algorithm, training_seed=training_seed, reset_seed=reset_seed))

        results.append(result)

    return results

'''
Calculate absolute and relative regret

@params:
- score: float = model score
- oracle_score: float = oracle's score to compare model to

@return
dict = relative regret and regret
'''
def calculate_regret(score, oracle_score):
    
    absolute_regret = (oracle_score - score)

    if oracle_score == 0:

        relative_regret = np.nan

    else:

        relative_regret = (absolute_regret / abs(oracle_score))

    return {
        "regret":
            float(absolute_regret),

        "relative_regret":
            float(relative_regret)
    }

'''
Evaluate policy of randomly selected items against opponents in the training environment

@params:
- env: GymansiumEnvironment = gymnasium environment to be evaluated in
- opponent: Chammpion = opposing champion object
- epsidoes: int = episodes for random policy to be evaluated with
- seed: int = random seed for reproduceability

@returns:
- results: dict = dictionary containing results scores
'''
def evaluate_random_policy(env, opponent, n_episodes=1000, seed=42):
    results = []

    original_opponents = env.opponents
    env.opponents = [opponent]

    rng = np.random.default_rng(seed)

    try:
        for episode in range(n_episodes):

            obs, reset_info = env.reset(seed=seed + episode)

            terminated = False
            truncated = False

            stage_scores = []
            stage_rewards = []
            build_sequence = []

            while not (terminated or truncated):

                valid_actions = (env.get_valid_actions())

                action = int(rng.choice(valid_actions))

                (obs, reward, terminated, truncated, info) = env.step(action)

                stage_rewards.append(float(reward))

                stage_scores.append(float(info["new_score"]))

                build_sequence.append(info["item_bought"])

            results.append({
                "method": "Random",
                "training_seed": None,
                "evaluation_seed": seed + episode,
                "opponent": reset_info["enemy"],

                "score": float(info["new_score"]),

                "winner": info["winner"],

                "ttk": (float(info["fight_time"]) if info["winner"] == "caitlyn" else np.nan),

                "fight_time": float(info["fight_time"]),

                "caitlyn_hp_remaining": float(info["caitlyn_hp_remaining"]),

                "enemy_hp_remaining": float(info["enemy_hp_remaining"]),

                "build": list(build_sequence),

                "stage_scores": list(stage_scores),

                "stage_rewards": list(stage_rewards),

                "average_stage_score": float(np.mean(stage_scores)),

                "cumulative_reward": float(np.sum(stage_rewards)),
            })

    finally:
        env.opponents = original_opponents

    return results
'''
Evaluate popular build against opponent

@params:
- base_caitlyn: Champion = base champion feature vector for caitlyn
- items: list = items vector
- opponent: Champion = opposing champion feature vector
- popular_build_names: list = list of strings containing item names for the popular build
- max_time: float = max simulation time

@returns
- dictionary containing evaluation scores
'''
def evaluate_popular_build(base_caitlyn, items, opponent, popular_build_names, max_time=15.0):
    item_lookup = {item.name: item for item in items}

    build = [item_lookup[name] for name in popular_build_names]

    score, result, components = (evaluate_build(base_caitlyn, build, opponent, max_time=max_time))

    return {
        "method": "Popular",
        "training_seed": None,
        "evaluation_seed": None,

        "opponent": opponent.name,

        "score": float(score),

        "winner": result.winner,

        "ttk": (float(result.duration) if result.winner == "caitlyn" else np.nan),

        "fight_time": float(result.duration),

        "caitlyn_hp_remaining": float(result.caitlyn_hp_remaining),

        "enemy_hp_remaining": float(result.enemy_hp_remaining),

        "build": [item.name for item in build],

        "stage_scores": None,
        "stage_rewards": None,
        "average_stage_score": None,
        "cumulative_reward": None,

        "reward_components": components
    }

'''
Evaluate oracle build against opponent

@params:
- base_caitlyn: Champion = base champion feature vector for caitlyn
- items: list = items vector
- opponent: Champion = opposing champion feature vector
- build_sizse: int = maximum amount of items in build
- max_time: float = max simulation time

@returns
- dictionary containing evaluation scores
'''
def evaluate_oracle(base_caitlyn, items, opponent, build_size=6, max_time=15.0):
    (oracle_build, oracle_score, oracle_result, oracle_components) = brute_force_best_build(base_caitlyn=base_caitlyn, items=items, enemy=opponent, build_size=build_size, max_time=max_time)

    return {
        "method": "Oracle",
        "training_seed": None,
        "evaluation_seed": None,

        "opponent": opponent.name,

        "score": float(oracle_score),

        "winner": oracle_result.winner,

        "ttk": (float(oracle_result.duration) if oracle_result.winner == "caitlyn" else np.nan),

        "fight_time": float(oracle_result.duration),

        "caitlyn_hp_remaining": float(oracle_result.caitlyn_hp_remaining),

        "enemy_hp_remaining": float(oracle_result.enemy_hp_remaining),

        "build": [item.name for item in oracle_build],

        "stage_scores": None,
        "stage_rewards": None,
        "average_stage_score": None,
        "cumulative_reward": None,

        "reward_components": oracle_components
    }

'''
This function just combines evaluating all the baseline functions
'''
def evaluate_baselines_all_opponents(env, base_caitlyn, items, opponents, popular_build_names, random_episodes=1000, build_size=6, max_time=15.0, random_seed=42):
    results = []

    for opponent in opponents:

        random_results = (evaluate_random_policy(env=env, opponent=opponent, n_episodes=random_episodes, seed=random_seed))

        results.extend(random_results)

        results.append(evaluate_popular_build(base_caitlyn=base_caitlyn, items=items, opponent=opponent, popular_build_names=popular_build_names, max_time=max_time))

        results.append(evaluate_oracle(base_caitlyn=base_caitlyn, items=items, opponent=opponent, build_size=build_size, max_time=max_time))

    return results

'''
Evaluates the combat score as build progresses

@params:
- base_caitlyn: Champion = base champion feature vector for caitlyn
- build_sizse: int = maximum amount of items in build
- opponent: Champion = opposing champion feature vector
- items: list = items vector
- max_time: float = max simulation time

@returns
- rows: list = list of dictionaries containing evaluation information
'''
def evaluate_build_progression(base_caitlyn, opponent, build_names, items, max_time=15.0):
    lookup = {item.name: item for item in items}

    rows = []
    build = []
    cumulative_gold = 0

    for position, name in enumerate(build_names, start=1):
        item = lookup[name]

        build.append(item)
        cumulative_gold += item.cost

        score, result, components = evaluate_build(base_caitlyn, build, opponent, max_time=max_time)

        rows.append({
            "method": "Popular",
            "opponent": opponent.name,
            "item_number": position,
            "item": name,
            "item_cost": item.cost,
            "cumulative_gold": cumulative_gold,
            "stage_score": score
        })

    return rows