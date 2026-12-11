# Reinforcement Learning Applications in League of Legends Build Optimization
## Project Overview and Objectives
LoL itemization is a sequential decision-making problem. Players purchase items over the course of the game which increase the combat effectiveness while decreasing their gold. The purchasing of an item will also consume on of 6 item slots available to a player and can change the value of the next item purchased. In addition to these constraints, the correct purchase choice is conditional on the opposing players champion combat stats (such as armor). 

This project seeks to answer the question: can a reinforcement learning agent learn a strong context-dependent item selections based on opposing character configurations which can achieve high simulated combat performance? This project uses a custom Gymnasium environment where a reinforcement learning agent chooses six items specific to the character Caitlyn against varying opponent conditions using two different RL approaches to answer this question.

## Project Structure
```
RLProject/
├── README.md
├── requirements.txt
├── analysis.ipynb
├── config.py
├── champ_stats.py
├── items.py
├── opponents.py
├── combat_sim.py
├── build_env.py
├── brute_force.py
├── evaluation.py
└── Results/
    ├── convergence_curve.png
    ├── combat_score_comparison.png
    ├── oracle_regret.png
    ├── ttk_commparison.png
    ├── armor_tank_build_progression.png
    └── gold_efficiency.png
```
## Replication Instructions
### Dependencies and Installation Instructions
All dependencies required for this project to function are listed in requirements.txt. Please run the following command or ensure that your environmeent has them installed before attempting to run any of the project files.

```
pip install -r requirements.txt
```
### Replicating Training and Evaluation
All evaluation functions are located in `evaluation.py` if attempting to extend or reproduce the experiment outside of the interactive jupyter notebook use the evaluation functions offered in this file. The `config.py`, `items.py`, `champ_stats.py`, and `opponents.py` files configure the global experimental champion features and experimental parameters and should be used as templates for experimental extensions or for result replication. All results can be replicated through the `analysis.ipynb` notebook following the markdown instructions there.
### Reproducing Figures
All figures are produced in the file `analysis.ipynb` and can be reproduced by following the markdown steps in the notebook.
## Simulation Assumptions and Limitations
Due to the semester scope of the project, there are many limitations associated with the assumptions that were necessary for the project. One of the most important limitations is item passive omission. Items in LoL have powerful abilities outside of stat augmentation that can increase the stats they give or even revive the player in some cases. To evaluate this would require some abilities to be functioning in the environment, so to remain fair in comparisons all item passives were omitted. However, this limits the findings because some items may be undervalued when compared with actual gameplay.

Another limitation to do with scope is the implementation of 1v1 combat with only basic attacks. LoL is a game played with 5 players on both teams not in 1v1 combat simulations, and each of their characters would have 5 abilities per player. This would cause the scope to expand beyond the available time because at minimum each team would require 25 unique abilities to be included in the simulation of combat. Each of these combinations of abilities can also have interactions with other characters and items that require implementation of micro-mechanics (for example, movement) that would be better modeled by a headless game server.

Another limitation is the restricted number of champion and opponent configurations. The agents were trained and evaluated against the same four synthetic opponent archetypes. The results demonstrate context-dependent optimization within the defined environment rather than generalization to unseen champion configurations. Future experiments could evaluate RL policies against previously unseen combinations of defensive and offensive stats to determine their ability to generalize beyond the training distribution.

Finally, an important component of LoL is the incremental advantage of gaining gold around the map. However, there are strategies to gaining that gold and spending it over the course of the game that would require an entire model of the game to have an effective gold budget. For this project gold efficiency was analyzed but not included as a learning signal for the agents.
