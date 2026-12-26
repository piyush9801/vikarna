"""makes the drawings of one letter in all 18 weights match step for step, so one variable font can run through them.
Every step of a stroke has a name (kalam.trace). Where a weight lacks a step that others have, the step next to it is split there: the shape stays as it is"""
import math
from outline import split


class Op(str):
    """the letter of a drawing step (L or C), with a name for its place: the same place is found in every weight by it"""
    tag = None


def key(t):
    """the place of a step in the outline: up the left edge, across the end, back down the right edge"""
    s, k = t; return (0, k) if s == 'l' else (1, 0) if s == 'cap' else (2, -k)
def size(z, s): return math.dist(z, s[-1])
def cut(z, s, d, end):
    """splits a step in two, the small one d long at its end (or at its start)"""
    L = size(z, s); t = min(.3, d/max(L, 1e-6))
    if len(s) == 2: m = tuple(z[i]+(s[1][i]-z[i])*(1-t if end else t) for i in (0, 1)); return (s[0], m), (s[0], s[1])
    c = (z, *s[1:]); u = 1-t if end else t; a, b = split(c, 0, u), split(c, u, 1); return (s[0], *a[1:]), (s[0], *b[1:])
def op(like, s, tag):
    """the step s written as a line or as a curve"""
    o = Op(like); o.tag = tag; return (o, *s)
def match(paths, near=None):
    """paths: the same piece in every weight. Gives back paths with the same steps. near: for every weight the others, nearest first"""
    if len({tuple((str(s[0]), getattr(s[0], 'tag', None)) for s in p.p) for p in paths}) == 1: return paths, 0
    assert all(getattr(s[0], 'tag', None) for p in paths for s in p.p), 'a step without a name'
    kind = {}; ref = [{} for _ in paths]
    for i, p in enumerate(paths):
        z = None
        for s in p.p:
            t = s[0].tag
            if s[0] != 'M': assert kind.setdefault(t, str(s[0])) == s[0], (t, 'line here, curve there'); ref[i][t] = size(z, s)
            z = s[-1]
    full = sorted(kind, key=key); done = 0
    for i, p in enumerate(paths):
        P = list(p.p); head = P[0]
        for t in [t for t in full if t not in ref[i]]:
            have = [s[0].tag for s in P[1:]]; at_ = sum(key(h) < key(t) for h in have); done += 1                 # it goes before step at_
            d = next((ref[j][t] for j in (near[i] if near else range(len(paths))) if t in ref[j]), 1)
            if t[0] == 'cap' or t[1] % 1: P.insert(at_+1, op('L', (P[at_][-1],), t)); continue                          # a join that is closed here: an edge of no length
            before = at_ > 0 and have[at_-1][0] == t[0]; k = at_ if before else at_+1; z = P[k-1][-1]; s = P[k]                       # split the end of the step before it, or the start of the one after it
            a, b = cut(z, s, min(d, 3.) if kind[t] == 'L' and s[0] == 'C' else max(d*.6, 6), before); m = a[-1]; new, q = (b, m) if before else (a, z)
            new = (new[-1],) if kind[t] == 'L' else new[1:] if len(new) == 4 else tuple(tuple(q[i_]+(new[-1][i_]-q[i_])*f for i_ in (0, 1)) for f in (1/3, 2/3, 1))
            P[k:k+1] = [a, op(kind[t], new, t)] if before else [op(kind[t], new, t), b]
        n = type(p)(); n.hole = p.hole; n.p = P; paths[i] = n
    return paths, done
