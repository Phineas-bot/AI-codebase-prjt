"""Utility helpers for drawing, text rendering, and screenshots."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence, Tuple

import pygame

Coord = Tuple[int, int]
Color = Tuple[int, int, int]


@dataclass(frozen=True)
class ColorPalette:
    """Centralized set of RGB colors used across the game."""

    background: Color = (17, 19, 23)
    wall: Color = (45, 49, 58)
    path: Color = (209, 213, 219)
    start: Color = (34, 197, 94)
    goal: Color = (239, 68, 68)
    player: Color = (248, 250, 252)
    visited: Color = (59, 130, 246)
    frontier: Color = (250, 204, 21)
    final_path: Color = (6, 182, 212)
    hud_text: Color = (248, 250, 252)


PALETTE = ColorPalette()
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
SCREENSHOT_DIR = ASSETS_DIR / "screenshots"


def _cell_rect(cell: Coord, cell_size: int, inset: int = 1) -> pygame.Rect:
    """Return the pygame rectangle for a given cell."""

    row, col = cell
    return pygame.Rect(
        col * cell_size + inset,
        row * cell_size + inset,
        cell_size - inset * 2,
        cell_size - inset * 2,
    )


def draw_cells(
    surface: pygame.Surface,
    cells: Iterable[Coord],
    color: Color,
    cell_size: int,
    inset: int = 1,
) -> None:
    """Fill each cell in ``cells`` with the provided color."""

    for cell in cells:
        pygame.draw.rect(surface, color, _cell_rect(cell, cell_size, inset))


def draw_path(
    surface: pygame.Surface,
    path: Sequence[Coord],
    color: Color,
    cell_size: int,
    thickness: int = 6,
) -> None:
    """Draw a polyline representing ``path``."""

    if len(path) < 2:
        return

    points = []
    for row, col in path:
        x = col * cell_size + cell_size // 2
        y = row * cell_size + cell_size // 2
        points.append((x, y))

    pygame.draw.lines(surface, color, False, points, thickness)


def ensure_assets() -> None:
    """Make sure asset directories exist before saving files."""

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def save_screenshot(surface: pygame.Surface, name: str | None = None) -> Path:
    """Persist the current frame buffer into ``assets/screenshots``.

    Args:
        surface: The pygame surface to capture.
        name: Optional file name stem. Timestamped if omitted.

    Returns:
        Path to the saved PNG screenshot.
    """

    ensure_assets()
    stem = name or datetime.now().strftime("%Y%m%d-%H%M%S")
    filepath = SCREENSHOT_DIR / f"screenshot-{stem}.png"
    pygame.image.save(surface, filepath)
    return filepath


def get_font(size: int = 18) -> pygame.font.Font:
    """Return a cached pygame font of the requested size."""

    return pygame.font.SysFont("consolas", size)


def render_text_block(
    surface: pygame.Surface,
    lines: Sequence[str],
    topleft: Tuple[int, int],
    color: Color = PALETTE.hud_text,
    line_height: int = 20,
) -> None:
    """Render multi-line copy to the screen."""

    font = get_font()
    x, y = topleft
    for line in lines:
        text_surface = font.render(line, True, color)
        surface.blit(text_surface, (x, y))
        y += line_height
