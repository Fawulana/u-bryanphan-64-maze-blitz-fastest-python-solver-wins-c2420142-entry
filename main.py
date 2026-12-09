# SPDX-License-Identifier: MIT
# v2 hybrid: per-cell bidirectional BFS + packed-bitset BFS, chosen per
# maze by a bounded backward probe from E (<=120 cells). Probe resolves
# pockets/unreachable/short answers outright; its depth D at the budget
# hit measures frontier width: D<=35 -> bitset wins, else per-cell.
# Mazes <300 cells go straight to per-cell. (Readable original: var_i.py)
# Measured (local Python 3.12, median, net of null entry): dev total 21.4 ms
# vs v1 24.6 ms (0.87x); p1-practice 15.4 ms vs 20.7 ms (0.75x); mixed
# 64x120 23.4 ms vs 38.8 ms (0.60x). Solve-only p1 9.8 ms vs v1 17.1 ms.
import os

DT = bytes.maketrans(b"#.SE", b"\xff\x00\x00\x00")
OP = bytes.maketrans(b"#.SE", b"\x00\x01\x01\x01")
SN = bytes.maketrans(b"#.SE", b"\x01\x00\x00\x00")
PK = None


def _gp():
    global PK
    if PK is None:
        P = []
        for j in range(14):
            g = 2 ** (j + 1)
            u = (1 << (g // 2)) - 1
            l, h = u, ((1 << g) - 1) ^ u
            b = 8 * g
            while b < 119072:
                l |= l << b
                h |= h << b
                b *= 2
            P.append((7 * g // 2, l, h))
        PK = P
    return PK


def _pk(x, nbits):
    P = _gp()
    for j in range((nbits - 1).bit_length()):
        sh, l, h = P[j]
        x = (x & l) | ((x >> sh) & h)
    return x


def _bf(G, s, e, W):
    F = 1 << s
    V = F
    b = 1 << e
    d = 0
    while F:
        d += 1
        N = ((F << 1) | (F >> 1) | (F << W) | (F >> W)) & G & ~V
        if N & b:
            return d
        V |= N
        F = N
    return -1


def _pb(raw, s, e, W):
    seen = bytearray(raw.translate(SN))
    seen[e] = 2
    q = [e]
    n = 1
    d = 0
    while q:
        d += 1
        nxt = []
        ap = nxt.append
        for u in q:
            v = u - 1
            if seen[v] == 0:
                if v == s:
                    return d, d
                seen[v] = 2
                ap(v)
                n += 1
                if n > 120:
                    return None, d
            v = u + 1
            if seen[v] == 0:
                if v == s:
                    return d, d
                seen[v] = 2
                ap(v)
                n += 1
                if n > 120:
                    return None, d
            v = u - W
            if seen[v] == 0:
                if v == s:
                    return d, d
                seen[v] = 2
                ap(v)
                n += 1
                if n > 120:
                    return None, d
            v = u + W
            if seen[v] == 0:
                if v == s:
                    return d, d
                seen[v] = 2
                ap(v)
                n += 1
                if n > 120:
                    return None, d
        q = nxt
    return -1, d


def _cs(dist, s, e, W):
    dist[s] = 257
    dist[e] = -257
    qf = [s]
    qb = [e]
    nf = []
    nb = []
    df = 0
    db = 0
    while qf and qb:
        if len(qf) <= len(qb):
            df += 1
            enc = 257 + df
            ap = nf.append
            for u in qf:
                v = u - 1
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t < -255:
                    return df - t - 257
                v = u + 1
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t < -255:
                    return df - t - 257
                v = u - W
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t < -255:
                    return df - t - 257
                v = u + W
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t < -255:
                    return df - t - 257
            qf, nf = nf, qf
            nf.clear()
        else:
            db += 1
            enc = -257 - db
            ap = nb.append
            for u in qb:
                v = u - 1
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t > 255:
                    return db + t - 257
                v = u + 1
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t > 255:
                    return db + t - 257
                v = u - W
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t > 255:
                    return db + t - 257
                v = u + W
                t = dist[v]
                if t == 0:
                    dist[v] = enc
                    ap(v)
                elif t > 255:
                    return db + t - 257
            qb, nb = nb, qb
            nb.clear()
    return -1


def solve(rows, R, C):
    W = C + 2
    n = (R + 2) * W
    top = b"#" * W
    raw = top + b"#" + b"##".join(rows) + b"#" + top
    s = raw.find(83)
    e = raw.find(69)
    if s + 1 == e or s - 1 == e or s + W == e or s - W == e:
        return 1
    if raw[s - 1] == 35 and raw[s + 1] == 35 and raw[s - W] == 35 and raw[s + W] == 35:
        return -1
    if raw[e - 1] == 35 and raw[e + 1] == 35 and raw[e - W] == 35 and raw[e + W] == 35:
        return -1
    if R * C < 300:
        return _cs(list(raw.translate(DT)), s, e, W)
    r, d = _pb(raw, s, e, W)
    if r is not None:
        return r
    if d <= 35:
        return _bf(_pk(int.from_bytes(raw.translate(OP), "little"), n), s, e, W)
    return _cs(list(raw.translate(DT)), s, e, W)


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    ns = os.listdir(idir)
    ins = [x for x in ns if x.endswith(".in")]
    name = ins[0] if ins else ns[0]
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
