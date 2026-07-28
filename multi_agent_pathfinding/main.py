from environment import Environment
from agents import Agent
from visualizations import Visualizer
from planner import RandomPlanner, CooperativePlanner, CompetitivePlanner
from experiments import Experiment, Results
from pathlib import Path
import time
import pygame

training_envs = [
    Environment(str(f)) 
    for f in Path("generated_environments").glob("*.txt")
    ]
testing_envs = [
    Environment(str(f)) 
    for f in Path("testing_environments").glob("*.txt")
    ]
    
plotter = Results()

experiments = [
    ("Cooperative", CooperativePlanner()),
    ("Competitive", CompetitivePlanner()),
    ("Random", RandomPlanner())
]

training_results = {}
testing_results = {}
trained_planners = {}

# Main loop
for name, planner in experiments:
    exp = Experiment(planner, name)

    # Learning
    exp.train(training_envs, episodes = 10000)
    training_results[name] = exp.training_statistics

    # Evaluation
    exp.test(testing_envs)
    testing_results[name] = exp.testing_statistics

    # Save the trained models
    trained_planners[name] = planner


def visualize_run(env, planner):
    """
    Use pygame to visualize one test run for each experiment type. 
    """
    pygame.init()

    agents = env.create_agents()
    visualizer = Visualizer(env.width, env.height)
    old_epsilon = None
    if hasattr(planner, "epsilon"):
        old_epsilon = planner.epsilon
        planner.epsilon = 0
    done = False
    
    while not done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True

        # Stop when both goals are reached
        if all(a.position == a.goal for a in agents):
            break
        
        for agent in agents:
            # Agent stops when goal is reached
            if agent.position == agent.goal:
                continue 

            action = planner.next_action(agent, env, agents)
            x, y = agent.position
            dx, dy = action
            new_pos = (x + dx, y + dy)

            if new_pos not in env.walls:
                time.sleep(0.1)
                agent.move(action)
            agent.observe(env)

        visualizer.draw(env, agents)

    # Restore epsilon
    if old_epsilon is not None:
        planner.epsilon = old_epsilon
    pygame.quit()

plotter.plot(training_results, window = 10)
plotter.summary(testing_results)

demo_env = Environment("testing_environments/8x8_environment_warehouse.txt")

# Show a demo run for each (trained) planner
for name, planner in trained_planners.items():
    print(f"Showing {name} planner: ")
    visualize_run(Environment("testing_environments/8x8_environment_warehouse.txt"), planner)