from planner import QLearning, RandomPlanner, CooperativePlanner, CompetitivePlanner
from agents import Agent
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

class Experiment:
    """
    Run the three types of experiments:
    - Random: agents use random moves only,
    - Cooperative: agents communicate and try to reach the goals together,
    - Competitive: agents do not communicate and try to reach their own goal as fast as possible. 
    """
    def __init__(self, planner, experiment_type):
        self.planner = planner
        self.type = experiment_type
        self.training_statistics = Statistics()
        self.testing_statistics = Statistics()

    def run_episode(self, env, agents, training):
        """
        Run the episode and collect statistics.
        """
        done = False
        total_reward = 0
        steps = 0
        MAX_STEPS = 200

        agent_collisions = 0

        first_goal = False
        first_agent = None


        while not done and steps < MAX_STEPS:
            for agent in agents:
                # Stop when both goals are reached
                if all(agent.position == agent.goal for agent in agents):
                    done = True
                    break

                # Agent stops moving when it reaches its goal
                if agent.position == agent.goal:
                    continue

                state = self.planner.get_state(agent, agents)
                action = self.planner.next_action(agent, env, agents)

                # Save the old position and calculate the new position
                old_position = agent.position
                x, y = old_position
                dx, dy = action

                agent.move(action)
                agent.observe(env)
                new_position = (x + dx, y + dy)

                next_state = self.planner.get_state(agent, agents)

                # Keep track of agent collisions
                agent_collision = False

                for other in agents:
                    if other != agent and other.position == agent.position:
                        agent_collision = True
                        agent_collisions += 1

                reached_goal = (agent.position == agent.goal)

                # Competitive agents get additional reward for reaching the goal first
                if reached_goal and not first_goal:
                    first_goal = True
                    first_agent = agent.name
                
                is_first_goal = (reached_goal and agent.name == first_agent)

                reward = self.reward(
                    agent_collision, 
                    old_position,
                    agent.position,
                    agent.goal,
                    reached_goal, 
                    is_first_goal,
                    agents
                    )
                next_actions = self.planner.valid_actions(agent, env, agents)

                # Only update Q-table while training
                if training:
                    if hasattr(self.planner, "update"):
                        self.planner.update(
                            state,
                            action,
                            reward,
                            next_state,
                            next_actions
                        )
                total_reward += reward
            
            steps += 1

        # Exit if all goals are reached
        done = all(a.position == a.goal for a in agents)

        success = done

        # Save collected statistics
        stats = self.training_statistics if training else self.testing_statistics
        stats.add_episode(
            reward = total_reward,
            steps = steps,
            agent_collisions = agent_collisions,
            success = success
        )

    def train(self, environments, episodes):
        """
        Train the agents and update the Q-table. 
        """
        if isinstance(self.planner, RandomPlanner):
            return

        for episode in range(episodes):
            print(f"Running episode {episode} out of {episodes}")
            for env in environments:
                agents = env.create_agents()
                self.run_episode(env, agents, training = True)
            self.planner.epsilon = max(0.05, self.planner.epsilon * 0.995)

    def test(self, environments):
        """
        Test the agents without updating the Q-table. 
        """
        if hasattr(self.planner, "epsilon"):
            self.planner.epsilon = 0

        for env in environments:
            agents = env.create_agents()
            self.run_episode(env, agents, training = False)
        
        return self.testing_statistics


    def reward(self, agent_collision, old_position, new_position, goal, reached_goal, first_goal, agents):
        """
        Gives agents penalties and rewards:
        - -5 for each timestep,
        - -20 for each agent collision,
        - +-5 * the distance to the the goal,
        - +300 per goal reached in the Random experiment,
        - +600 once both goals are reached in the Cooperative experiment,
        - +500 for the first agent to reach the goal  in the Competitive experiment,
        - +100 for the second agent to reach the goal in the Competitive experiment.
        """
        reward = -3

        if agent_collision:
            reward -= 20

        # Add reward for getting closer to the goal
        old_distance = abs(old_position[0] - goal[0]) + abs(old_position[1] - goal[1])
        new_distance = abs(new_position[0] - goal[0]) + abs(new_position[1] - goal[1])

        # Add reward/penalty based on distance to the goal
        reward += 5 * (old_distance - new_distance)

        if self.type == "Random":
            if reached_goal:
                reward += 300

        elif self.type == "Cooperative":
            if first_goal and reached_goal:
                reward += 600

        elif self.type == "Competitive":
            if first_goal:
                reward += 500
            elif reached_goal:
                reward += 100

        return reward


class Statistics:
    """
    Collect statistics to compare the different agents' performance.
    """
    def __init__(self):
        self.episodes = 0
        self.successes = 0
        
        self.steps = []
        self.agent_collisions = []        
        self.rewards = []
        self.episode_lengths = []

    def add_episode(
        self,
        reward,
        steps,
        agent_collisions,
        success
    ):
        self.episodes += 1

        if success:
            self.successes += 1

        self.rewards.append(reward)
        self.steps.append(steps)
        self.agent_collisions.append(agent_collisions)


class Results:
    """
    Visualizes the results.
    """
    def plot(self, results, window = 10):
        plt.figure(figsize = (10, 5))

        for name, stats in results.items():
            rewards = np.array(stats.rewards)
            plt.plot(rewards, alpha = 0.25, linewidth = 1, label = f"{name} raw")
            
            if len(rewards) >= window:
                smooth = np.convolve(
                    rewards,
                    np.ones(window) / window,
                    mode = "valid"
                )
                plt.plot(smooth, linewidth = 2, label = f"{name} moving avg")
            else:
                plt.plot(rewards, label = name)

        plt.xlabel("Episode")
        plt.ylabel("Reward")
        plt.title("Training Reward")
        plt.legend()
        plt.grid(True)
        plt.show()

    def summary(self, results):
        rows = []

        for name, stats in results.items():
            rows.append({
                "Planner": name,
                "Episodes": stats.episodes,
                "Success Rate": stats.successes / stats.episodes if stats.episodes > 0 else 0,
                "Avg Reward": sum(stats.rewards) / len(stats.rewards),
                "Avg Steps": sum(stats.steps) / len(stats.steps),
                "Avg Agent Collisions": sum(stats.agent_collisions) / len(stats.agent_collisions)
            })

        df = pd.DataFrame(rows)
        print(df)
        return df
