"""Entry point for the Maze AI playground."""
from __future__ import annotations

import sys
from typing import Callable, Optional

import pygame

from ga_solver import GASolution, GeneticAlgorithmSolver
from maze import Maze
from player import Player
from search import SearchAnimator, SearchResult, astar, bfs, dfs
from utils import PALETTE, draw_cells, draw_path, render_text_block, save_screenshot

CELL_SIZE = 40
HUD_WIDTH = 260
FPS = 60
COLOR = PALETTE


class GameState:
    def __init__(self) -> None:
        self.maze = Maze(cell_size=CELL_SIZE)
        self.player = Player(self.maze)
        width, height = self.maze.pixel_size
        self.screen = pygame.display.set_mode((width + HUD_WIDTH, height))
        pygame.display.set_caption("AI Maze Lab")
        self.clock = pygame.time.Clock()
        self.search_animator: Optional[SearchAnimator] = None
        self.search_result: Optional[SearchResult] = None
        self.search_label: str = ""
        self.ga_solution: Optional[GASolution] = None
        self.info_lines: list[str] = []
        self._warned_no_path = False

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    running = self._handle_key(event.key)
            self._update(dt)
            self._draw()
        pygame.quit()
        sys.exit(0)

    def _handle_key(self, key: int) -> bool:
        if key == pygame.K_ESCAPE:
            return False
        moves = {
            pygame.K_UP: (-1, 0),
            pygame.K_DOWN: (1, 0),
            pygame.K_LEFT: (0, -1),
            pygame.K_RIGHT: (0, 1),
        }
        if key in moves:
            self.player.move(moves[key])
            return True
        if key == pygame.K_r:
            self.player.reset()
            return True
        if key == pygame.K_b:
            self._start_search("BFS", bfs)
            return True
        if key == pygame.K_d:
            self._start_search("DFS", dfs)
            return True
        if key == pygame.K_a:
            self._start_search("A*", astar)
            return True
        if key == pygame.K_g:
            self._run_ga()
            return True
        if key == pygame.K_F12:
            path = save_screenshot(self.screen)
            self.info_lines = [f"Screenshot stored at {path.name}"]
            return True
        return True

    def _start_search(
        self,
        label: str,
        algorithm: Callable[[Maze, tuple[int, int], tuple[int, int]], SearchResult],
    ) -> None:
        result = algorithm(self.maze, self.player.position, self.maze.goal)
        self.search_result = result
        self.search_label = label
        self.search_animator = SearchAnimator(result.frames)
        self.search_animator.start()
        self._warned_no_path = False
        self.info_lines = [
            f"{label} visited {len(result.visited_nodes)} nodes",
            f"Path length: {len(result.path) if result.path else 'n/a'}",
        ]

    def _run_ga(self) -> None:
        solver = GeneticAlgorithmSolver()
        self.ga_solution = solver.solve(self.maze, self.player.position, self.maze.goal)
        reached = "reached goal" if self.ga_solution.path and self.ga_solution.path[-1] == self.maze.goal else "partial"
        self.info_lines = [
            "Genetic Algorithm",
            f"Best fitness: {self.ga_solution.fitness:.1f}",
            f"Generations: {self.ga_solution.generations}",
            f"Status: {reached}",
        ]

    def _update(self, dt: float) -> None:
        if self.search_animator:
            self.search_animator.update(dt)
            if (
                not self.search_animator.active
                and self.search_result
                and not self.search_result.path
                and not self._warned_no_path
            ):
                self.info_lines.append("Goal unreachable from current start.")
                self._warned_no_path = True

    def _draw(self) -> None:
        self.screen.fill(COLOR.background)
        play_surface = self.screen.subsurface((0, 0, *self.maze.pixel_size))
        self.maze.draw(play_surface)

        frame = self.search_animator.frame() if self.search_animator else None
        if frame:
            draw_cells(play_surface, frame.visited, COLOR.visited, self.maze.cell_size)
            draw_cells(play_surface, frame.frontier, COLOR.frontier, self.maze.cell_size)
            if frame.path:
                draw_path(play_surface, frame.path, COLOR.final_path, self.maze.cell_size)
        if self.ga_solution and self.ga_solution.path:
            draw_path(play_surface, self.ga_solution.path, COLOR.final_path, self.maze.cell_size, thickness=4)
        self.player.draw(play_surface)

        self._draw_sidebar()
        pygame.display.flip()

    def _draw_sidebar(self) -> None:
        width, height = self.maze.pixel_size
        sidebar = self.screen.subsurface((width, 0, HUD_WIDTH, height))
        sidebar.fill((24, 26, 31))
        lines = [
            "Controls:",
            "Arrow keys - Move",
            "R - Reset to start",
            "B - BFS visualization",
            "D - DFS visualization",
            "A - A* visualization",
            "G - GA solver",
            "F12 - Save screenshot",
            "",
            f"Player: {self.player.position}",
            f"Goal: {self.maze.goal}",
        ]
        lines.extend(["", "Status:"])
        lines.extend(self.info_lines or ["Idle"])
        render_text_block(sidebar, lines, (10, 10))


def main() -> None:
    pygame.init()
    pygame.font.init()
    GameState().run()


if __name__ == "__main__":
    main()
