# Multi Agent Pathfinding
This directory contains code to generate a multi agent pathfinding environment and run experiments.

## main.py
Contains code to run the experiments and visualizes one test run for each agent type. 

## generator.py
Generates random environments of any size (in this case 8x8) that contain 2 goals and 2 agents. 

## environment.py
Loads the environment from a .txt file and creates a grid that includes walls, free spaces, agents, and goals.

## agents.py
Contains functions that enable the agents to move, observe, and communicate.

## planner.py
The agent types, which include: cooperative agents, competitive agents, and random agents.

#### Cooperative Agents
These agents are able to communicate via the messaging function to share information about the environment. Q-learning and random exploration are used to navigate through the environment. 

#### Competitive Agents
These agents do not communicate and use Q-learning and random exploration to navigate through the environment.

#### Random Agents
These agents only use random movements. 

## experiments.py
Code to run the experiments with a given number of steps and episodes. Also contains the rewards and results functions. 

## visualizations.py
Visualizes the pygame environment for the test run. 

# Results
The obtained results are as follows:

| Planner       | Success Rate | Avg Reward | Avg Steps | Avg Agent Collisions |
| ------------- |:------------:|:----------:|:---------:|:--------------------:|
| Cooperative   | 0.923077     | 240.769231 | 81.615385 | 3.230769             |
| Competitive   | 0.769231     | 85.230769  | 100.846154| 4.384615             |
| Random        | 0.692308     | -73.384615 | 108.769231| 2.615385             |

The success rate on the 8x8 environments was highest for the cooperative agents, followed by the competitive agents. The random agents had the lowest success rate. The average steps follow the same pattern, although the difference between the number of steps for the competitive agents and the random agents is small. The agent collisions were lowest for the random agents, followed by the cooperative agents. The competitive agents had the most collisions, which is expected since they prioritize the goal. 

This suggests that cooperative agents that share information can outperform competitive and random agents in pathfinding experiments. 
