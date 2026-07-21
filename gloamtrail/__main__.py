"""CLI entry point for gloamtrail.

Usage:
    python3 -m gloamtrail                 interactive game (curses)
    python3 -m gloamtrail --demo          headless autopilot demo
    python3 -m gloamtrail --demo --seed 7 reproducible demo run
"""

import argparse
import sys
import time

from .bot import next_step
from .game import Game, LOSE, WIN
from .render import LEGEND, render_lines

KEYMAP = {
    "w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0),
    "KEY_UP": (0, -1), "KEY_DOWN": (0, 1), "KEY_LEFT": (-1, 0), "KEY_RIGHT": (1, 0),
}


def parse_args(argv):
    p = argparse.ArgumentParser(prog="gloamtrail", description=__doc__.split("\n\n")[0])
    p.add_argument("--seed", type=int, default=None, help="dungeon/RNG seed")
    p.add_argument("--width", type=int, default=41)
    p.add_argument("--height", type=int, default=21)
    p.add_argument("--light-radius", type=int, default=5)
    p.add_argument("--demo", action="store_true", help="run a non-interactive autopilot demo and print the result")
    p.add_argument("--max-turns", type=int, default=200, help="demo mode: give up after this many turns")
    p.add_argument("--fps", type=float, default=0, help="demo mode: seconds between printed frames (0 = only print start/end)")
    return p.parse_args(argv)


def run_demo(args):
    game = Game(width=args.width, height=args.height, seed=args.seed, light_radius=args.light_radius)
    print(f"gloamtrail demo -- seed={args.seed}  {args.width}x{args.height}")
    print()
    print("\n".join(render_lines(game, fog=False)))
    print()

    while game.status == "playing" and game.turn < args.max_turns:
        dx, dy = next_step(game)
        game.step(dx, dy)
        if args.fps:
            print(f"\nturn {game.turn}")
            print("\n".join(render_lines(game, fog=False)))
            time.sleep(args.fps)

    print("\n".join(render_lines(game, fog=False)))
    print()
    if game.status == WIN:
        print(f"WIN in {game.turn} turns -- {game.message}")
    elif game.status == LOSE:
        print(f"LOSE at turn {game.turn} -- {game.message}")
    else:
        print(f"TIMEOUT after {game.turn} turns (autopilot never reached the exit)")
    return 0 if game.status == WIN else 1


def run_interactive(args):
    import curses

    def loop(stdscr):
        curses.curs_set(0)
        game = Game(width=args.width, height=args.height, seed=args.seed, light_radius=args.light_radius)
        stdscr.nodelay(False)
        while True:
            stdscr.erase()
            for i, line in enumerate(render_lines(game)):
                try:
                    stdscr.addstr(i, 0, line)
                except curses.error:
                    pass
            status_row = game.height
            stdscr.addstr(status_row, 0, f"turn {game.turn}  |  wasd/arrows move  |  q quit")
            stdscr.addstr(status_row + 1, 0, LEGEND.split("\n")[0])
            stdscr.addstr(status_row + 2, 0, LEGEND.split("\n")[1])

            if game.status != "playing":
                stdscr.addstr(status_row + 4, 0, game.message + "  (press any key to exit)")
                stdscr.refresh()
                stdscr.getch()
                return game.status

            stdscr.refresh()
            key = stdscr.getkey()
            if key == "q":
                return "quit"
            move = KEYMAP.get(key)
            if move:
                game.step(*move)

    result = curses.wrapper(loop)
    print(f"gloamtrail: {result}")
    return 0 if result == WIN else 1


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.demo:
        return run_demo(args)
    return run_interactive(args)


if __name__ == "__main__":
    sys.exit(main())
