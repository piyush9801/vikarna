"""Draws the 36 Devanagari masters: draw.py [OUT], and with ITAL=1 the italic ones. Without OUT they go to sources/devanagari, over the ones that are there.
Nine weights, each in a reading cut (size 14) and a headline cut (size 48). Every named weight is a drawing of its own; only what lies between is worked out by the font.
All drawings are made at once, because each glyph needs the same points in all of them"""
import sys, os, re, math, json, shutil, numpy as np; from array import array; from multiprocessing import Pool; from collections import defaultdict
import space; from glyphs import compose, features, kern_feature, PAIRS; from deva import letters, IM, SLOPE; from match import match; from outline import Path, bounds, slant
import ufoLib2; from fontTools.cu2qu import curves_to_quadratic; from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.pens.pointPen import ReverseContourPointPen; from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
C = [(T, w) for T in (1, 0) for w in range(100, 1000, 100)]; HOME = C.index((1, 400)); SIZE = {1: 14, 0: 48}
BEND = {'opsz': {14: 14, 20: 16, 32: 32, 48: 48}, 'wght': {100: 20, 200: 33, 300: 50, 400: 70, 500: 80, 600: 91, 700: 104, 800: 137, 900: 170}}          # how the axes run, the same as in the Latin (sources/Vikarna.designspace), so that both can live in one font
NEAR = [sorted((j for j in range(18) if j != i), key=lambda j: abs(C[i][1]-C[j][1])+350*(C[i][0] != C[j][0])) for i in range(18)]
R = lambda v: math.floor(round(v, 3)+.5); R_ = lambda v: math.floor(v+.5)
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
def bend(a, p, b):
    """by how many degrees the outline turns at p"""
    ux, uy, vx, vy = p[0]-a[0], p[1]-a[1], b[0]-p[0], b[1]-p[1]; return abs(math.degrees(math.atan2(ux*vy-uy*vx, ux*vx+uy*vy))) if (ux or uy) and (vx or vy) else 0
MODEL = []
def model():
    """how a font stores the 18 drawings: each as whole numbers on top of a share of the drawings stored before it. The shares are given twice: as they are, and as a font file gives them back, whose places on the axes are rounded"""
    if not MODEL:
        from fontTools.varLib.models import VariationModel, normalizeLocation; from fontTools.misc.fixedTools import floatToFixedToFloat; ax = {t: tuple(BEND[t][v] for v in (lo, d, hi)) for t, lo, d, hi in (('opsz', 14, 14, 48), ('wght', 100, 400, 900))}
        at = [normalizeLocation({'opsz': BEND['opsz'][SIZE[T]], 'wght': BEND['wght'][w]}, ax) for T, w in C]; m, n = (VariationModel([{t: f(v) for t, v in q.items()} for q in at], ['opsz', 'wght']) for f in (float, lambda v: floatToFixedToFloat(v, 14))); assert m.reverseMapping == n.reverseMapping
        MODEL.append([(m.reverseMapping[i], w, v) for i, (w, v) in enumerate(zip(m.deltaWeights, n.deltaWeights))])
    return MODEL[0]
def seat(raw, on):
    """the points of one piece on the fine grid, in all weights. Where the curve runs on through a joint, the joint and its handles take the whole numbers that keep it running on: rounding each point by itself leaves small flats and corners.
    The grid of a weight is shifted by the share it takes from others, so the places are looked for on that grid"""
    n = len(on); out = {}; D = []; F_ = [[(x*K, y*K) for x, y in q] for q in raw]; same = [[any(on[k] and on[j % n] and abs(f[k][a]-f[j % n][a]) < .01 for f in F_ for j in (k-1, k+1)) for a in (0, 1)] for k in range(n)]          # an upright stays upright, a level edge level
    for m, W, _ in model():
        f = F_[m]; o = [(sum(D[j][k][0]*w for j, w in W.items()), sum(D[j][k][1]*w for j, w in W.items())) for k in range(n)]; q = [(u+R(x-u), v+R(y-v)) for (x, y), (u, v) in zip(f, o)]
        J = [i for i in range(n) if on[i] and not (on[i-1] and on[(i+1) % n]) and bend(f[i-1], f[i], f[(i+1) % n]) < 1.5]; is_ = set(J)
        for turn in range(4):
            bad = [i for i in J if bend(q[i-1], q[i], q[(i+1) % n]) > .25]
            if not bad: break
            for k in dict.fromkeys(k % n for i in bad for k in (i, i-1, i+1)):
                near = [i for i in ((k-1) % n, k, (k+1) % n) if i in is_]; x, y = q[k]; best = None
                for dx in (0,) if same[k][0] else (-1, 0, 1):
                    for dy in (0,) if same[k][1] else (-1, 0, 1):
                        c = (x+dx, y+dy); d = math.dist(c, f[k])
                        if d > 1.3: continue
                        q[k] = c; v = sum(bend(q[i-1], q[i], q[(i+1) % n])**2 for i in near)+.35*d*d
                        if best is None or v < best[0]: best = v, c
                q[k] = best[1] if best else (x, y)
        out[m] = q; D.append([(round(x-u), round(y-v)) for (x, y), (u, v) in zip(q, o)])
    return kept(out)
def kept(q):
    """the points as a font file keeps them and gives them back, so that a master holds what the finished font draws, to the unit"""
    D, out = [], {}
    for m, W, V in model():
        d = np.array([[R_(v) for v in p] for p in q[m]], float)
        for j, w in W.items(): d -= D[j]*w          # one share after the other, as the font tools do it: many places lie exactly between two units, and the order decides them
        D.append(np.round(d)); z = 0*d
        for j, w in V.items(): z += D[j]*w
        out[m] = [(int(x), int(y)) for x, y in np.round(z+D[-1])]
    return [out[m] for m in range(len(q))]
def contour(z):
    """one piece as points for a TrueType outline, the same number in every weight: [(points, on or off), ...]"""
    up = max(z, key=lambda p: abs(p.area())); turn = (up.area() > 0) != up.hole; z = [p.back() if turn else p for p in z]                 # TrueType wants the outside to run right
    pts = [[(p.p[0][1])] for p in z]; on = [1]
    for k in range(1, len(z[0].p)):
        kind = {str(p.p[k][0]) for p in z}; assert len(kind) == 1, kind
        if kind == {'L'}: [q.append(p.p[k][1]) for q, p in zip(pts, z)]; on.append(1); continue
        cs = curves_to_quadratic([(p.p[k-1][-1], *p.p[k][1:]) for p in z], [.25]*18); cs = [[c[0]]*2+[c[-1]]*(len(c)-2) if math.dist(c[0], c[-1]) < 4 else c for c in cs]             # a piece of under four units is a straight step: rounding its handles would ripple the edge
        [q.extend(c[1:]) for q, c in zip(pts, cs)]; on += [0]*(len(cs[0])-2)+[1]
    raw = pts; pts = [[(R(x), R(y)) for x, y in q] for q in pts]
    if all(q[0] == q[-1] for q in pts) and on[-1]: pts = [q[:-1] for q in pts]; raw = [q[:-1] for q in raw]; on = on[:-1]
    return pts, on, seat(raw, on)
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
    n, Gs = a
    try: return n, [contour(lean(z)) for z in pieces(n, Gs)]
    except AssertionError as e: return n, repr(e)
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
    i.familyName, i.styleName, i.unitsPerEm = FAMILY, f'{CUT[T]} {NAMES[w]}', 1000*K; i.ascender, i.descender, i.xHeight, i.capHeight = (v*K for v in (1080, -480, 540, 720)); i.versionMajor, i.versionMinor = 1, 102
    i.openTypeHheaAscender = i.openTypeOS2TypoAscender = 1080*K; i.openTypeHheaDescender = i.openTypeOS2TypoDescender = -480*K; i.openTypeHheaLineGap = i.openTypeOS2TypoLineGap = 0; i.openTypeOS2WeightClass = w
    if IT: i.italicAngle = -9.46
    i.copyright = 'Copyright 2026 The Vikarna Project Authors (https://github.com/piyush9801/vikarna)'; i.openTypeNameLicense = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'; i.openTypeNameLicenseURL = 'https://openfontlicense.org'
    for n in order:
        width, cs = glyphs[n]; g = u.newGlyph(n); g.unicodes = sorted(c for c, m in codes.items() if m == n); g.width = width
        if not cs: continue
        z = Glyph(); z.numberOfContours = len(cs); z.coordinates = GlyphCoordinates([p for q, _ in cs for p in q]); z.flags = array('B', [o for _, on in cs for o in on]); z.endPtsOfContours = (np.cumsum([len(q) for q, _ in cs])-1).tolist(); z.drawPoints(ReverseContourPointPen(g.getPointPen()), None)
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
    glyphs = lambda i: {n: (wide[n][i][0][0], [(q[2][i], q[1]) for q in S.get(n, [])]) for n in order}
    with Pool(int(os.environ.get('JOBS', 3))) as pool: pool.map(master, [(out, c, order, cm, glyphs(i), doubled(f) if i == HOME else '') for i, c in enumerate(C)], 1)
    ds = DesignSpaceDocument()
    for tag, n, lo, d, hi in (('opsz', 'Optical Size', 14, 14, 48), ('wght', 'Weight', 100, 400, 900)): ds.addAxis(AxisDescriptor(tag=tag, name=n, minimum=lo, default=d, maximum=hi, map=list(BEND[tag].items())))
    for T, w in C: ds.addSource(SourceDescriptor(filename=name(T, w)+'.ufo', name=name(T, w), familyName=FAMILY, styleName=f'{CUT[T]} {NAMES[w]}', location={'Weight': BEND['wght'][w], 'Optical Size': BEND['opsz'][SIZE[T]]}))
    for w, s in NAMES.items(): ds.addInstance(InstanceDescriptor(familyName=FAMILY, styleName=s, location={'Weight': BEND['wght'][w], 'Optical Size': 14}))
    ds.write(f'{out}/VikarnaDevanagari{IT}.designspace'); print(len(C), 'masters,', len(order), 'glyphs each, in', os.path.normpath(out))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
