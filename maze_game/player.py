"""Player entity with grid-based movement and collision detection."""
from __future__ import annotations

from typing import Tuple

import pygame

from maze import Maze
from utils import ColorPalette, PALETTE

Coord = Tuple[int, int]


class Player:
    """Grid-constrained avatar that can move by one cell per key press."""

    def __init__(
        self,
        maze: Maze,
        *,
        color: Tuple[int, int, int] | None = None,
    ) -> None:
        self.maze = maze
        self.color = color or PALETTE.player
        self.position: Coord = maze.start

    def reset(self) -> None:
        self.position = self.maze.start

    def move(self, delta: Coord) -> None:
        """Attempt to move by ``delta`` cells, respecting walls."""

        row, col = self.position
        target = (row + delta[0], col + delta[1])
        if self.maze.is_walkable(target):
            self.position = target

    def draw(self, surface: pygame.Surface) -> None:
        row, col = self.position
        rect = pygame.Rect(
            col * self.maze.cell_size + 8,
            row * self.maze.cell_size + 8,
            self.maze.cell_size - 16,
            self.maze.cell_size - 16,
        )
        pygame.draw.rect(surface, self.color, rect, border_radius=4)

    def at_goal(self) -> bool:
        return self.position == self.maze.goal
