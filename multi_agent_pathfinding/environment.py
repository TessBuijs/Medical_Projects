from agents import Agent

class Environment:
    """
    Load the environment from a .txt file and create a grid that includes walls, free spaces, agents, and goals. 
    """
    def __init__(self, filename):
        self.grid = []
        self.walls = set()
        self.agents = {}
        self.goals = {}

        self.load(filename)

    def load(self, filename):
        """
        Load the grid file:
        - # are walls,
        - Uppercase letters are agents,
        - Lowercase letters are goals.
        """
        with open(filename) as f:
            lines = [line.rstrip("\n") for line in f]

        self.height = len(lines)
        self.width = len(lines[0])

        for y, line in enumerate(lines):
            row = []

            for x, char in enumerate(line):
                row.append(char)

                # Add wall coordinates
                if char == "#":
                    self.walls.add((x, y))

                # Add agent coordinates
                elif char.isupper():
                    self.agents[char] = (x, y)

                # Add goal coordinates
                elif char.islower():
                    self.goals[char.upper()] = (x, y)

            self.grid.append(row)

    def create_agents(self):
        """
        Creates agents that know:
        - Name,
        - Starting position,
        - Goal position.
        """
        agents = []

        for name, start in self.agents.items():
            goal = self.goals[name]
            agents.append(Agent(name, start, goal))

        return agents
       
    