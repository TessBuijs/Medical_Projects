class Agent:
    """
    Agent that knows its name and starting position.
    Moves based on the planned action, and updates its mental map based on the observed surroundings.
    """
    def __init__(self, name, start, goal):
        self.name = name
        self.position = start
        self.goal = goal

        self.known_walls = set()
        self.known_free = set()
        self.known_goals = set()
        self.visited = set()

        self.path = []
        self.inbox = []
        self.outbox = []

        # Starting knowledge
        self.visited.add(start)
        self.known_free.add(start)

    def move(self, action):
        """
        Move the agent based on the chosen action.
        """
        dx, dy = action
        x, y = self.position
        new_position = (x + dx, y + dy)

        self.position = new_position

        # Add new places to memory
        self.visited.add(new_position)
        self.known_free.add(new_position)

    def observe(self, env, radius = 1):
        """
        Update the agent's mental map based on the observed surroundings.
        """
        x, y = self.position

        # Get new position
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy

                # Only view inside the map
                if nx < 0 or nx >= env.width:
                    continue
                if ny < 0 or ny >= env.height:
                    continue

                # Add walls and empty spaces
                if (nx, ny) in env.walls:
                    self.known_walls.add((nx, ny))
                else:
                    self.known_free.add((nx, ny))

                # Discover goals
                if (nx, ny) in env.goals.values():
                    self.known_goals.add((nx, ny))

    def send_map(self):
        """
        Allows the agent to send its discovered map to the other agent. 
        """
        message = {
            "sender": self.name,
            "type": "MAP",
            "walls": self.known_walls.copy(),
            "free": self.known_free.copy(),
            "goals": self.known_goals.copy()
        }

        self.outbox.append(message)

    def receive_message(self):
        """
        Enables incoming messages for the agent. 
        """
        for message in self.inbox:
            if message["type"] == "MAP":
                self.known_walls |= message["walls"]
                self.known_free |= message["free"]
                self.known_goals |= message["goals"]

        self.inbox.clear()
