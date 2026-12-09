# SPDX-License-Identifier: MIT
"""Fastest exact shortest-path solver for batches of grid mazes.

Reads the single batch file from /input (MAKEFUN_INPUT_DIR) and writes one
answer per maze to /output (MAKEFUN_OUTPUT_DIR).

Algorithm: bidirectional breadth-first search on a flat, wall-padded grid.
Both searches share ONE distance array with sign encoding: a positive value
d+1 means "reached from S in d steps", a negative value -(d+1) means
"reached from E in d steps", 0 means unvisited.  Each layer the smaller
frontier expands, so walled-off pockets (e.g. an E boxed into a tiny pocket
in an otherwise open maze) cost almost nothing, while open grids cost about
half the cells of a one-directional BFS.  The grid is a bytearray padded
with '#' so neighbours need no bounds checks, and the whole input is parsed
with one C-level bytes.split().

Stdlib only (os), deterministic, no network.
"""


import os


def solve(rows, R, C):
    W = C + 2
    n = (R + 2) * W
    g = bytearray(b"#") * n
    s = -1
    e = -1
    o = W + 1
    for r in range(R):
        row = rows[r]
        g[o:o + C] = row
        j = row.find(83)  # 'S'
        if j >= 0:
            s = o + j
        j = row.find(69)  # 'E'
        if j >= 0:
            e = o + j
        o += W
    dist = [0] * n
    dist[s] = 1
    dist[e] = -1
    qf = [s]
    qb = [e]
    df = 0
    db = 0
    while qf and qb:
        if len(qf) <= len(qb):
            df += 1
            nd = df
            enc = nd + 1
            nxt = []
            ap = nxt.append
            for u in qf:
                v = u - 1
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t < 0:
                    return nd - t - 1
                v = u + 1
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t < 0:
                    return nd - t - 1
                v = u - W
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t < 0:
                    return nd - t - 1
                v = u + W
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t < 0:
                    return nd - t - 1
            qf = nxt
        else:
            db += 1
            nd = db
            enc = -nd - 1
            nxt = []
            ap = nxt.append
            for u in qb:
                v = u - 1
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t > 0:
                    return nd + t - 1
                v = u + 1
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t > 0:
                    return nd + t - 1
                v = u - W
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t > 0:
                    return nd + t - 1
                v = u + W
                t = dist[v]
                if t == 0:
                    if g[v] != 35:
                        dist[v] = enc
                        ap(v)
                elif t > 0:
                    return nd + t - 1
            qb = nxt
    return -1


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(idir)
    name = None
    for nm in names:
        if nm.endswith(".in"):
            name = nm
            break
    if name is None:
        name = names[0]
    with open(os.path.join(idir, name), "rb") as f:
        data = f.read()
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    ap = out.append
    for _ in range(t):
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        ap(str(solve(toks[i:i + R], R, C)))
        i += R
    oname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(odir, oname), "w") as f:
        f.write("\n".join(out) + "\n")


main()
