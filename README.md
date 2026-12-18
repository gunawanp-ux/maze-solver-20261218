# Fastest Python 3.13 Maze Shortest-Path Solver

![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/gunawanp-ux/maze-solver-20261218/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/gunawanp-ux/maze-solver-20261218/reward.svg)

Entered in the [make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

## Approach

`main.py` (Python 3.13, standard library only) reads the mazes from the
single file in `/input/` and writes one shortest-path length (or -1) per maze
to `/output/`. Each maze is padded with a wall border so neighbour steps need
no bounds checks, then searched from both ends at once. Two engines share the
work: a bitset BFS that expands a whole frontier with a few big-integer
shifts/ands per level (best when the frontier is fat — open or random-wall
grids), and a cell BFS over frontier lists that always expands the smaller
frontier (best for corridors and perfect mazes, where paths are long and
frontiers thin). Wall density picks the starting engine, and either engine
hands its exact state to the other if the frontier size proves the choice
wrong, so long-corridor mazes never pay bitset-per-level costs and open grids
never pay per-cell costs.
