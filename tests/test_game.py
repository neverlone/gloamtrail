import os
import sys
import unittest
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gloamtrail.dungeon import DIRECTIONS, WALL, generate
from gloamtrail.game import Game, LOSE, PLAYING, WIN
from gloamtrail.bot import next_step
import random


def _floor_positions(grid):
    return {
        (x, y)
        for y, row in enumerate(grid)
        for x, c in enumerate(row)
        if c != WALL
    }


class DungeonTests(unittest.TestCase):
    def test_generation_is_fully_connected(self):
        for seed in range(10):
            dungeon, start = generate(31, 17, random.Random(seed))
            floors = _floor_positions(dungeon.grid)
            seen = {start}
            q = deque([start])
            while q:
                x, y = q.popleft()
                for dx, dy in DIRECTIONS:
                    nxt = (x + dx, y + dy)
                    if nxt in floors and nxt not in seen:
                        seen.add(nxt)
                        q.append(nxt)
            self.assertEqual(seen, floors, f"seed {seed} produced a disconnected dungeon")
            self.assertIn(dungeon.exit_pos, floors)
            self.assertNotEqual(dungeon.exit_pos, start)

    def test_same_seed_is_deterministic(self):
        d1, s1 = generate(25, 13, random.Random(42))
        d2, s2 = generate(25, 13, random.Random(42))
        self.assertEqual(d1.grid, d2.grid)
        self.assertEqual(s1, s2)
        self.assertEqual(d1.exit_pos, d2.exit_pos)


class GameTests(unittest.TestCase):
    def test_scent_deposit_and_decay(self):
        game = Game(width=21, height=11, seed=1)
        game._deposit_scent(game.player)
        self.assertGreater(game.scent[game.player], 0)
        before = game.scent[game.player]
        game._decay_scent()
        self.assertLess(game.scent.get(game.player, 0), before)

    def test_water_masks_scent(self):
        game = Game(width=21, height=11, seed=1)
        water_tile = next(iter(game.dungeon.water))
        game._deposit_scent(water_tile)
        self.assertEqual(game.scent[water_tile], 0.0)

    def test_step_moves_and_returns_status(self):
        game = Game(width=21, height=11, seed=1)
        start = game.player
        status = game.step(0, 0)
        self.assertEqual(status, PLAYING)
        self.assertEqual(game.player, start)
        self.assertEqual(game.turn, 1)

    def test_reaching_exit_wins(self):
        game = Game(width=21, height=11, seed=1)
        game.hunter = game.player  # park the hunter away from the action below
        game.player = game.dungeon.exit_pos
        px, py = game.player
        game.hunter = next(
            p for p in _floor_positions(game.dungeon.grid)
            if abs(p[0] - px) + abs(p[1] - py) >= 4
        )
        game.step(0, 0)
        self.assertEqual(game.status, WIN)

    def test_hunter_catching_player_loses(self):
        game = Game(width=21, height=11, seed=1)
        game.hunter = game.player
        game._check_status()
        self.assertEqual(game.status, LOSE)

    def test_bot_reaches_exit_without_hunter_interference(self):
        game = Game(width=25, height=13, seed=1)
        game.hunter = (-1, -1)  # move hunter off-grid so it can never intervene
        for _ in range(100):
            if game.player == game.dungeon.exit_pos:
                break
            dx, dy = next_step(game)
            px, py = game.player
            nx, ny = px + dx, py + dy
            if game.dungeon.is_walkable(nx, ny):
                game.player = (nx, ny)
        self.assertEqual(game.player, game.dungeon.exit_pos)


if __name__ == "__main__":
    unittest.main()
