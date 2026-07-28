import random
import time
from collections import defaultdict

# Set of possible moves
MOVES = [
    (0, 1),     # Up
    (1, 0),     # Right
    (0, -1),    # Down
    (-1, 0)     # Left
]

class RandomPlanner:
    """
    Both agents only take random actions.
    """
    def get_state(self, agent, _):
        """
        Retrieve current state.
        """
        return agent.position, agent.goal
    
    def valid_actions(self, agent, env, agents):
        """
        Returns a list of valid actions.
        """
        possible_actions = []
        (x, y), (goal_x, goal_y) = self.get_state(agent, agents)

        for dx, dy in MOVES:
            nx = x + dx
            ny = y + dy

            if nx < 0 or nx >= env.width:
                continue

            if ny < 0 or ny >= env.height:
                continue

            if (nx, ny) in agent.known_walls:
                continue
            
            possible_actions.append((dx, dy))

        return possible_actions
    
    def next_action(self, agent, env, agents = None):
        """
        RandomPlanner does not learn, it only takes random movements.
        """
        possible_actions = self.valid_actions(agent, env, agents)
        
        if possible_actions:
            return random.choice(possible_actions)
        
        return (0, 0)
    
class QLearning:
    """
    Contains functions that enable Q-learning.
    """
    def __init__(self, alpha = 0.2, gamma = 0.95, epsilon = 0.2):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon

        # State -> Action values
        self.q = defaultdict(float)

    def get_state(self, agent, agents):
        """
        Retrieve current state:
        - The agent's position,
        - The agent's goal position,
        - The other agent.
        """
        others = tuple(sorted(a.position for a in agents if a != agent))
        
        return agent.position, agent.goal, others

    def valid_actions(self, agent, env, agents):
        """
        Returns a list of valid actions.
        """
        possible_actions = []
        (x, y), (goal_x, goal_y), _ = self.get_state(agent, agents)

        for dx, dy in MOVES:
            nx = x + dx
            ny = y + dy

            if nx < 0 or nx >= env.width:
                continue

            if ny < 0 or ny >= env.height:
                continue

            if (nx, ny) in env.walls:
                continue
            
            possible_actions.append((dx, dy))

        return possible_actions
        
    def next_action(self, agent, env, agents = None):
        """
        Explore randomly at a rate of epsilon.
        Otherwise, take the best possible action. 
        """
        actions = self.valid_actions(agent, env, agents)

        if not actions:
            return (0, 0)

        # Explore randomly
        if random.random() < self.epsilon:
            return random.choice(actions)
        
        state, goal, others = self.get_state(agent, agents)

        # Epsilon greedy action selection, eslect random from best choices to prevent up/down bias
        max_value = max(self.q[(state, a)] for a in actions)
        best_actions = [a for a in actions if self.q[(state, a)] == max_value]

        return random.choice(best_actions)
    
    def update(self, state, action, reward, next_state, next_actions):
        """
        Update the Q-table.
        """
        # Get the best next move
        best_next = max([self.q[(next_state, a)] for a in next_actions], default = 0)

        current = self.q[(state, action)]

        # Update the Q-table with the new values
        self.q[(state, action)] = current + self.alpha * (reward + self.gamma * best_next - current)

class CooperativePlanner(QLearning):
    """
    Agents communicate and both try to reach their respective goals.
    Uses the QLearning strategy.
    """
    def next_action(self, agent, env, agents):
        # Share the explored map with the other agent
        agent.send_map()

        for other in agents:
            if other != agent:
                other.inbox.extend(agent.outbox)

        # Receive communication from the other agent
        agent.receive_message()

        # Clear outbox
        agent.outbox.clear()

        actions = self.valid_actions(agent, env, agents)

        # Get a random or greedy action
        return super().next_action(agent, env, agents)

class CompetitivePlanner(QLearning):
    """
    Agents do not communicate and each try to reach their goal as fast as possible.
    Uses the QLearning strategy. 
    """
    def next_action(self, agent, env, agents = None):
        # Greedy policy
        return super().next_action(agent, env, agents)
    
    