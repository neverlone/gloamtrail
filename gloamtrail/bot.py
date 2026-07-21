"""A minimal autopilot used by --demo mode: BFS shortest path to the exit.

It does not react to the hunter -- it exists to prove the simulation runs
end-to-end without a human at the keyboard, not to play well.
"""

from collections import deque

from .dungeon import DIRECTIONS


def next_step(game):
    """Return a (dx, dy) move that advances one tile along the shortest
    walkable path from the player to the exit."""
    start = game.player
    goal = game.dungeon.exit_pos
    if start == goal:
        return (0, 0)

    came_from = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        cx, cy = cur
        for dx, dy in DIRECTIONS:
            nxt = (cx + dx, cy + dy)
            if game.dungeon.is_walkable(*nxt) and nxt not in came_from:
                came_from[nxt] = cur
                q.append(nxt)

    if goal not in came_from:
        return (0, 0)

    step = goal
    while came_from[step] != start:
        step = came_from[step]
    return (step[0] - start[0], step[1] - start[1])
