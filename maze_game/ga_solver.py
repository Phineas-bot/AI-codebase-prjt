"""Genetic algorithm maze solver."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Sequence, Tuple

from maze import Maze

Coord = Tuple[int, int]
Move = Tuple[int, int]
MOVES: tuple[Move, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))
MOVE_LABELS: tuple[str, ...] = ("UP", "DOWN", "LEFT", "RIGHT")


@dataclass(frozen=True)
class GAConfig:
    population_size: int = 80
    chromosome_length: int = 100
    mutation_rate: float = 0.12
    crossover_rate: float = 0.85
    max_generations: int = 300
    wall_penalty: float = 1000.0
    goal_bonus: float = 20000.0
    elite_ratio: float = 0.1


@dataclass(frozen=True)
class GASolution:
    path: List[Coord]
    fitness: float
    generations: int
    best_moves: List[str]


@dataclass(frozen=True)
class EvaluatedChromosome:
    chromosome: List[int]
    score: float
    path: List[Coord]
    move_names: List[str]


class GeneticAlgorithmSolver:
    """Simple GA that evolves a sequence of moves through the maze."""

    def __init__(self, config: GAConfig | None = None) -> None:
        self.config = config or GAConfig()

    def solve(self, maze: Maze, start: Coord | None = None, goal: Coord | None = None) -> GASolution:
        start = start or maze.start
        goal = goal or maze.goal
        population = [self._random_chromosome() for _ in range(self.config.population_size)]
        best_path: List[Coord] = [start]
        best_score = float("inf")
        best_moves: List[str] = []

        for generation in range(1, self.config.max_generations + 1):
            evaluated = [self._evaluate_chromosome(chrom, maze, start, goal) for chrom in population]
            evaluated.sort(key=lambda entry: entry.score)
            leader = evaluated[0]
            if leader.score < best_score:
                best_score = leader.score
                best_path = leader.path
                best_moves = leader.move_names
            if best_path and best_path[-1] == goal:
                return GASolution(best_path, best_score, generation, best_moves)
            population = self._produce_next_generation(evaluated)

        return GASolution(best_path, best_score, self.config.max_generations, best_moves)

    def _random_chromosome(self) -> List[int]:
        return [random.randrange(len(MOVES)) for _ in range(self.config.chromosome_length)]

    def _evaluate_chromosome(
        self,
        chromosome: Sequence[int],
        maze: Maze,
        start: Coord,
        goal: Coord,
    ) -> EvaluatedChromosome:
        position = start
        path = [position]
        penalty = 0.0
        move_names: List[str] = []

        for gene in chromosome:
            move = MOVES[gene]
            candidate = (position[0] + move[0], position[1] + move[1])
            if maze.is_walkable(candidate):
                position = candidate
                path.append(position)
            else:
                penalty += self.config.wall_penalty
            move_names.append(MOVE_LABELS[gene])
            if position == goal:
                break

        distance = abs(goal[0] - position[0]) + abs(goal[1] - position[1])
        score = penalty + distance * 30 - len(path) * 3
        if position == goal:
            score -= self.config.goal_bonus
        return EvaluatedChromosome(list(chromosome), score, path, move_names)

    def _produce_next_generation(self, evaluated: Sequence[EvaluatedChromosome]) -> List[List[int]]:
        if not evaluated:
            return [self._random_chromosome() for _ in range(self.config.population_size)]
        next_population: List[List[int]] = []
        elitism_count = max(1, int(self.config.population_size * self.config.elite_ratio))
        elites = [entry.chromosome[:] for entry in evaluated[:elitism_count]]
        next_population.extend(elites)
        pool = list(evaluated)
        while len(next_population) < self.config.population_size:
            parent_a = self._tournament(pool)
            parent_b = self._tournament(pool)
            child_a, child_b = self._crossover(parent_a.chromosome, parent_b.chromosome)
            next_population.append(self._mutate(child_a))
            if len(next_population) < self.config.population_size:
                next_population.append(self._mutate(child_b))
        return next_population

    def _tournament(self, pool: Sequence[EvaluatedChromosome]) -> EvaluatedChromosome:
        contenders = random.sample(pool, k=min(3, len(pool)))
        return min(contenders, key=lambda entry: entry.score)

    def _crossover(self, parent_a: List[int], parent_b: List[int]) -> Tuple[List[int], List[int]]:
        if random.random() > self.config.crossover_rate:
            return parent_a[:], parent_b[:]
        pivot = random.randint(1, self.config.chromosome_length - 2)
        child1 = parent_a[:pivot] + parent_b[pivot:]
        child2 = parent_b[:pivot] + parent_a[pivot:]
        return child1, child2

    def _mutate(self, chromosome: List[int]) -> List[int]:
        for idx in range(len(chromosome)):
            if random.random() < self.config.mutation_rate:
                chromosome[idx] = random.randrange(len(MOVES))
        return chromosome
