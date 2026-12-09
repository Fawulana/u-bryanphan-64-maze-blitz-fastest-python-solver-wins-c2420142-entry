[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Fawulana/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Fawulana/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [64-Maze Blitz bounty on make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

# 64-Maze Blitz — fastest Python maze solver

`main.py` reads the batch from the only file in `/input` (`MAKEFUN_INPUT_DIR`)
and writes one shortest-path length per maze to `/output/<id>.out`
(`MAKEFUN_OUTPUT_DIR`). Python 3.13, stdlib only (`os`), deterministic,
offline, no network.

## Approach

**Bidirectional BFS, layer by layer, expanding the smaller frontier first.**
Both searches share a single distance array with sign encoding: a positive
value `d+1` means "reached from `S` in `d` steps", a negative value `-(d+1)`
means "reached from `E` in `d` steps", `0` means unvisited. The first time a
search steps onto a cell the other side has reached, the sum of the two
depths is the shortest path. Expanding the smaller frontier first makes
walled-off pockets almost free (e.g. an `E` boxed into a tiny pocket inside
an otherwise open maze costs only the pocket), while open grids cost about
half the cells of a one-directional BFS.

**Flat, wall-padded grid.** Each maze is copied into a `bytearray` of width
`C+2` with a `#` border, so neighbour lookups need no bounds checks and no
row/column arithmetic — neighbours are just `u-1`, `u+1`, `u-W`, `u+W`.

**Fast I/O and parsing.** The whole input file is read at once and split
with one C-level `bytes.split()`; `S`/`E` are located with C-level
`bytes.find`. Answers are joined and written in a single write.

## Measured speed (this machine, `python3 -P -s`, median)

Solve-only times vs the house-style reference (single-direction BFS, flat
padded grid, layer by layer), net of the ~26 ms interpreter-startup floor:

| case | entry | reference | speedup |
| --- | --- | --- | --- |
| p1-practice (212k cells, 40 mazes) | 16.7 ms | 43.1 ms | 2.57× |
| 17× 120×120 random-wall mazes (245k cells) | 32.3 ms | 59.2 ms | 1.83× |
| 26 pocket-unreachable 120×120 mazes | 1.8 ms | 157.9 ms | 88× |
| 120×120 open grid (answer 238) | 4.0 ms | 6.0 ms | 1.51× |
| 117×117 serpentine (answer 6,960) | 3.9 ms | 3.9 ms | 1.00× |
| 119×119 perfect DFS maze (answer 2,208) | 1.8 ms | 2.0 ms | 1.07× |

All three public examples pass byte-for-byte against the reference outputs;
stress tests (open, random-wall, serpentine, DFS/braided mazes,
pocket-unreachable, 2×2 / 2×120 / 120×2 edge mazes) all agree with an
independent `(row, col)` + `set` BFS oracle, and repeated runs produce
byte-identical outputs.
