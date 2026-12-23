"""Survival challenges: where creatures must be to survive, and what else the
world throws at them (walls, deadly areas, a goal that moves).

A challenge is plain data plus a few functions, so adding a new one is a matter
of writing a small `safe` function (and optionally `danger` / `walls`) and
registering it in CHALLENGES.
"""
from dataclasses import dataclass, field
from typing import Callable, Optional
import math

import data_types.constants as constants

G = constants.GRID_SIZE

# safe(x, y, gen) -> bool          : is (x, y) inside the goal in this generation?
# danger(x, y, gen, t) -> bool      : is (x, y) deadly at step t? (optional)
# walls() -> list[(x, y)]           : wall cells, fixed for the whole run (optional)


@dataclass
class Challenge:
    name: str
    title: str
    description: str
    safe: Callable[[int, int, int], bool]
    danger: Optional[Callable[[int, int, int, int], bool]] = None
    danger_kill_chance: float = 0.03  # chance per step to die while in danger
    walls: Callable[[], list] = field(default=lambda: [])
    survive_anywhere: bool = False  # if True, every creature still alive survives

    def survives(self, creature, gen: int) -> bool:
        if self.survive_anywhere:
            return True
        return self.safe(creature.x, creature.y, gen)

    def safe_mask(self, gen: int) -> list[list[bool]]:
        """mask[y][x] for drawing the goal area."""
        if self.survive_anywhere:
            return [[False] * G for _ in range(G)]
        return [[self.safe(x, y, gen) for x in range(G)] for y in range(G)]


# ---------------------------------------------------------------- goals
def center_strip(x, y, gen):
    return constants.SAFE_ZONE_X_MIN <= x <= constants.SAFE_ZONE_X_MAX


def left_strip(x, y, gen):
    return 10 <= x <= 60


def corners(x, y, gen, size=40):
    near_x = x < size or x >= G - size
    near_y = y < size or y >= G - size
    return near_x and near_y


def circle(x, y, gen, radius=40):
    c = (G - 1) / 2
    return (x - c) ** 2 + (y - c) ** 2 <= radius ** 2


def right_strip(x, y, gen):
    return x >= 200


def wall_with_gap():
    cells = []
    gap_from, gap_to = 110, 140
    for y in range(G):
        if gap_from <= y <= gap_to:
            continue
        for x in (124, 125):
            cells.append((x, y))
    return cells


# Drifting goal: a 50 cell wide strip that starts in the middle and slides
# left a few cells every generation, starting at generation DRIFT_START.
DRIFT_START = 41
DRIFT_SPEED = 2


def drifting_strip(x, y, gen):
    shift = max(0, gen - DRIFT_START + 1) * DRIFT_SPEED
    lo = max(0, 100 - shift)
    return lo <= x <= lo + 50


# Jumping goal: the same strip, but it teleports to the left side at once.
def jumping_strip(x, y, gen):
    if gen >= DRIFT_START:
        return 10 <= x <= 60
    return 100 <= x <= 150


# Radiation: the west half is deadly for the first half of each generation,
# the east half for the second half. Anyone still alive at the end survives.
def radiation_danger(x, y, gen, t):
    half = G // 2
    if t < constants.MAX_MOVES // 2:
        return x < half
    return x >= half


CHALLENGES: dict[str, Challenge] = {
    c.name: c
    for c in [
        Challenge("center_strip", "Center strip",
                  "End the generation inside the vertical strip in the middle.", center_strip),
        Challenge("left_strip", "Left strip",
                  "End the generation inside a strip near the west wall.", left_strip),
        Challenge("corners", "Four corners",
                  "End the generation in any of the four corners.", corners),
        Challenge("circle", "Small circle",
                  "End the generation inside a small circle in the center.", circle),
        Challenge("wall_gap", "Wall with a gap",
                  "Reach the east strip; a wall with one gap splits the world.",
                  right_strip, walls=wall_with_gap),
        Challenge("radiation", "Radiation",
                  "Stay alive: the west half is deadly early on, the east half late.",
                  lambda x, y, g: False, danger=radiation_danger,
                  danger_kill_chance=0.01, survive_anywhere=True),
        Challenge("drift", "Drifting strip",
                  "The center strip slowly slides west from generation 41 on.", drifting_strip),
        Challenge("jump", "Jumping strip",
                  "The center strip jumps to the west side at generation 41.", jumping_strip),
    ]
}


def get_challenge(name: str) -> Challenge:
    if name not in CHALLENGES:
        raise KeyError(f"Unknown challenge '{name}'. Options: {', '.join(CHALLENGES)}")
    return CHALLENGES[name]
