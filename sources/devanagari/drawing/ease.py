"""a curve that grows out of a straight: as in the Latin (sources/pen.py, eased), it starts further back on its straight, almost flat, and tightens steadily.
A circle set against a line has its whole roundness at once, and the eye sees the place. Points move only along the straight they lie on, in all weights or in none"""
import os, sys, math, numpy as np
sys.path.append(os.path.normpath(os.path.dirname(os.path.abspath(__file__))+'/../..')); from pen import lead
FLAT = .026          # how far two directions may be apart and still count as one: a degree and a half
def unit(v): n = math.hypot(*v); return v/n if n > 1e-6 else None
def soft(l, c, end):
    """does the curve c run into the line l at its start (0) or its end (1)?"""
    if math.dist(l[0], l[3]) <= 8: return None          # too short to say: no vote
    u = unit(l[3]-l[0]); v = unit(c[1]-c[0]) if end == 0 else unit(c[3]-c[2]); return v is not None and abs(u[0]*v[1]-u[1]*v[0]) < FLAT and u@v > 0
def eased(Z):
    """Z: one piece as rows of steps (is it a line, four places), one row for every weight"""
    n = len(Z[0]); M = len(Z); out = [[(l, np.array(c, float)) for l, c in z] for z in Z]
    if n < 3: return Z
    line = [all(z[i][0] for z in Z) for i in range(n)]; curve = [not any(z[i][0] for z in Z) for i in range(n)]
    def joined(i, end):
        j = (i-1) % n if end == 0 else (i+1) % n
        if not line[j]: return False
        v = [soft(z[j][1], z[i][1], end) for z in Z]; return any(v) and False not in v
    J = {(i, e): joined(i, e) for i in range(n) if curve[i] for e in (0, 1)}
    for i in range(n):
        if not curve[i] or not (J[i, 0] or J[i, 1]): continue
        R = []
        for z in Z:
            c = z[i][1]; ex = []
            for e in (0, 1):
                if not J[i, e]: ex.append(None); continue
                j = (i-1) % n if e == 0 else (i+1) % n; k = (i-2) % n if e == 0 else (i+2) % n; l = z[j][1]; L = math.dist(l[0], l[3]); u = unit(l[3]-l[0])
                ex.append((L*(.47 if J.get((k, 1-e)) else .72), tuple(map(float, -u if e == 0 else u))) if L > 8 else None)
            if math.dist(c[0], c[3]) < 12: R.append(None); continue
            R.append(lead(tuple(tuple(map(float, p)) for p in c), *ex) if ex != [None, None] else None)
        if sum(r is None for r in R) > M//6: continue          # it cannot be done in most weights: it stays in all
        for z, r in zip(out, R):
            if r is None: continue
            r = np.array(r); z[i] = (False, r)
            if J[i, 0]: q = z[(i-1) % n][1]; z[(i-1) % n] = (True, straight(q[0], r[0]))
            if J[i, 1]: q = z[(i+1) % n][1]; z[(i+1) % n] = (True, straight(r[3], q[3]))
    return out
def straight(a, b): return np.array([a, a+(b-a)/3, b-(b-a)/3, b])
