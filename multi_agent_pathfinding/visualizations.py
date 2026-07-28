import pygame
from environment import Environment
from agents import Agent

AGENT_COLORS = {
    "A": {
        "agent": (255, 20, 216),      # Pink
        "goal": (245, 159, 230)       # Light Pink
    },
    "B": {
        "agent": (43, 166, 226),      # Blue
        "goal": (137, 214, 252)       # Light Blue
    },
}

TRAIL_COLORS = {
    "A": (249, 207, 242),             # Light light pink
    "B": (194, 230, 249),             # Light light blue
}

BOTH_VISITED = (194, 163, 222)        # Light light purple


class Visualizer:
    """
    Draw the environments, including walls, free spaces, agents, and goals. 
    """
    def __init__(self, width, height):
        pygame.init()
        self.TILE = 40
        self.font = pygame.font.SysFont(None, 22)
        self.screen = pygame.display.set_mode((width * self.TILE, height * self.TILE))

    def draw(self, env, agents):
        TILE = 40
        self.screen.fill("WHITE")

        # Draw grid
        for y in range(env.height):
            for x in range(env.width):
                rect = pygame.Rect(
                    x * TILE,
                    y * TILE,
                    TILE,
                    TILE
                )

                # Walls are black, free spaces are white
                if (x, y) in env.walls:
                    pygame.draw.rect(self.screen, "BLACK", rect)
                else:
                    pygame.draw.rect(self.screen, "WHITE", rect)
                    pygame.draw.rect(self.screen, "GRAY", rect, 1)
      
        
        # Add trails for visted spaces
        visited_by = {}

        for agent in agents:
            for cell in agent.visited:
                if cell not in visited_by:
                    visited_by[cell] = []
                visited_by[cell].append(agent.name)

        for cell, visitors in visited_by.items():
            x, y = cell
            rect = pygame.Rect(
                x * TILE,
                y * TILE,
                TILE,
                TILE
            )

            if len(visitors) > 1:
                color = BOTH_VISITED 
            else:
                color = TRAIL_COLORS[visitors[0]]
            
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, "WHITE", rect, 1)

        # Draw goals
        for name, goal in env.goals.items():
            gx, gy = goal

            pygame.draw.circle(
                self.screen,
                AGENT_COLORS[name]["goal"],
                (gx * TILE + TILE // 2,
                gy * TILE + TILE // 2),
                TILE // 3
            )

        # Draw agents      
        for agent in agents:
            ax, ay = agent.position

            pygame.draw.circle(
                self.screen,
                AGENT_COLORS[agent.name]["agent"],
                (ax * TILE + TILE // 2,
                ay * TILE + TILE // 2),
                TILE // 3
            )

            # Add "A" and "B" labels on top of the agent circles for clarity
            label = self.font.render(agent.name, True, "WHITE")
            label_rect = label.get_rect(center=(ax * TILE + TILE // 2,
                                                ay * TILE + TILE // 2))
            self.screen.blit(label, label_rect)

        pygame.display.flip()