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

**Hybrid: per-cell bidirectional BFS + whole-grid packed-bitset BFS, chosen
per maze by a bounded backward probe from `E`.** For mazes under 300 cells
the per-cell engine runs directly. Otherwise a probe runs a backward BFS
from `E` over a `bytearray` seen-map, capped at 120 cells: if it reaches
`S` it returns the exact distance; if `E`'s component is exhausted it
returns −1; otherwise the layer depth `D` reached at the budget hit measures
frontier width. `D ≤ 35` means a wide frontier, where the bitset BFS wins;
`D > 35` means a narrow corridor, where per-cell BFS wins. The probe also
resolves pocket-unreachable mazes outright (an `E` boxed in a small pocket
costs only the probe).

**Per-cell engine** (corridors, small mazes): bidirectional BFS, layer by
layer, expanding the smaller frontier first, with double-buffered frontier
lists (swap + `clear()`, no per-layer allocation). Both searches share a
single distance list with sign encoding — walls are folded in as `255`,
open cells `0`, forward cells `257+d`, backward cells `-(257+d)` — so the
hot loop never touches a separate grid array. Early exits: `S` adjacent to
`E` returns 1; `S` or `E` boxed in by four walls returns −1.

**Bitset engine** (wide frontiers, open grids): the whole padded grid is
packed into one Python int (1 bit per cell) by a divide-and-conquer pack
(precomputed stage masks, built lazily on first use, ~0.37 ms). Each BFS
layer is then a handful of bigint ops:
`N = ((F<<1)|(F>>1)|(F<<W)|(F>>W)) & G & ~V`, so an entire frontier
expands in C, not per-cell Python. The grid is padded with a `#` border,
so the shifts never wrap across rows.

**Fast I/O and parsing.** The whole input file is read at once and split
with one C-level `bytes.split()`; `S`/`E` are located with C-level
`bytes.find`. The padded grid is built with one join
(`top + b"#" + b"##".join(rows) + b"#" + top`, ~4 µs for 120×120).
Answers are joined and written in a single write. The source is kept
compact on purpose: the grader recompiles `main.py` on every execution,
and compile time (~0.3 ms/KB) counts toward `cpu_us`, so a smaller file is
directly faster.

## Measured speed (this machine, `python3 -P -s`, median)

Solve-only times (in-process) vs v1 (the previous entry), and end-to-end
per-execution times net of the null entry (interleaved fresh processes,
which include compile + startup):

| case | v2 solve-only | v1 solve-only | speedup |
| --- | --- | --- | --- |
| p1-practice (212k cells, 40 mazes) | 9.8 ms | 17.1 ms | 1.75× |
| 17× 120×120 random-wall mazes (245k cells) | 14.9 ms | 32.8 ms | 2.20× |
| 26 pocket-unreachable 120×120 mazes | 0.53 ms | 1.85 ms | 3.47× |
| 120×120 open grid (answer 238) | 1.35 ms | 4.02 ms | 2.99× |
| 117×117 serpentine (answer 6,960) | 3.54 ms | 3.85 ms | 1.09× |
| 119×119 perfect DFS maze (answer 2,208) | 1.69 ms | 1.83 ms | 1.09× |

End-to-end (all 3 public examples, net of null): v2 **21.4 ms** vs v1
**24.6 ms (0.87×)** — p1-practice 15.4 ms vs 20.7 ms (0.75×), mixed
64×120 23.4 ms vs 38.8 ms (0.60×). The two tiny examples are slightly
slower in absolute terms (ex1 3.0 ms vs 1.9 ms, ex2 3.0 ms vs 2.0 ms) —
that is the larger file's compile cost on sub-millisecond solves — but
p1 dominates the dev total, so the net is a clear win. On the live dev
leaderboard v1 was 20,400 µs (rank 7 of 794); at 0.87×, v2 projects to
roughly 17,700 µs, near the top-3 cutoff of 16,700 µs (rank 1: 12,500 µs).
Local numbers are Python 3.12; the grader runs Python 3.13 with JIT, so
the board figure will differ.

All three public examples pass byte-for-byte against the reference outputs;
stress tests (open, random-wall, serpentine, DFS/braided mazes,
pocket-unreachable, 2×2 / 2×120 / 120×2 edge mazes) all agree with an
independent `(row, col)` + `set` BFS oracle, and repeated runs produce
byte-identical outputs.
