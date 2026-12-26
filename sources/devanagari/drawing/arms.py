"""the ends of the arms of the half letters: how much longer (e), how slanted the cut (s: -1 the lower corner leads, 1 the upper corner leads), and how far the next letter moves (d).
data/arms.json holds one choice for every form for the whole range of weights: one figure for every weight, neighbours close to each other"""
import json, math
from outline import Path, poly, flat; from deva import DATA, ROW
def corners(end, e, s):
    """the two corners of the end, moved: e along the way the arm runs, and s thicknesses of slant, half each"""
    a, b = end; l = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; n = ((b[1]-a[1])/l, -(b[0]-a[0])/l)
    if n[0] < 0: n = (-n[0], -n[1])
    k = lambda p, q: e+s*l/2*(1 if p[1] > q[1] else -1); ka, kb = k(a, b), k(b, a); lo = min(ka, kb); ka, kb = (ka-lo+max(lo, 0), kb-lo+max(lo, 0)) if lo < 0 else (ka, kb)          # the cut never runs back into the arm
    return (a[0]+n[0]*ka, a[1]+n[1]*ka), (b[0]+n[0]*kb, b[1]+n[1]*kb)
def load():
    z = json.load(open(DATA+'arms.json'))
    for A in RINGS:          # an arm that runs into a ring has an ending of its own there, thinner at the tip
        if A not in z: continue
        t = z[A]['to']; hit = {b for b in t if ring(b, RINGS[A])}; ks = {t[b] for b in hit}
        for k in ks:
            if any(t[b] == k for b in t if b not in hit): z[A]['cuts'].append(z[A]['cuts'][k-1]); t.update({b: len(z[A]['cuts']) for b in hit if t[b] == k})
        z[A]['tip'] = sorted({t[b] for b in hit})
    return z
RINGS = {**dict.fromkeys(('ma.h', 'ma.s.h', 'bha.h', 'bha.s.h', 'na.o.h'), ('ma', 'bha')), 'ma.y.h': ('tha',), 'bha.y.h': ('tha',)}; ring = lambda b, to: b.split('_')[0].split('.')[0] in to
def under(g, x, y):
    """the edge of the letter g nearest to the height y, x units from its left"""
    r = [y0+(x-x0)*(y1-y0)/(x1-x0) for p in g['p'] for o in [flat(p, 12)] for (x0, y0), (x1, y1) in zip(o, o[1:]+o[:1]) if min(x0, x1) <= x < max(x0, x1)]; return min(r, key=lambda v: abs(v-y), default=y)
D_ = load(); first = lambda b: 'ta_ra' if b.startswith('ta_ra') else b if b in ('ka_ssa', 'ja_nya', 'sha_ra') else b.split('_')[0].split('.')[0]
KIN = dict(pha=('pha_n', 'pa'), pa=('pha',), ssa=('pa',), kha=('kha_n', 'ya'), ya=('kha',), tha=('ya',), sha=('sa',), sa=('sha', 'ra'), ra=('sa',), ba=('va',), va=('ba',), ka=('va',), ma=('bha',), bha=('ma',), ja=('ja_n',), jha=('ja',), dha=('gha',), gha=('dha',), ga=('ga_n',))          # letters that begin alike: a pair that no word list held takes the ending of its kin
def look(A, b):
    """under which name the pair A b is kept, or None where the plain ending is right"""
    z = D_.get(A)
    if not z: return None
    ok = z.get('clean', ()); f = first(b)
    for n in (b, f):
        if n in z['to']: return n
        if n in ok: return None
    return next((n for n in KIN.get(f, ()) if n in z['to']), None) if '.' not in b or b.endswith('.h') else None
def which(A, b):
    """the ending that the half letter A takes before b: 0 is the plain one"""
    n = look(A, b); return D_[A]['to'][n] if n else 0
def move(A, T, b, i):
    n = look(A, b); return D_[A]['d'][str(T)][n][i] if n else 0
def ended(g, end, new, tip=None):
    """the letter with the end of its arm redrawn between two new corners. tip (x, y): from x on the underside of the arm lies y units higher"""
    if tip: lo = min((0, 1), key=lambda i: new[i][1]); up = (new[lo][0], new[lo][1]+tip[1]); notch = [('L', (tip[0], new[lo][1])), ('L', (tip[0], up[1])), ('L', up)]; way = lambda i: ([*notch, ('L', new[1-i])] if i == lo else [('L', new[i]), *notch[::-1]])
    else: way = lambda i: [('L', new[i]), ('L', new[1-i])]
    fine = lambda q, z: abs(q[0]-z[0])+abs(q[1]-z[1]) < .2; out = []; done = 0
    for p in g['p']:
        q = Path(); q.hole = p.hole; q.p = []; last = None; pts = [c[-1] for c in p.p]
        for c in p.p:
            if not p.hole and not done and c[0] == 'L' and last is not None:
                i = next((i for i in (0, 1) if fine(last, end[i]) and fine(c[-1], end[1-i])), None)
                if i is not None: q.p += way(i); done = 1
            q.p.append(c); last = c[-1]
        if not done and not p.hole and pts and any(fine(pts[-1], end[i]) and fine(pts[0], end[1-i]) for i in (0, 1)): i = 0 if fine(pts[-1], end[0]) else 1; q.p += way(i); done = 1
        out.append(q)
    return out if done else None
def apply(G, J, T, wt):
    i_ = round(wt/100)-1
    for A, z in D_.items():
        g = G.get(A)
        if not g or not g.get('end'): continue
        end = [tuple(q) for q in g['end']]; w = g['w']; mine = {b: v+move(A, T, b, i_) for (a, b), v in J.items() if a == A}; mine.update({b: move(A, T, b, i_) for b in G if b not in mine and '.a' not in b and G[b].get('p') and look(A, b)}); mx = max(0, max(mine.values(), default=0)); W = round(w+mx)          # where the next letter starts, for all endings alike: the widths stay the same, only the end of the arm changes
        def line_(ps):
            if not mx or not g['headline']: return ps
            q = [v[-1] for v in ps[-1].p]; X, x0 = max(v[0] for v in q), min(v[0] for v in q); return ps[:-1]+[poly(x0, q[0][1], X+mx, q[0][1], X+mx, q[2][1], x0, q[2][1])]
        for k, c in enumerate(z['cuts'], 1):
            new = corners(end, *c[str(T)][i_]); tip = None
            if k in z.get('tip', ()):
                b = next(b for b in z['to'] if z['to'][b] == k and b in G); lo_ = min(q[1] for q in end); X = min(q[0] for p in G[b]['p'][:-1] for c_ in p.p for q in (c_[-1],) if q[1] < lo_); tip = (min(w+mine.get(b, move(A, T, b, i_))+X+.55*ROW['now']['v'], min(q[0] for q in new)-1), ROW['now']['thin']); at = w+mine.get(b, move(A, T, b, i_))
                if not ring(b, ('ma', 'bha')): tip = (tip[0], min(24, max(0, under(G[b], max(q[0] for q in new)-at, lo_)-lo_)))
            ps = ended(g, end, new, tip)
            if ps is None: print('no end found', A, T, wt); ps = g['p']
            G[f'{A}.a{k}'] = dict(g, p=line_(ps), end=list(new), w=W)
        G[A] = dict(g, p=line_(g['p']), w=W)
        for b, v in mine.items():
            v = round(w+v)-W if look(A, b) else round((v-mx)/3)*3; J[A, b] = v; k = which(A, b)          # a pair with a join of its own is kept to the unit
            if k: J[f'{A}.a{k}', b] = v
def rules(G):
    """the font picks the ending by the letter that follows"""
    by = {}
    for A, z in D_.items():
        for b in G:
            k = which(A, b) if b[0].islower() and '.a' not in b else 0
            if k and f'{A}.a{k}' in G and G[b].get('top') is not None or (k and b.endswith('.h')): by.setdefault((A, k), []).append(b)
    if not by: return ''
    ks = sorted({k for _, k in by}); f = ''.join(f'lookup arm{k} {{\n'+''.join(f'  sub {A} by {A}.a{k};\n' for A, j in by if j == k)+f'}} arm{k};\n' for k in ks); g = {}
    for (A, k), bs in by.items(): g.setdefault((k, tuple(sorted(bs))), []).append(A)
    return f+'feature psts {\n'+''.join(f"  sub [{' '.join(v)}]' lookup arm{k} [{' '.join(b)}];\n" for (k, b), v in g.items())+'} psts;\n'
