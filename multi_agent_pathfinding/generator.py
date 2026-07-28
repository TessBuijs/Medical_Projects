import random
from pathlib import Path
from collections import deque

class Generator:
    WALL_PROBABILITY = 0.25

    def connected(grid):
        """
        Checks if the free spaces are reachable. 
        """
        height = len(grid)
        width = len(grid[0])

        # Free spaces do not contain "#"
        free = [
            (x, y)
            for y in range(height)
            for x in range(width)
            if grid[y][x] != "#"
        ]

        if not free:
            return False

        # Explore the free spaces
        start = free[0]
        queue = deque([start])
        visited = {start}

        # Check if every free space is reachable to prevent impossible environments.
        while queue:
            x, y = queue.popleft()

            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = x + dx, y + dy

                if 0 <= nx < width and 0 <= ny < height:
                    if grid[ny][nx] != "#" and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny))
                        
        return (len(visited)) == len(free)
    
    def generate(self):
        """
        Randomly generate 10 by 10 environments. 
        """
        width = 8
        height = 8
        while True:
            grid = []

            for y in range(height):
                row = []
                for x in range(width):
                    # Border is always walls
                    if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                        row.append("#")
                    else:
                        # Add random walls
                        if random.random() < Generator.WALL_PROBABILITY:
                            row.append("#")
                        else:
                            row.append(".")
                grid.append(row)
            
            # Check if the environment is valid
            if Generator.connected(grid):
                return grid
            
    def place_agents(self, grid):
        """
        Place the agents and goals in random places in the environment. 
        """
        # Add all free spots to a list
        free = [
            (x, y)
            for y, row in enumerate(grid)
            for x, cell in enumerate(row)
            if cell == "."
        ]

        # Choose 4 random places for the agents and goals
        positions = random.sample(free, 4)

        ax, ay = positions[0]
        bx, by = positions[1]
        agx, agy = positions[2]
        bgx, bgy = positions[3]

        grid[ay][ax] = "A"
        grid[bx][by] = "B"
        grid[agy][agx] = "a"
        grid[bgy][bgx] = "b"

        return grid

    def save(self, grid, filename):
        """
        Save the generated environments. 
        """
        folder = Path("generated_environments")
        folder.mkdir(exist_ok = True)

        path = folder / filename

        with open(path, "w") as f:
            for row in grid:
                f.write("".join(row) + "\n")


generator = Generator()

for i in range(100):
    grid = generator.generate()
    grid = generator.place_agents(grid)
    generator.save(grid, f"map_{i:03}.txt")