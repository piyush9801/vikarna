"""smooth points stay smooth. Where two curves run on into each other, the point and its two handles stand on one line. In a weight that was worked out from two others, and after
rounding to whole units, they may miss that line by a degree or two: the eye sees a corner. Here the handles, and only if they cannot do it the point, move by a unit or two until the three
stand on one line, in every drawn weight and as well as possible in the weights between them"""
import math, itertools, numpy as np
AT = 20., 70., 104., 170.            # where Thin, Regular, Bold and Black stand
MID = ((0, 1, (.26, .6)), (1, 2, (.3, .62)), (2, 3, (.5,)))            # ExtraLight and Light, Medium and SemiBold, ExtraBold: how far they stand on the way between two drawings
def angle(a, n, b):
    u, v = n-a, b-n; return np.degrees(np.arctan2(u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0], (u*v).sum(-1)))
S1 = np.array(sorted(itertools.product(range(-2, 3), repeat=2), key=lambda q: q[0]**2+q[1]**2), float)
def lineup(fonts, worst=.75, tell=None):
    """fonts: the reading cut in Thin, Regular, Bold, Black, then the headline cut"""
    done = []; left = []
    for g in fonts[1]:
        C = [list(map(list, f[g.name].contours)) for f in fonts]
        for ci in range(len(C[1])):
            K = [c[ci] for c in C]; T = [p.type for p in K[1]]; n = len(T); Z = np.array([[(p.x, p.y) for p in k] for k in K], float)
            for i in range(n):
                j, k = i-1, (i+1) % n
                if T[i] is None or T[j] and T[k]: continue
                P = Z[:, [j % n, i, k]]; len_ = np.minimum(np.hypot(*(P[:, 1]-P[:, 0]).T), np.hypot(*(P[:, 2]-P[:, 1]).T))
                if (len_ < 3).any(): continue
                def own(P): return np.abs(angle(P[:, 0], P[:, 1], P[:, 2]))
                def between(P, m):
                    """the worst angle in the weights between drawing m and its neighbours, and halfway to the other cut"""
                    o = 0.
                    for a, b, ts in MID:
                        for c in (0, 4):
                            if m in (a+c, b+c):
                                for t in ts: q = P[a+c]+(P[b+c]-P[a+c])*t; o = max(o, abs(angle(*q)))
                    q = (P[m]+P[(m+4) % 8])/2; return max(o, abs(angle(*q)))
                e = own(P); s = np.sort(e)
                if s[4] > .8 or e.max() > 9: continue          # a real corner, in most of the drawings
                was = max(e.max(), max(between(P, m) for m in range(8)))
                if was < worst: continue
                hard = T[j] is not None, T[k] is not None      # a straight side: its far end is a point of its own and stays
                for _ in range(3):
                    moved = False
                    for m in sorted(range(8), key=lambda m: -max(own(P)[m], .7*between(P, m))):
                        now = max(own(P)[m]*1.3, between(P, m))
                        if now < worst*.6: continue
                        A = P[m, 0]+(S1[:1] if hard[0] else S1); B = P[m, 2]+(S1[:1] if hard[1] else S1); N = P[m, 1]+S1[:9]
                        a, q, b = (x.reshape(-1, 2) for x in (np.broadcast_to(A[:, None, None], (len(A), len(N), len(B), 2)), np.broadcast_to(N[None, :, None], (len(A), len(N), len(B), 2)), np.broadcast_to(B[None, None], (len(A), len(N), len(B), 2))))
                        t = np.abs(angle(a, q, b)); cost = t*2.2+.16*np.hypot(*(a-Z[m, j]).T)+.16*np.hypot(*(b-Z[m, k]).T)+1.1*np.hypot(*(q-Z[m, i]).T)
                        top = np.argsort(cost)[:60]; best = None
                        for x in top:
                            R = P.copy(); R[m] = a[x], q[x], b[x]; w = cost[x]+1.2*between(R, m)
                            if best is None or w < best[0]: best = (w, R)
                        if best and not np.array_equal(best[1][m], P[m]) and max(own(best[1])[m]*1.3, between(best[1], m)) < now-.05: P = best[1]; moved = True
                    if not moved: break
                end = max(own(P).max(), max(between(P, m) for m in range(8)))
                if end > was-.1: left.append((g.name, round(was, 1), tuple(Z[2, i]))); continue
                for m in range(8):
                    for z, ix in zip(P[m], (j % n, i, k)):
                        if (z != Z[m, ix]).any(): K[m][ix].x, K[m][ix].y = (int(v) if v == int(v) else v for v in map(float, z)); Z[m, ix] = z
                done.append((g.name, round(was, 1), round(end, 1))); end > worst and left.append((g.name, round(end, 1), tuple(Z[2, i])))
    return done, left
