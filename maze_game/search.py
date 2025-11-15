"""Graph search algorithms plus lightweight visualization helpers."""
from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Iterable, List, Sequence, Set, Tuple

from maze import Maze

Coord = Tuple[int, int]


@dataclass(frozen=True)
class SearchFrame:
    """Represents a single animation frame for search visualization."""

    visited: Set[Coord]
    frontier: Set[Coord]
    path: List[Coord]


@dataclass(frozen=True)
class SearchResult:
    """Container for algorithm outputs."""

    visited_nodes: List[Coord]
    path: List[Coord]
    frames: List[SearchFrame]


class SearchAnimator:
    """Time-based controller for iterating through search frames."""

    def __init__(self, frames: Sequence[SearchFrame], step_time: float = 0.06) -> None:
        self.frames = list(frames)
        self.step_time = step_time
        self._timer = 0.0
        self.index = 0
        self.active = False

    def start(self) -> None:
        self.index = 0
        self._timer = 0.0
        self.active = bool(self.frames)

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self._timer += dt
        if self._timer >= self.step_time:
            self._timer -= self.step_time
            self.index += 1
            if self.index >= len(self.frames):
                self.index = len(self.frames) - 1
                self.active = False

    def frame(self) -> SearchFrame | None:
        if not self.frames:
            return None
        return self.frames[self.index]


def bfs(maze: Maze, start: Coord | None = None, goal: Coord | None = None) -> SearchResult:
    """Breadth-first search that returns traversal metadata."""

    start = start or maze.start
    goal = goal or maze.goal

    queue: Deque[Coord] = deque([start])
    parents: Dict[Coord, Coord | None] = {start: None}
    visited: Set[Coord] = set()
    visited_order: List[Coord] = []
    frames: List[SearchFrame] = []

    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        visited_order.append(current)
        frames.append(_snapshot(visited, queue, []))
        if current == goal:
            break
        for neighbor in maze.neighbors(current):
            if neighbor in visited:
                continue
            if neighbor not in parents:
                parents[neighbor] = current
            if neighbor not in queue:
                queue.append(neighbor)

    path = _reconstruct_path(parents, goal)
    if path:
        frames.append(_snapshot(visited, [], path))

    return SearchResult(visited_order, path, frames)


def dfs(maze: Maze, start: Coord | None = None, goal: Coord | None = None) -> SearchResult:
    """Depth-first search with metadata for visualization."""

    start = start or maze.start
    goal = goal or maze.goal

    stack: list[Coord] = [start]
    parents: Dict[Coord, Coord | None] = {start: None}
    visited: Set[Coord] = set()
    visited_order: List[Coord] = []
    frames: List[SearchFrame] = []

    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        visited_order.append(current)
        frames.append(_snapshot(visited, stack, []))
        if current == goal:
            break
        for neighbor in reversed(maze.neighbors(current)):
            if neighbor in visited:
                continue
            if neighbor not in parents:
                parents[neighbor] = current
            stack.append(neighbor)

    path = _reconstruct_path(parents, goal)
    if path:
        frames.append(_snapshot(visited, [], path))

    return SearchResult(visited_order, path, frames)


def astar(maze: Maze, start: Coord | None = None, goal: Coord | None = None) -> SearchResult:
    """A* graph search with Manhattan heuristic and visualization metadata."""

    start = start or maze.start
    goal = goal or maze.goal

    def heuristic(cell: Coord) -> int:
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    open_heap: list[tuple[int, int, Coord]] = []
    counter = 0
    heapq.heappush(open_heap, (heuristic(start), counter, start))
    g_cost: Dict[Coord, int] = {start: 0}
    parents: Dict[Coord, Coord | None] = {start: None}
    visited: Set[Coord] = set()
    visited_order: List[Coord] = []
    frames: List[SearchFrame] = []

    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        if current in visited:
            continue
        visited.add(current)
        visited_order.append(current)
        frontier_nodes = [entry[2] for entry in open_heap]
        frames.append(_snapshot(visited, frontier_nodes, []))
        if current == goal:
            break

        for neighbor in maze.neighbors(current):
            tentative_g = g_cost[current] + 1
            if tentative_g < g_cost.get(neighbor, float("inf")):
                g_cost[neighbor] = tentative_g
                parents[neighbor] = current
                counter += 1
                f_score = tentative_g + heuristic(neighbor)
                heapq.heappush(open_heap, (f_score, counter, neighbor))

    path = _reconstruct_path(parents, goal)
    if path:
        frames.append(_snapshot(visited, [], path))

    return SearchResult(visited_order, path, frames)


def _reconstruct_path(parents: Dict[Coord, Coord | None], goal: Coord) -> List[Coord]:
    if goal not in parents:
        return []
    cursor: Coord | None = goal
    path: List[Coord] = []
    while cursor is not None:
        path.append(cursor)
        cursor = parents.get(cursor)
    return list(reversed(path))


def _snapshot(
    visited: Iterable[Coord],
    frontier: Iterable[Coord],
    path: Sequence[Coord],
) -> SearchFrame:
    return SearchFrame(set(visited), set(frontier), list(path))
