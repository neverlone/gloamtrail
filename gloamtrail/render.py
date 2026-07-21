"""ASCII rendering helpers, shared by the curses UI and the plain demo."""

from .dungeon import WALL, WATER


def render_lines(game, fog=True):
    """Render the dungeon as a list of strings.

    If fog is True: currently visible tiles are shown crisply, previously
    seen tiles are shown dimmed (lowercase walls / faint floor), and
    never-seen tiles are blank space.
    """
    lines = []
    for y in range(game.height):
        row = []
        for x in range(game.width):
            pos = (x, y)
            if pos == game.player:
                row.append("@")
                continue
            if pos == game.hunter and (not fog or pos in game.visible):
                row.append("H")
                continue

            tile = game.dungeon.tile(x, y)
            if pos in game.dungeon.water:
                tile = WATER

            if not fog:
                row.append(tile)
                continue

            if pos in game.visible:
                row.append(tile)
            elif pos in game.seen:
                row.append(_dim(tile))
            else:
                row.append(" ")
        lines.append("".join(row))
    return lines


def _dim(tile):
    if tile == WALL:
        return "%"
    if tile == ".":
        return ","
    if tile == WATER:
        return "~"
    if tile == ">":
        return ">"
    return tile


LEGEND = (
    "@ you   H hunter   # / % wall (dim)   . / , floor (dim)\n"
    "~ water (masks scent)   > exit"
)
