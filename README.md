# gloamtrail

A turn-based ASCII dungeon crawl where the monster hunting you can't see you
— it *smells* you.

## What it is

You wake up in a pitch-dark, procedurally generated cave with only a small
torch radius of visibility, and something is hunting you. It isn't fast and
it isn't smart, but every tile you walk across leaves a scent trail that
slowly decays. The hunter climbs that scent gradient turn by turn, so a
straight sprint for the exit leaves a hot, easy-to-follow trail, while a
route through the cave's scattered water tiles wipes your scent clean the
instant you step in one. The tension isn't reflexes, it's route-planning
around your own trail.

Why it's interesting: most "monster chases you" terminal games use either
fixed patrol routes or line-of-sight aggro. Here the hunter never sees you
directly — it reconstructs where you went from a decaying pheromone-style
field, which means smart routing (long way round, through water, doubling
back before the trail fully decays) beats speed.

It's pure Python standard library: dungeon generation, fog of war, scent
diffusion, and hunter AI have zero third-party dependencies. Only the
interactive renderer touches `curses` (also stdlib).

## Install / run

Requires Python 3.8+. No dependencies to install.

```bash
git clone https://github.com/neverlone/gloamtrail.git
cd gloamtrail

# play interactively (needs a real terminal)
python3 -m gloamtrail

# custom dungeon size / torch radius / seed
python3 -m gloamtrail --seed 7 --width 61 --height 31 --light-radius 6
```

Controls: `w`/`a`/`s`/`d` or arrow keys to move, `q` to quit. Reach `>` to
win; if `H` lands on your tile, you lose.

There's also a headless autopilot demo mode (no terminal/curses required)
that proves the simulation end-to-end and is what the example below uses:

```bash
python3 -m gloamtrail --demo --seed 1 --width 25 --height 13
```

## Example output

```
$ python3 -m gloamtrail --demo --seed 1 --width 25 --height 13
gloamtrail demo -- seed=1  25x13

#########################
#>.............##########
#.....##.......##########
#........~.........##..##
####...~..#..........H.##
#####...........#~.##~###
######......@......######
#######.............#####
######..............#####
#####...........#########
#####..........##########
#####.......#############
#########################

#########################
#@.............##########
#.....##.......##########
#........~.........##..##
####...~..#............##
#####...........#~H##~###
######.............######
#######.............#####
######..............#####
#####...........#########
#####..........##########
#####.......#############
#########################

WIN in 16 turns -- You slip out into the night, unscented.
```

`@` is the player, `H` the hunter, `~` scent-masking water, `>` the exit.
The autopilot bot in demo mode just BFS-paths straight to the exit (it
ignores the hunter entirely), so a "WIN" here proves the mechanics run
correctly end-to-end, not that the game is easy — a human threading through
water tiles should do much better than a straight sprint. Run the same
command with a few other `--seed` values and you'll also see `LOSE` outcomes,
since the naive bot takes no evasive action at all.

## How it works

- **Dungeon generation** (`dungeon.py`): a drunkard's walk carves floor out
  of an all-wall grid until a target floor fraction is reached. A BFS from
  the start finds the walking-distance-farthest reachable tile and turns it
  into the exit, guaranteeing full connectivity. A handful of the remaining
  floor tiles become water.
- **Fog of war** (`game.py: _recompute_visibility`): a breadth-first flood
  fill from the player, capped at `--light-radius` steps and blocked by
  walls, so light bends around corners instead of a plain circle overlay.
  Tiles you've seen before but can't currently see are rendered dimmed.
- **Scent field** (`game.py`): a sparse dict of `position -> intensity`.
  Every turn all values decay by a fixed factor, then the player's new tile
  gets a fresh deposit — unless it's a water tile, which zeroes it instead.
- **Hunter AI** (`game.py: _move_hunter`): each turn the hunter looks at the
  scent value of its four neighboring tiles and climbs toward the strongest
  one if it's above a threshold, with a small chance to ignore scent and
  wander randomly (so it isn't a perfect tracker). With no scent nearby it
  wanders freely.
- **Autopilot bot** (`bot.py`): a plain BFS shortest-path-to-exit, used only
  by `--demo` mode so the whole simulation can be exercised and tested
  without a human at a keyboard.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Covers dungeon connectivity across many seeds, determinism given a fixed
seed, scent deposit/decay/water-masking, and win/lose transitions.
