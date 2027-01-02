"""Draws the 36 Devanagari masters: draw.py [OUT], and with ITAL=1 the italic ones. Without OUT they go to sources/devanagari, over the ones that are there.
Nine weights, each in a reading cut (size 14) and a headline cut (size 48). Every named weight is a drawing of its own; only what lies between is worked out by the font.
All drawings are made at once, because each glyph needs the same points in all of them"""
import sys, os, re, math, json, shutil, numpy as np; from multiprocessing import Pool; from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.normpath(HERE+'/../../../tools/devanagari'))
import space, grid; from grid import seat, kept, bend; from tidy import best; from ease import eased; from fair import fair; from land import land; from whole import plain; from glyphs import compose, features, kern_feature, PAIRS; from deva import letters, IM, SLOPE; from match import match; from outline import Path, bounds, slant
import ufoLib2; from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
C = [(T, w) for T in (1, 0) for w in range(100, 1000, 100)]; HOME = C.index((1, 400)); SIZE = {1: 14, 0: 48}
BEND = {'opsz': {14: 14, 20: 16, 32: 32, 48: 48}, 'wght': {100: 20, 200: 33, 300: 50, 400: 70, 500: 80, 600: 91, 700: 104, 800: 137, 900: 170}}          # how the axes run, the same as in the Latin (sources/Vikarna.designspace), so that both can live in one font
NEAR = [sorted((j for j in range(18) if j != i), key=lambda j: abs(C[i][1]-C[j][1])+350*(C[i][0] != C[j][0])) for i in range(18)]
NAMES = {100: 'Thin', 200: 'ExtraLight', 300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold', 900: 'Black'}
K = 2          # the outlines stand on a grid twice as fine as they were planned on: 2000 units instead of 1000
def first(c): return compose(*c)
def arches(a):
    """the i sign of one weight for a list of arches"""
    c, L = a; letters(*c); space.LINE = 14*(48 if c[0] else 45); r = space.of('aaMatra', space.table(*c)); return [space.roomy(IM[c[0]](v), *r) for v in L]
def text(v):
    """a number of the joining rules in every weight"""
    v = [round(x) for x in v]; return str(v[0]) if len(set(v)) == 1 else '('+' '.join(f'wght={w},opsz={SIZE[T]}:{x}' for (T, w), x in zip(C, v))+')'
def signs(L1, L2):
    """the arches the i sign is drawn with. Close for every letter and for every pair that occurs in Hindi (data/pair-counts.json), looser for pairs nobody writes"""
    seen = {(a, b) for a, b, n in PAIRS if n > 0}; C_ = np.full((1, 18), -9e3)
    A, U, P = list(L1.values()), [v for k, v in L2.items() if k in seen], list(L2.values())
    for V, t in ((A, 10), (U, 14), (P, 50)):
        V = np.array(sorted(set(map(tuple, V))), float); left = V[np.abs(V[:, None]-C_[None]).max(2).min(1) > t]
        while len(left):                                              # the sign that serves most arches comes first
            d = np.abs(left[:, None]-left[None]).max(2) <= t; i = d.sum(1).argmax(); m = left[d[i]]; c = (m.min(0)+m.max(0))/2; ok = np.abs(left-c).max(1) <= t
            if not ok[i]: c = left[i]; ok = np.abs(left-c).max(1) <= t
            C_ = np.vstack([C_, c]); left = left[~ok]
    return C_[1:]
def pieces(n, Gs):
    """the pieces of one letter in every weight, matched"""
    ps = [g['p'] for g in Gs]; k = max(map(len, ps)); y = None
    if len({len(p) for p in ps}) > 1:                                   # a bit of headline that only some weights need: elsewhere it has no width
        j = next(i for i in range(18) if len(ps[i]) == k); assert [len(p) for p in ps].count(k)+[len(p) for p in ps].count(k-1) == 18, n
        for i in range(18):
            if len(ps[i]) < k: b = bounds([ps[next(j for j in NEAR[i] if len(ps[j]) == k)][-1]]); x = Gs[i]['w']+5; ps[i] = ps[i]+[Path(x, b[1], x, b[1], x, b[3], x, b[3])]
    out = []
    for z in zip(*ps):
        z = list(z)
        if len({len(p.p) for p in z}) == 1 and len({p.area() > 0 for p in z if abs(p.area()) > 1}) > 1:           # a straight piece that turned inside out: its sides change places
            up = z[-1].area() > 0
            for i, p in enumerate(z):
                if (p.area() > 0) != up: xs = [s[1][0] for s in p.p]; z[i] = Path(*[v for s in p.p for v in (min(xs)+max(xs)-s[1][0], s[1][1])])
        out.append(match(z, NEAR)[0])
    return out
grid.model({t: tuple(BEND[t][v] for v in q) for t, q in (('opsz', (14, 14, 48)), ('wght', (100, 400, 900)))}, [{'opsz': BEND['opsz'][SIZE[T]], 'wght': BEND['wght'][w]} for T, w in C])
def contour(hole, Z, dx):
    """one piece as points, the same number in every weight: [(kind of each point), (their places in each weight)]. The outside runs left, a hole runs right, as in every drawing with cubic curves"""
    a = max((sum(float(np.dot(c[:-1, 0], c[1:, 1])-np.dot(c[1:, 0], c[:-1, 1])) for _, c in S) for S in Z), key=abs)
    if (a > 0) == hole: Z = [[(l, c[::-1]) for l, c in reversed(S)] for S in Z]
    kind = []; n = len(Z[0]); raw = [[] for _ in Z]
    for k in range(n): kind += [('line' if Z[0][k-1][0] else 'curve')]+([] if Z[0][k][0] else [None, None])
    for q, S, d in zip(raw, Z, dx): [q.extend((float(x+d)*K, float(y)*K) for x, y in (c[:1] if l else c[:3])) for l, c in S]
    return kind, seat(raw, [int(t is not None) for t in kind])
def leaned(p, still=()):
    """the italic: every row moves by the same amount in every letter, so the headline, the joins, the spacing and the kerning stay as they are. Dots keep standing on their corner"""
    if not SLOPE: return p
    q = slant(p, SLOPE, 270, still); q.hole = p.hole
    return q
def lean(z):
    """one piece leaned in all weights. A node goes to the new extreme of its curve only where every weight has one: in a heavy letter the curve may start past it, and a node that moves in some weights and stays in others would slide along the curve between them"""
    L = [leaned(p) for p in z]
    if not SLOPE: return L
    at = [[math.dist(a[-1], (b[-1][0]+SLOPE*(b[-1][1]-270), b[-1][1])) > .05 for a, b in zip(q.p[1:], p.p[1:])] for q, p in zip(L, z)]; still = {i for i, m in enumerate(zip(*at)) if any(m) and not all(m)}
    return [leaned(p, still) for p in z] if still else L
def shape(a):
    """the pieces of one letter in every weight, as drawn"""
    n, Gs = a
    try: return n, [(bool(z[0].hole), [p.p for p in z]) for z in map(lean, pieces(n, Gs))]
    except AssertionError as e: return n, repr(e)
def same(q): return tuple(tuple((str(s[0]),)+tuple((round(p[0]-w[0][1][0], 2), round(p[1], 2)) for p in s[1:]) for s in w) for w in q)          # the same piece in another letter has the same key, wherever it stands
def clean(q):
    """the fewest points (tidy.py). With KEEP=<folder> a piece that was cleaned before, by the same tidy.py, is read back instead of worked out again"""
    d = os.environ.get('KEEP')
    if not d: return best(q)[0]
    import hashlib, pickle; f = f"{d}/{hashlib.sha1(repr(q).encode()+open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tidy.py'), 'rb').read()).hexdigest()}"
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = best(q)[0]; pickle.dump(r, open(f'{f}.{os.getpid()}', 'wb')); os.replace(f'{f}.{os.getpid()}', f); return r
MOVE = np.array([1.6, 2, 2.6, 3.2, 3.6, 4.2, 4.8, 5.4, 6]*2)          # how far an edge may move while its bend is evened out, from Thin to Black
STROKE = np.array([28, 45, 63, 80, 92, 105, 121, 139, 158, 20, 34, 50, 66, 78, 92, 108, 126, 148], float)          # how thick an upright is, from Thin to Black, reading cut and headline cut
def drawn_(q): return fair(eased(clean(q)), MOVE, slope=SLOPE, stroke=STROKE)          # the fewest points, every curve grows out of its straight (ease.py), the bend changes slowly (fair.py)
def finish(a):
    """one letter as points: hidden ends made plain (whole.py), then whole units"""
    n, P = a; return n, [contour(*q) for q in (plain(land(P, MOVE))[0] if P else [])]
NUM = re.compile(r'(?<![\w.@:=,-])-?\d+(?![\w.:=,])'); VAR = re.compile(r':(-?\d+)(?=[\s)])')
def doubled(fea):
    """every distance twice as large. Names, weights and sizes stay"""
    out = []
    for l in fea.split('\n'):
        if re.match(r'\s*(pos|markClass|lookup \S+ \{ pos|enum pos)\b', l) or '<anchor' in l: l = VAR.sub(lambda m: f':{int(m[1])*K}', l); l = NUM.sub(lambda m: str(int(m[0])*K), l)
        else: assert not NUM.search(re.sub(r'languagesystem.*|#.*', '', l)) and not VAR.search(l), l[:200]
        out.append(l)
    return '\n'.join(out)
CUT = {1: 'Text', 0: 'Headline'}; IT = 'Italic' if SLOPE else ''; FAMILY = 'Vikarna Devanagari'+IT; name = lambda T, w: f'VikarnaDevanagari{IT}-{CUT[T]}{NAMES[w]}'
def master(a):
    """one drawing as an editable font source"""
    out, (T, w), order, codes, glyphs, rules = a; u = ufoLib2.Font(); i = u.info
    i.familyName, i.styleName, i.unitsPerEm = FAMILY, f'{CUT[T]} {NAMES[w]}', 1000*K; i.ascender, i.descender, i.xHeight, i.capHeight = (v*K for v in (1080, -480, 540, 720)); i.versionMajor, i.versionMinor = 1, 204
    i.openTypeHheaAscender = i.openTypeOS2TypoAscender = 1080*K; i.openTypeHheaDescender = i.openTypeOS2TypoDescender = -480*K; i.openTypeHheaLineGap = i.openTypeOS2TypoLineGap = 0; i.openTypeOS2WeightClass = w
    if IT: i.italicAngle = -9.46
    i.copyright = 'Copyright 2026 The Vikarna Project Authors (https://github.com/piyush9801/vikarna)'; i.openTypeNameLicense = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'; i.openTypeNameLicenseURL = 'https://openfontlicense.org'
    for n in order:
        width, cs = glyphs[n]; g = u.newGlyph(n); g.unicodes = sorted(c for c, m in codes.items() if m == n); g.width = width
        for kind, q in cs:
            c = g.getPointPen(); c.beginPath(); m = len(q)
            for j, (t, p) in enumerate(zip(kind, q)): c.addPoint(p, t, bool(t) and None in (kind[j-1], kind[(j+1) % m]) and bend(q[j-1], p, q[(j+1) % m]) < 1)
            c.endPath()
    u.lib['public.glyphOrder'] = order; u.lib['com.github.googlei18n.ufo2ft.filters'] = []
    if rules: u.features.text = rules
    p = f'{out}/{name(T, w)}.ufo'; shutil.rmtree(p, ignore_errors=True); u.save(p)
def main(out):
    os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get('JOBS', 3))) as pool:
        A = pool.map(first, C, 1); G0, cm, full, halves = A[HOME][:4]; assert all(list(a[0]) == list(G0) and a[2:4] == (full, halves) for a in A)
        L1 = {n: tuple(a[4][n] for a in A) for n in full}; L2 = {k: tuple(a[5][k] for a in A) for k in A[HOME][5]}; cutoff = [a[6] for a in A]
        gs = signs(L1, L2); near = lambda v: int(np.abs(gs-np.array(v)).max(1).argmin()); all_ = list(L1.values())+list(L2.values()); at = {v: near(v) for v in set(all_)}
        used = sorted(set(at.values())); gs = gs[used]; at = {v: used.index(i) for v, i in at.items()}; usual = at[L1['va']]; im = pool.map(arches, [(c, [L1['va'][i]]+[float(g[i])-z for z in (0, cutoff[i], cutoff[i]+40) for g in gs]) for i, c in enumerate(C)], 1)
        Gs = [a[0] for a in A]
        for i, g in enumerate(Gs):
            com = g.pop('comma'); g['iMatra'] = im[i][0]
            for j, x in enumerate(('', '.s', '.t')):                      # every arch in three lengths: alone, before the hook of ra, before that hook with a dot
                for k in range(len(gs)): g[f'iMatra.{k}{x}'] = im[i][1+j*len(gs)+k]
            g['comma'] = com
        G0 = Gs[HOME]; cm[0x93F] = 'iMatra'; S = dict(pool.map(shape, [(n, [g[n] for g in Gs]) for n in G0], 8))
        bad = {n: v for n, v in S.items() if isinstance(v, str)}; assert not bad, bad
        U = {}; at_ = {}
        for n, ps in S.items():
            for i, (h, q) in enumerate(ps): at_[n, i] = k = same(q); U.setdefault(k, q)
        tidy_ = dict(zip(U, pool.map(drawn_, list(U.values()), 1))); S = dict(pool.map(finish, [(n, [(h, tidy_[at_[n, i]], [w[0][1][0]-u[0][1][0] for w, u in zip(q, U[at_[n, i]])]) for i, (h, q) in enumerate(ps)]) for n, ps in S.items()], 8))
    order = ['.notdef', 'space', 'zwj', *G0]
    F, HW = defaultdict(list), defaultdict(lambda: defaultdict(list)); I_ = ['['+' '.join(f'iMatra.{k}{x}' for k in range(len(gs)))+']' for x in ('', '.s', '.t')]
    short = ''.join(f"  sub {I_[0]}' {h}@ALL reph{t} by {to};\n" for t, to in ((' [anusvara candrabindu]', I_[2]), ('', I_[1])) for h in ('@HALVES ', '')); short = f"  @ALL = [{' '.join(full)}]; @HALVES = [{' '.join(halves)}];\n  lookup shorter {{\n{short}  }} shorter;\n"
    for n in full: F[at[L1[n]]].append(n)
    for (a, b), v in L2.items(): HW[a][at[v]].append(b)
    assert all(set(a[8]) == set(A[0][8]) for a in A); arms = {k: text([a[8][k] for a in A]) for k in A[0][8]}; T_ = lambda n: text([g[n]['top'] for g in Gs]); low = {}
    def under(n):
        if n in low: return text([g[n]['top']+low[n][0]+SLOPE*low[n][1] for g in Gs]), low[n][1]
        if G0[n].get('bot'): y = [min(g[n]['bot'][1], a[7]*1.2) for g, a in zip(Gs, A)]; return text([g[n]['bot'][0]+SLOPE*v for g, v in zip(Gs, y)]), text(y)
        return T_(n), 0
    f = features(G0, order, full, halves, F, HW, lambda v: f'iMatra.{v}', short, None, T_, under, kern_feature({})[0]+kern_feature(arms, 'dist', 'J')[0])          # no pair is kerned: every letter has its own room, only the half letters are set to the next one
    wide = {n: kept([[(round(g[n]['w'] if n in G0 else {'zwj': 0}.get(n, 238 if T else 218))*K, 0)] for (T, _), g in zip(C, Gs)]) for n in order}          # widths are kept the same way as points
    glyphs = lambda i: {n: (wide[n][i][0][0], [(q[0], q[1][i]) for q in S.get(n, [])]) for n in order}
    with Pool(int(os.environ.get('JOBS', 3))) as pool: pool.map(master, [(out, c, order, cm, glyphs(i), doubled(f) if i == HOME else '') for i, c in enumerate(C)], 1)
    ds = DesignSpaceDocument()
    for tag, n, lo, d, hi in (('opsz', 'Optical Size', 14, 14, 48), ('wght', 'Weight', 100, 400, 900)): ds.addAxis(AxisDescriptor(tag=tag, name=n, minimum=lo, default=d, maximum=hi, map=list(BEND[tag].items())))
    for T, w in C: ds.addSource(SourceDescriptor(filename=name(T, w)+'.ufo', name=name(T, w), familyName=FAMILY, styleName=f'{CUT[T]} {NAMES[w]}', location={'Weight': BEND['wght'][w], 'Optical Size': BEND['opsz'][SIZE[T]]}))
    for w, s in NAMES.items(): ds.addInstance(InstanceDescriptor(familyName=FAMILY, styleName=s, location={'Weight': BEND['wght'][w], 'Optical Size': 14}))
    ds.write(f'{out}/VikarnaDevanagari{IT}.designspace'); print(len(C), 'masters,', len(order), 'glyphs each, in', os.path.normpath(out))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
