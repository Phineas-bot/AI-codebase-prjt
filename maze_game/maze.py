"""Maze data structure and rendering helpers."""
from __future__ import annotations

from typing import List, Tuple

import pygame

from utils import ColorPalette, PALETTE

Coord = Tuple[int, int]
Grid = List[List[int]]

DEFAULT_GRID: Grid = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1],
    [1, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1],
    [1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


class Maze:
    """Represents a grid maze with drawing helpers."""

    __slots__ = ("grid", "rows", "cols", "cell_size", "start", "goal")

    def __init__(
        self,
        grid: Grid | None = None,
        *,
        cell_size: int = 40,
        start: Coord | None = None,
        goal: Coord | None = None,
    ) -> None:
        self.grid = [row[:] for row in (grid or DEFAULT_GRID)]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.cell_size = cell_size
        self.start = start or (1, 1)
        self.goal = goal or (self.rows - 2, self.cols - 2)
        self._validate_cell(self.start)
        self._validate_cell(self.goal)

    def inside_bounds(self, cell: Coord) -> bool:
        row, col = cell
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_walkable(self, cell: Coord) -> bool:
        row, col = cell
        return self.inside_bounds(cell) and self.grid[row][col] == 0

    def neighbors(self, cell: Coord) -> list[Coord]:
        row, col = cell
        candidates = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
        return [pos for pos in candidates if self.is_walkable(pos)]

    def draw(self, surface: pygame.Surface, palette: ColorPalette = PALETTE) -> None:
        """Render the base maze walls and ground."""

        for row in range(self.rows):
            for col in range(self.cols):
                rect = pygame.Rect(
                    col * self.cell_size,
                    row * self.cell_size,
                    self.cell_size,
                    self.cell_size,
                )
                color = palette.path if self.grid[row][col] == 0 else palette.wall
                pygame.draw.rect(surface, color, rect)

        pygame.draw.rect(surface, palette.start, self._cell_rect(self.start))
        pygame.draw.rect(surface, palette.goal, self._cell_rect(self.goal))

    def _cell_rect(self, cell: Coord) -> pygame.Rect:
        row, col = cell
        return pygame.Rect(
            col * self.cell_size + 4,
            row * self.cell_size + 4,
            self.cell_size - 8,
            self.cell_size - 8,
        )

    def cell_center(self, cell: Coord) -> Tuple[int, int]:
        row, col = cell
        return (
            col * self.cell_size + self.cell_size // 2,
            row * self.cell_size + self.cell_size // 2,
        )

    def reset(self, *, start: Coord | None = None, goal: Coord | None = None) -> None:
        if start is not None:
            self._validate_cell(start)
            self.start = start
        if goal is not None:
            self._validate_cell(goal)
            self.goal = goal

    def _validate_cell(self, cell: Coord) -> None:
        if not self.is_walkable(cell):
            raise ValueError(f"Cell {cell} must be an open space inside the maze.")

    @property
    def pixel_size(self) -> Tuple[int, int]:
        return self.cols * self.cell_size, self.rows * self.cell_size
