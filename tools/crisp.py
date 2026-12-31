"""crisp.py : the outlines of the fixed fonts, cut from the variable font without shards.
Joining overlapping parts on whole units leaves slivers of one to four units where two edges cross. Here the parts are joined on the exact
drawing (fractions kept, sixty-four times finer), what is too small to be drawn on purpose is taken out, and only then the points go to whole units."""
import math, pathops; from array import array
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib.tables import _g_l_y_f as G
Z = 64; SMALL = 1.7          # finer grid; the shortest edge that counts as drawn, in units

def joined(val, k):          # the parts as one path. k > 0: each part moved by one or two hundredths of a unit
    p = pathops.Path(); pen = p.getPen(); i = -1
    for o, a in val:
        i += o == 'moveTo'; u, v = ((i*k) % 5-2)*.01*(k > 0), ((i*k*2+1) % 5-2)*.01*(k > 0)
        getattr(pen, o)(*(((x+u)*Z, (y+v)*Z) for x, y in a)) if o not in ('closePath', 'endPath') else pen.closePath()
    p.simplify(fix_winding=True, keep_starting_points=True); return p

def union(val):
    for k in range(9):          # where three edges meet in one point the join can fail: then once more with the parts moved by less than can be seen
        try: p = joined(val, k); break
        except pathops.PathOpsError:
            if k == 8: raise
    out = []; V = pathops.PathVerb
    for v, a in p:
        a = [(x/Z, y/Z) for x, y in a]
        if v == V.MOVE: at = first = a[0]; segs = []
        elif v in (V.LINE, V.QUAD): segs.append([at, *a]); at = a[-1]
        elif v == V.CLOSE:
            if math.dist(at, first) > 1e-6: segs.append([at, first])
            out.append([z for z in segs if far(z) > 1e-6])
        else: raise SystemExit(v)
    return out

def far(s): return max(math.dist(s[0], q) for q in s[1:])
def meet(a, b):          # where the line along the end of segment a crosses the line along the start of b
    p, q, r, s = a[-2], a[-1], b[0], b[1]; d = (q[0]-p[0])*(s[1]-r[1])-(q[1]-p[1])*(s[0]-r[0]); L = math.dist(p, q)*math.dist(r, s)
    if L < 1e-9 or abs(d)/L < .12: return None
    t = ((r[0]-p[0])*(s[1]-r[1])-(r[1]-p[1])*(s[0]-r[0]))/d; return p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
def pt(s, t): return ((1-t)*s[0][0]+t*s[1][0], (1-t)*s[0][1]+t*s[1][1]) if len(s) == 2 else tuple((1-t)**2*s[0][j]+2*t*(1-t)*s[1][j]+t*t*s[2][j] for j in (0, 1))
def ang(a, b): u, v = (a[-1][0]-a[-2][0], a[-1][1]-a[-2][1]), (b[1][0]-b[0][0], b[1][1]-b[0][1]); return math.degrees(abs(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1])))
def off(p, L):          # how far a point lies from a run of points
    m = 9e9
    for a, b in zip(L, L[1:]): d = (b[0]-a[0])**2+(b[1]-a[1])**2; t = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/d)) if d else 0; m = min(m, math.hypot(p[0]-a[0]-t*(b[0]-a[0]), p[1]-a[1]-t*(b[1]-a[1])))
    return m
def fuse(a, b, most):          # one curve in place of two that run on smoothly, when it stays on them; else None
    if ang(a, b) > 6: return None
    x = meet([a[0], a[1]], [b[-2], b[-1]]) if len(a) == 3 or len(b) == 3 else None; T = [i/8 for i in range(1, 8)]; run = [pt(a, t) for t in T]+[a[-1]]+[pt(b, t) for t in T]; best = None
    for new in ([[a[0], x, b[-1]]] if x else [])+[[a[0], b[-1]]]:
        if len(new) == 3 and ((x[0]-a[0][0])*(a[1][0]-a[0][0])+(x[1]-a[0][1])*(a[1][1]-a[0][1]) <= 0 or (b[-1][0]-x[0])*(b[-1][0]-b[-2][0])+(b[-1][1]-x[1])*(b[-1][1]-b[-2][1]) <= 0): continue
        L = [pt(new, i/40) for i in range(41)]; e = max(off(q, L) for q in run); best = (e, new) if e <= most and (best is None or e < best[0]) else best
    return best
SHORT = 16
def merge(c):          # a leftover of a curve beside a crossing is too short for whole units: it becomes part of the curve it came from
    dead = set()
    while len(c) > 3:
        i = min((i for i in range(len(c)) if id(c[i]) not in dead), key=lambda i: far(c[i]), default=None)
        if i is None or far(c[i]) >= SHORT: break
        o = []
        for k, (a, b) in ((i-1, (c[i-1], c[i])), (i, (c[i], c[(i+1) % len(c)]))):
            z = fuse(a, b, .45) if len(a) == 3 or len(b) == 3 else None
            if z: o.append((z[0], k % len(c), z[1]))
        if o:
            _, k, new = min(o, key=lambda z: z[0]); j = (k+1) % len(c); c[k] = new; c.pop(j)
        else: dead.add(id(c[i]))
    for i, z in enumerate(c):          # and one that is all but straight is straight
        if len(z) == 3 and far(z) < SHORT and off(z[1], [z[0], z[2]]) < .5: c[i] = [z[0], z[2]]
    return c
def area(c): P = [q for s in c for q in s[:-1]]; return abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2
def tidy(c):
    while len(c) > 3:
        i = min(range(len(c)), key=lambda i: far(c[i]))
        if far(c[i]) >= SMALL: break
        a, b = c[i-1], c[(i+1) % len(c)]; mid = ((c[i][0][0]+c[i][-1][0])/2, (c[i][0][1]+c[i][-1][1])/2); x = meet(a, b); x = x if x and math.dist(x, mid) < 1.3*SMALL else c[i][0] if len(a) == 3 and len(b) == 2 else c[i][-1] if len(a) == 2 and len(b) == 3 else mid
        a[-1] = x; b[0] = x; c.pop(i)
    i = 0
    while len(c) > 3 and i < len(c):          # two straight edges in one line are one edge
        a, b = c[i-1], c[i]
        if len(a) == len(b) == 2:
            L = math.dist(a[0], b[1]); off = abs((b[1][0]-a[0][0])*(b[0][1]-a[0][1])-(b[1][1]-a[0][1])*(b[0][0]-a[0][0]))/L if L > 1e-6 else 9
            if off < .35 and (a[1][0]-a[0][0])*(b[1][0]-b[0][0])+(a[1][1]-a[0][1])*(b[1][1]-b[0][1]) > 0: a[1] = b[1]; c.pop(i); continue
        i += 1
    return c

def nospur(q):          # where the outline runs out by a few units and straight back again: the tip goes
    i = 0
    while len(q) > 3 and i < len(q):
        (a, fa), (b, fb), (c, fc) = q[i-1], q[i], q[(i+1) % len(q)]; u, v = (b[0]-a[0], b[1]-a[1]), (c[0]-b[0], c[1]-b[1])
        short = (fa and fb and math.hypot(*u) < 8) or (fb and fc and math.hypot(*v) < 8)
        if short and abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1]))) > 168: q.pop(i); i = max(i-2, 0); continue
        i += 1
    return [z for i, z in enumerate(q) if z != q[i-1]]

def outline(val):
    """a compiled glyph from the exact outline, or None when it has no ink"""
    P, F, E = [], [], []; r = lambda p: (math.floor(p[0]+.5), math.floor(p[1]+.5))
    for c in union(val):
        if len(c) < 2 or area(c) < 30: continue
        c = merge(tidy(c)); pts = []; n = len(c); H = [r(z[1]) if len(z) == 3 else None for z in c]
        for i, z in enumerate(c):
            a = c[i-1]; x = r(z[0]); m = ((H[i-1][0]+H[i][0])/2, (H[i-1][1]+H[i][1])/2) if H[i-1] and H[i] else None
            if m and ang(a, z) < 4 and math.dist(m, z[0]) < .75: x = None          # midway between two handles: left to the format, which knows half units
            elif (H[i-1] or H[i]) and ang(a, z) < 4:          # a smooth point settles where the curve runs straightest through it
                u, v = H[i-1] or r(a[0]), H[i] or r(z[1]); x = min(((x[0]+i_, x[1]+j_) for i_ in (-1, 0, 1) for j_ in (-1, 0, 1)), key=lambda p: ang([u, p], [p, v])+2.2*math.dist(p, z[0])**2 if p not in (u, v) else 99)
            if x: pts.append((x, 1))
            if H[i]: pts.append((H[i], 0))
        q = [z for i, z in enumerate(pts) if not (z == pts[i-1])]          # no point twice
        q = nospur(q)
        if len(q) < 3: continue
        if not any(f for _, f in q):          # a round of handles only gets one real point, where that is a whole unit
            k = next((i for i in range(len(q)) if all((q[i-1][0][j]+q[i][0][j]) % 2 == 0 for j in (0, 1))), 0); m = tuple(math.floor((q[k-1][0][j]+q[k][0][j])/2+.5) for j in (0, 1)); q = [(m, 1)]+q[k:]+q[:k]
        P += [z[0] for z in q]; F += [z[1] for z in q]; E.append(len(P)-1)
    if not P: return None
    g = G.Glyph(); g.numberOfContours = len(E); g.coordinates = G.GlyphCoordinates(P); g.flags = array('B', F); g.endPtsOfContours = E; g.program = G.ttProgram.Program() if hasattr(G, 'ttProgram') else None
    if g.program is None: from fontTools.ttLib.tables.ttProgram import Program; g.program = Program()
    g.program.fromBytecode(b''); return g

def recut(f, vf, loc, names=None):
    """gives the fixed font f the clean outlines of the variable font vf at this place; widths, names, features and composites stay. names: only these glyphs"""
    gs = vf.getGlyphSet(location=loc); g = f['glyf']; done = 0
    for n in names or f.getGlyphOrder():
        q = g[n]
        if not q.isComposite() and q.numberOfContours < 1: continue
        p = DecomposingRecordingPen(gs); gs[n].draw(p)
        if q.isComposite():          # an accent that stands clear stays a part of its own; a hook or cedilla that grows out of the letter is joined to it
            if not touching(q, gs, g, p.value): continue
        new = outline(p.value)
        if new is None: raise SystemExit('no ink left in '+n)
        new.recalcBounds(g); adv, _ = f['hmtx'][n]; g[n] = new; f['hmtx'][n] = (adv, new.xMin); done += 1
    return done

def touching(q, gs, g, val):
    """does one part of this composite lie over another? Then the joined shape has another number of outlines than the parts one by one"""
    n = 0
    for c in q.components: p = DecomposingRecordingPen(gs); gs[c.glyphName].draw(p); n += len(union(p.value))
    return len(union(val)) != n
