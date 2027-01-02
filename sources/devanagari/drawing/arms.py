"""the ends of the arms of the half letters: how much longer (e), how slanted the cut (s: -1 the lower corner leads, 1 the upper corner leads), and how far the next letter moves (d).
data/arms.json holds one choice for every form for the whole range of weights: one figure for every weight, neighbours close to each other"""
import json, math
from outline import Path, poly, flat, lines, split, at; from deva import DATA, ROW
def corners(end, e, s):
    """the two corners of the end, moved: e along the way the arm runs, and s thicknesses of slant, half each"""
    a, b = end; l = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; n = ((b[1]-a[1])/l, -(b[0]-a[0])/l)
    if n[0] < 0: n = (-n[0], -n[1])
    k = lambda p, q: e+s*l/2*(1 if p[1] > q[1] else -1); ka, kb = k(a, b), k(b, a); lo = min(ka, kb); ka, kb = (ka-lo+max(lo, 0), kb-lo+max(lo, 0)) if lo < 0 else (ka, kb)          # the cut never runs back into the arm
    return (a[0]+n[0]*ka, a[1]+n[1]*ka), (b[0]+n[0]*kb, b[1]+n[1]*kb)
# pairs set by hand: the next letter begins with a soft curve (ease.py), so it stands a little closer here or a hair of white stays between the two. {T: {place of the weight: how far it moves}}
HAND = {('dha.h', 'pa'): {'1': {0: -5}}, ('dha.h', 'pha'): {'1': {0: -6}}, ('la.h', 'pha'): {'1': {7: -31, 8: -30}},
        # the end of the arm and two strokes of the next letter left a white speck between them
        ('bha.h', 'ca'): {'0': {3: -4, 4: -4, 5: -5, 6: -7, 7: -3}, '1': {2: -4, 3: -4, 4: -3, 5: -4, 6: -3}}, ('ma.h', 'cha'): {'0': {0: -4, 1: -4, 2: -3, 3: -2, 5: -3, 6: -6, 7: -3}, '1': {0: -3, 1: -1}},
        ('ma.h', 'dha'): {'0': {0: -4, 1: -4, 2: -3}, '1': {0: -6, 1: -4, 2: -2}}, ('ma.h', 'gha'): {'0': {1: -2, 2: -3, 3: -2}, '1': {1: -1, 2: -1}},
        # the arm of half ka lands on the corner of ya: in the heavy weights the corner looked out below it
        ('ka.h', 'ya'): {'1': {4: 20, 5: 22, 6: 23, 7: 22, 8: 25}, '0': {3: 12, 4: 17, 5: 18, 6: 19, 7: 21, 8: 22}}}
# the same speck where the letters keep their places: the arm reaches deeper into the next letter. {pair: {drawing: how much longer, Thin to Black}}
LONG = {('ma.h', 'ca'): {'0': (0, 0, 0, 0, 2, 8, 21, 15, 8), '1': (0, 0, 5, 5, 6, 20, 16, 12, 5)}, ('ssa.h', 'ha'): {'0': (0, 0, 0, 2, 6, 24, 12, 4, 0), '1': (0, 0, 0, 3, 18, 9, 3, 0, 0)}}
# here only the lower corner of the arm reaches in, or the upper one comes out on the other side: how slanted the cut is
LEAD = {('pa.h', 'ha'): {'0': (.14, .42, .22, .1, .03, .03, .03, 0, 0), '1': (.2, .34, .14, .07, .02, .02, 0, 0, 0)}}

# halves whose arm ends inside the stroke of the next letter: before ga the end would come out again inside its bowl, as a thorn
TUCK = {A: 'ga' for A in ('ca.h', 'gha.h', 'tha.h', 'dha.h', 'pa.h', 'pha.h', 'pha_n.h', 'ka.h', 'ka_n.h', 'ta.h', 'ya.h', 'ya_n.h', 'ssa.h')}
# where ga starts after them, in Thin, Regular and Black; even steps between. {half: (headline drawing, text drawing)}
STAND = {'ca.h': ((318, 372, 476), (300, 384, 518)), 'gha.h': ((250, 298, 428), (282, 337, 415)), 'tha.h': ((386, 395, 487), (410, 425, 522)), 'dha.h': ((340, 361, 442), (368, 394, 475)),
         'pa.h': ((335, 345, 447), (372, 388, 476)), 'ya.h': ((262, 313, 426), (300, 343, 455)), 'ssa.h': ((348, 375, 444), (380, 408, 490))}; STAND['ya_n.h'] = STAND['ya.h']          # with the dot the same
def stand(A, T, wt): a, b, c = STAND[A][T]; t = (wt-400)/500; return a+(b-a)*(wt-100)/300 if wt < 400 else b+(c-b)*t
def load():
    z = json.load(open(DATA+'arms.json'))
    for (A, b), t in HAND.items():
        q = z.setdefault(A, dict(cuts=[], to={}, d={'0': {}, '1': {}}, clean=[])); q['to'].setdefault(b, 0)
        for T in '01': q['d'][T][b] = [t.get(T, {}).get(i, v) for i, v in enumerate(q['d'][T].get(b, [0]*9))]
    for A, b in TUCK.items():
        q = z.setdefault(A, dict(cuts=[], to={}, d={'0': {}, '1': {}}, clean=[])); q['cuts'].append(b); q['to'][b] = len(q['cuts']); q['clean'] = [n for n in q.get('clean', ()) if n != b]
        for T in '01': q['d'][T].setdefault(b, [0]*9)
    for (A, b), e in [*LONG.items(), *LEAD.items()]:
        q = z.setdefault(A, dict(cuts=[], to={}, d={'0': {}, '1': {}}, clean=[])); assert not q['to'].get(b), (A, b)
        q['cuts'].append({T: [[0, -v] if (A, b) in LEAD else [v, 0] for v in e[T]] for T in '01'}); q['to'][b] = len(q['cuts']); q['clean'] = [n for n in q.get('clean', ()) if n != b]
        for T in '01': q['d'][T].setdefault(b, [0]*9)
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
AIM = {(A, 'ga') for A in ('pha.h', 'pha_n.h', 'ka.h', 'ka_n.h', 'ta.h')}          # these arms fall steeply onto the flat start of ga: a piece of that cut would stay in sight beside it
def aimed(g, end, to):
    """where the next letter starts, so that the upper edge of the arm runs into the inner corner of its first stroke, and where that corner then is"""
    u = max(end, key=lambda q: q[1]); same = lambda a, b: abs(a[0]-b[0])+abs(a[1]-b[1]) < .2; V = ROW['now']['v']
    x, y = min(((max(a[0], b[0]), a[1]) for p in to['p'][:-1] for a, b in lines(p) if abs(a[1]-b[1]) < .3 and .5*V < abs(a[0]-b[0]) < 1.7*V and 150 < a[1] < 450), key=lambda q: q[0])          # the right end of the flat cut
    for p in g['p']:
        q = p.p; on = [c[-1] for c in q]
        for i, c in enumerate(q):
            if not same(on[i], u): continue
            n = (i+1) % len(q); back = c[2] if c[0] == 'C' else on[i-1]; ahead = q[n][1]
            for h in (back, ahead):
                if not any(same(h, e) for e in end) and abs(h[1]-u[1]) > 1: return u[0]+(u[0]-h[0])*(y-u[1])/(u[1]-h[1])-x, (x, y)
    raise ValueError('no edge found on the arm')
def tucked(g, end, to, at_, aim=None):
    """the letter with both corners of its arm moved along their own edges into the middle of the stroke of the next letter, which starts at `at_`. Same points as before, so it changes evenly with the weight. aim: a point of the next letter for the upper corner"""
    ink = [flat(p, 16) for p in to['p'][:-1 if to.get('headline', True) else None]]; same = lambda a, b: abs(a[0]-b[0])+abs(a[1]-b[1]) < .2
    def inside(x, y): return any(sum((y0 > y) != (y1 > y) and x < x0+(y-y0)*(x1-x0)/(y1-y0) for (x0, y0), (x1, y1) in zip(o, o[1:]+o[:1])) % 2 for o in ink)
    out = [p.map(lambda *q: q) for p in g['p']]; new = [None, None]
    for p in out:
        q = p.p; n = len(q); on = [c[-1] for c in q]
        for i in range(n):
            j = (i+1) % n; e = next((e for e in (0, 1) if same(on[i], end[e]) and same(on[j], end[1-e])), None)
            if e is None or new[0]: continue
            j = j if q[j][0] != 'M' or not same(on[-1], on[0]) or i != n-1 else 1
            for k, c, h, side in ((e, i, q[i][2] if q[i][0] == 'C' else on[i-1], 0), (1-e, j, q[(j+1) % n][1] if q[(j+1) % n][0] == 'C' else on[(j+1) % n], 1)):
                x, y = on[c]; dx, dy = x-h[0], y-h[1]; l = math.hypot(dx, dy); dx, dy = dx/l, dy/l; run = []; f = (c+1) % n
                C = (on[c-1], *q[c][1:]) if side == 0 and q[c][0] == 'C' else (q[f][3], q[f][2], q[f][1], on[c]) if side == 1 and q[f][0] == 'C' else None; W_ = [(0., 1., x, y)]          # the edge that ends in this corner, and every place on it: how far back from the corner, and where
                for u in range(399, -1, -1) if C else ():
                    a, b = at(C, u/400)[0]; W_.append((W_[-1][0]+math.hypot(a-W_[-1][2], b-W_[-1][3]), u/400, a, b))
                way = lambda t: next((z[1:] for z in W_ if z[0] >= -t), None) if C and t < 0 else (None, x+dx*t, y+dy*t)
                for t in range(-240, 121):
                    z = way(t/2)
                    if z and inside(z[1]-at_, z[2]): run.append(t/2)
                    elif run: break
                m = (run[0]+run[-1])/2 if run else 0; u, *new[k] = way(m); new[k] = tuple(new[k]); to_ = lambda v: (v[0]+dx*m, v[1]+dy*m)
                if aim and y > end[1-k][1]: u = None; new[k] = (aim[0]+at_, aim[1]); to_ = lambda v, sx=aim[0]+at_-x, sy=aim[1]-y: (v[0]+sx, v[1]+sy)
                if u is not None and C:          # the corner goes back: the curve is cut there and keeps its bend
                    D = split(C, 0., u)
                    if side == 0: q[c] = ('C', *D[1:])
                    else: q[c] = q[c][:-1]+(D[3],); q[f] = ('C', D[2], D[1], D[0])
                elif side == 0: q[c] = q[c][:-2]+(to_(q[c][-2]), new[k]) if q[c][0] == 'C' else (q[c][0], new[k])
                else:
                    q[c] = q[c][:-1]+(new[k],)
                    if q[f][0] == 'C': q[f] = ('C', to_(q[f][1]))+q[f][2:]
    return out, (new if new[0] and new[1] else None)
def apply(G, J, T, wt):
    i_ = round(wt/100)-1
    for A, z in D_.items():
        g = G.get(A)
        if not g or not g.get('end'): continue
        end = [tuple(q) for q in g['end']]; w = g['w']; s_, aim = aimed(g, end, G[TUCK[A]]) if (A, TUCK.get(A)) in AIM else (stand(A, T, wt) if A in TUCK else 0, None); mine = {b: v+move(A, T, b, i_) for (a, b), v in J.items() if a == A}; mine.update({b: move(A, T, b, i_) for b in G if b not in mine and '.a' not in b and G[b].get('p') and look(A, b)}); mine.update({b: s_-w for b in mine if A in TUCK and look(A, b) == TUCK[A]}); mx = max(0, max(mine.values(), default=0)); W = round(w+mx)          # where the next letter starts, for all endings alike: the widths stay the same, only the end of the arm changes
        def line_(ps):
            if not mx or not g['headline']: return ps
            q = [v[-1] for v in ps[-1].p]; X, x0 = max(v[0] for v in q), min(v[0] for v in q); return ps[:-1]+[poly(x0, q[0][1], X+mx, q[0][1], X+mx, q[2][1], x0, q[2][1])]
        for k, c in enumerate(z['cuts'], 1):
            if k not in z['to'].values(): continue          # an ending that no letter asks for
            if isinstance(c, str):
                ps, new = tucked(g, end, G[c], w+mine[c], aim)
                if new is None: print('no end found', A, T, wt); ps, new = g['p'], end
                G[f'{A}.a{k}'] = dict(g, p=line_(ps), end=list(new), w=W); continue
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
