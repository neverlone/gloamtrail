"""Core turn-based game state: player, scent-tracking hunter, fog of war.

This module has no terminal/curses dependency so it can be driven and
tested headlessly.
"""

import random
from collections import deque

from .dungeon import DIRECTIONS, generate

PLAYING = "playing"
WIN = "win"
LOSE = "lose"

SCENT_DEPOSIT = 6.0
SCENT_DECAY = 0.85
HUNTER_SMELL_THRESHOLD = 0.35
HUNTER_DISTRACTION_CHANCE = 0.15


class Game:
    def __init__(self, width=41, height=21, seed=None, light_radius=5):
        self.rng = random.Random(seed)
        self.dungeon, start = generate(width, height, self.rng)
        self.width = width
        self.height = height
        self.light_radius = light_radius

        self.player = start
        self.hunter = self._place_hunter(start)

        self.scent = {}  # (x, y) -> float, implicit 0 elsewhere
        self.turn = 0
        self.status = PLAYING
        self.message = ""
        self.visible = set()
        self.seen = set()
        self._recompute_visibility()

    def _place_hunter(self, start):
        dist = {start: 0}
        q = deque([start])
        grid = self.dungeon.grid
        while q:
            x, y = q.popleft()
            for dx, dy in DIRECTIONS:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and grid[ny][nx] != "#":
                    if (nx, ny) not in dist:
                        dist[(nx, ny)] = dist[(x, y)] + 1
                        q.append((nx, ny))
        far_cells = sorted(dist.items(), key=lambda kv: -kv[1])
        cutoff = far_cells[: max(1, len(far_cells) // 4)]
        return self.rng.choice(cutoff)[0]

    def _recompute_visibility(self):
        """Bounded flood fill from the player = torchlight that doesn't
        pass through walls."""
        origin = self.player
        visible = {origin}
        frontier = deque([(origin, 0)])
        visited = {origin}
        while frontier:
            (x, y), d = frontier.popleft()
            if d >= self.light_radius:
                continue
            for dx, dy in DIRECTIONS:
                nx, ny = x + dx, y + dy
                if (nx, ny) in visited:
                    continue
                if self.dungeon.is_walkable(nx, ny):
                    visited.add((nx, ny))
                    visible.add((nx, ny))
                    frontier.append(((nx, ny), d + 1))
        self.visible = visible
        self.seen |= visible

    def _deposit_scent(self, pos):
        if self.dungeon.is_water(*pos):
            self.scent[pos] = 0.0
        else:
            self.scent[pos] = SCENT_DEPOSIT

    def _decay_scent(self):
        dead = []
        for pos, v in self.scent.items():
            v *= SCENT_DECAY
            if v < 0.05:
                dead.append(pos)
            else:
                self.scent[pos] = v
        for pos in dead:
            del self.scent[pos]

    def _move_hunter(self):
        x, y = self.hunter
        here_scent = self.scent.get(self.hunter, 0.0)
        options = []
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if self.dungeon.is_walkable(nx, ny):
                options.append(((nx, ny), self.scent.get((nx, ny), 0.0)))

        if not options:
            return

        best = max(options, key=lambda o: o[1])
        distracted = self.rng.random() < HUNTER_DISTRACTION_CHANCE
        if not distracted and (best[1] > HUNTER_SMELL_THRESHOLD or here_scent > HUNTER_SMELL_THRESHOLD):
            top = [o for o in options if o[1] >= best[1] - 1e-9]
            self.hunter = self.rng.choice(top)[0]
        else:
            self.hunter = self.rng.choice(options)[0]

    def step(self, dx, dy):
        """Advance the game one turn: move the player, decay/climb scent,
        move the hunter, and update win/lose status. Returns the status."""
        if self.status != PLAYING:
            return self.status

        px, py = self.player
        nx, ny = px + dx, py + dy
        if self.dungeon.is_walkable(nx, ny):
            self.player = (nx, ny)

        self._decay_scent()
        self._deposit_scent(self.player)
        self._move_hunter()
        self.turn += 1
        self._recompute_visibility()
        self._check_status()

        return self.status

    def _check_status(self):
        if self.hunter == self.player:
            self.status = LOSE
            self.message = "The hunter found you by your own scent."
        elif self.player == self.dungeon.exit_pos:
            self.status = WIN
            self.message = "You slip out into the night, unscented."
