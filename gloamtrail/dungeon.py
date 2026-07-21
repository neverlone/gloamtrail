"""Procedural dungeon generation via a drunkard's-walk carve."""

from collections import deque

WALL = "#"
FLOOR = "."
WATER = "~"
EXIT = ">"

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class Dungeon:
    def __init__(self, width, height, grid, exit_pos, water):
        self.width = width
        self.height = height
        self.grid = grid  # list[list[str]] of WALL/FLOOR (mutable terrain)
        self.exit_pos = exit_pos
        self.water = water  # set of (x, y) water tiles

    def tile(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return WALL

    def is_walkable(self, x, y):
        return self.tile(x, y) != WALL

    def is_water(self, x, y):
        return (x, y) in self.water


def _reachable(grid, width, height, start):
    """BFS over floor tiles from start, returns dict pos -> distance."""
    dist = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] != WALL:
                if (nx, ny) not in dist:
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    q.append((nx, ny))
    return dist


def generate(width, height, rng, floor_ratio=0.45, water_ratio=0.04):
    """Carve a connected cave with a drunkard's walk, then place an exit
    at the tile farthest (by walking distance) from the start, and
    scatter a few scent-masking water tiles on the floor.
    """
    grid = [[WALL for _ in range(width)] for _ in range(height)]
    x, y = width // 2, height // 2
    start = (x, y)
    grid[y][x] = FLOOR
    floor_count = 1
    target = max(int(width * height * floor_ratio), 20)
    max_steps = width * height * 60
    steps = 0
    while floor_count < target and steps < max_steps:
        dx, dy = rng.choice(DIRECTIONS)
        nx, ny = x + dx, y + dy
        if 1 <= nx < width - 1 and 1 <= ny < height - 1:
            x, y = nx, ny
            if grid[y][x] == WALL:
                grid[y][x] = FLOOR
                floor_count += 1
        steps += 1

    dist = _reachable(grid, width, height, start)
    exit_pos = max(dist, key=dist.get)
    grid[exit_pos[1]][exit_pos[0]] = EXIT

    candidates = [p for p in dist if p not in (start, exit_pos) and dist[p] > 3]
    rng.shuffle(candidates)
    n_water = max(1, int(len(candidates) * water_ratio))
    water = set(candidates[:n_water])

    return Dungeon(width, height, grid, exit_pos, water), start
