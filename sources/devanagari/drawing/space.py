"""the white around the letters. data/space.json holds, for each cut and weight, how many units every letter gets at its left and its right on top of the drawing.
It is applied after the half letters have found their places, and what a letter moves is taken back from the distance of each join: the joins stay as they were, to the unit"""
import json; import deva; from outline import poly, shift
ROOM = json.load(open(deva.DATA+'space.json'))
def table(T, wt): return ROOM[str(T)][str(wt)]
def of(n, S):
    """the room of a glyph: its own, or that of the letter it is made from"""
    b = n.split('.')[0]; b = dict(ii='i', ai='e', eCandra='e', aCandra='a', oMatra='aaMatra', auMatra='aaMatra', oCandra='aaMatra', iiMatra='aaMatra').get(b, b)
    for m in (b, b.replace('_n', ''), b[:-3] if b.endswith('_ra') else b, b.replace('_n', '').removesuffix('_ra')):
        if m in S: return S[m]
    for e in ('_uu', '_u', '_ri'):          # a letter and the sign under it in one drawing
        if b.endswith(e) and b.removesuffix(e) in S: return S[b.removesuffix(e)]
    return S.get(b.split('_')[0], (0, 0)) if not b.startswith(('iMatra', 'line')) else S.get('aaMatra', (0, 0))
def moved(p, dx): return shift([p], dx)[0]
LINE = 0
def bar(p, w):
    """a headline: a box that ends 5 units behind the letter, at the height of the headline (the arm of a half letter can end there too, and must keep its length)"""
    q = [c[-1] for c in p.p]; return abs(max(y for _, y in q)-LINE) < 1 and len(p.p) in (4, 5) and all(c[0] != 'C' for c in p.p) and abs(max(x for x, _ in q)-w-5) < 3 and len({round(y, 1) for _, y in q}) == 2
def headline(p, x1, dx):
    q = [c[-1] for c in p.p]; x0 = min(x for x, _ in q); y0, y1 = sorted({round(y, 4) for _, y in q})[0], sorted({round(y, 4) for _, y in q})[-1]; x0 = x0 if x0 < -4 else x0+dx; o = poly(x0, y0, x1, y0, x1, y1, x0, y1); o.hole = False; return o
def roomy(g, a, b):
    w = g['w']+a+b; r = dict(g, p=[headline(p, w+5, a) if bar(p, g['w']) else moved(p, a) for p in g['p']], w=w)
    if g.get('top') is not None: r['top'] = g['top']+a
    if g.get('bot'): r['bot'] = (g['bot'][0]+a, g['bot'][1])
    if 'dx' in g: r['dx'] = g['dx']+a
    if g.get('end'): r['end'] = [(x+a, y) for x, y in g['end']]
    return r
def apply(G, J, T, wt, VOWEL, OVER):
    global LINE
    S = table(T, wt); LINE = 14*(48 if T else 45)
    made = {**{n: m for n, (u, m) in VOWEL.items()}}; made.update({n: made[b] for n, (u, b, m) in OVER.items() if b in made}); old = {n: g['w'] for n, g in G.items()}; na, ends = len(G['a']['p']), {}
    A, B = of('a', S), of('aaMatra', S); wa = G['a']['w']
    for n, g in list(G.items()):
        if g.get('mark') or not g['w'] or n.startswith(('iMatra', 'line')): continue
        if n in made:          # a letter and an upright sign in one glyph: both get their room
            C = of(made[n], S); d = A[0]+A[1]+C[0]; w = g['w']+sum(A)+sum(C); ps = [headline(p, wa+sum(A)+5, A[0]) if i < na and bar(p, wa) else moved(p, A[0]) if i < na else p for i, p in enumerate(g['p'])]
            for i in range(na, len(ps)):
                q = [c[-1] for c in ps[i].p]
                if bar(ps[i], g['w']): p = moved(ps[i], -wa); ps[i] = moved(headline(p, w-wa-sum(A)+5, C[0]), wa+sum(A))
                else: ps[i] = moved(ps[i], d)
            G[n] = dict(g, p=ps, w=w, top=g['top']+d); continue
        a, b = of(n, S)
        if '.h' in n: b = 0          # the arm of a half letter reaches the next one: its right side is the join
        G[n] = roomy(g, a, b); ends[n] = a
    far = {}
    for (h, b), v in J.items(): J[h, b] = v-ends.get(b, 0); far[h] = max(far.get(h, 0), J[h, b])
    fam = {}
    for h, v in far.items(): k = h.split('.a')[0] if '.a' in h[2:] and h.split('.a')[-1].isdigit() else h; fam[k] = max(fam.get(k, 0), v)
    for h in {h for h, _ in J}:          # the headline of a half letter runs on to where the furthest letter begins
        m = fam[h.split('.a')[0] if '.a' in h[2:] and h.split('.a')[-1].isdigit() else h]
        if m <= 0: continue
        g = G[h]; G[h] = dict(g, p=[headline(p, g['w']+m+5, 0) if g.get('headline') and bar(p, g['w']) else p for p in g['p']], w=g['w']+m)
        for k in [k for k in J if k[0] == h]: J[k] -= m
    im = deva.IM[T]; s = of('aaMatra', S); deva.IM[T] = lambda L: roomy(im(L), *s); G['iMatra.0'] = roomy(G['iMatra.0'], *s)
