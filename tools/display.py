"""python tools/display.py : the last step of the build.
1. The fixed text fonts: steps of one unit in the middle of an edge are taken out, and letters whose parts lie over each other are marked as such.
2. The headline cut as its own family, Vikarna Title: eighteen fixed fonts and two variable ones, for apps that cannot choose an optical size by themselves.
3. Web fonts of everything that changed."""
import os, glob, math, pathops, yaml; from array import array; from multiprocessing import Pool
from fontTools import subset
from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables import _g_l_y_f as G
SRC = {'': 'fonts/variable/Vikarna[opsz,wght].ttf', 'Italic': 'fonts/variable/Vikarna-Italic[opsz,wght].ttf'}; OUT = os.environ.get('DISPLAY_DIR', 'fonts/display'); WEB = 'fonts/webfonts'; FAM = os.environ.get('DISPLAY_NAME', 'Vikarna Title'); PSN = FAM.replace(' ', '')          # the only place the family name is written
W = dict(Thin=100, ExtraLight=200, Light=300, Regular=400, Medium=500, SemiBold=600, Bold=700, ExtraBold=800, Black=900)

def bake(f):          # the round b d p q become the letters themselves, not a swap made by a feature: copied text stays whole and apps that ignore the feature still draw them
    g = f['GSUB'].table; sw = {}
    for r in g.FeatureList.FeatureRecord:
        if r.FeatureTag != 'rvrn': continue
        for i in r.Feature.LookupListIndex:
            for t in g.LookupList.Lookup[i].SubTable: sw.update(getattr(t, 'ExtSubTable', t).mapping)
        r.Feature.LookupListIndex = []; r.Feature.LookupCount = 0
    for t in f['cmap'].tables: t.cmap = {k: sw.get(v, v) for k, v in t.cmap.items()}
    drop = [i for i, r in enumerate(g.FeatureList.FeatureRecord) if r.FeatureTag == 'rvrn']; new = {o: n for n, o in enumerate(i for i in range(len(g.FeatureList.FeatureRecord)) if i not in drop)}
    g.FeatureList.FeatureRecord = [r for i, r in enumerate(g.FeatureList.FeatureRecord) if i not in drop]; g.FeatureList.FeatureCount = len(g.FeatureList.FeatureRecord)
    for s in g.ScriptList.ScriptRecord:
        for l in [s.Script.DefaultLangSys]+[r.LangSys for r in s.Script.LangSysRecord]:
            if l: l.FeatureIndex = [new[i] for i in l.FeatureIndex if i in new]; l.FeatureCount = len(l.FeatureIndex)
    assert len(sw) == 9, sw

def single(c, P, F):          # drops a point only where that cannot move the curve: two corner points in one place, or a curve that has shrunk to nothing
    i = 0
    while len(c) > 2 and i < len(c):
        p, n = c[i-1], c[(i+1) % len(c)]; on = lambda j: F[j] & 1
        if P[c[i]] == P[p] and on(p) and (on(c[i]) or P[n] == P[p] and on(n)): c.pop(i); i = max(i-1, 0)
        else: i += 1
    return c

def level(f):          # merging parts on whole units can leave a step of one unit in the middle of an edge: its two points become one place. No point is taken out, screen hints count them
    g = f['glyf']; done = 0
    for n in f.getGlyphOrder():
        q = g[n]
        if q.isComposite() or q.numberOfContours < 1: continue
        P, F, a, hit = q.coordinates, q.flags, 0, False
        for e in q.endPtsOfContours:
            m = e-a+1; at = lambda j: a+(j-a) % m
            for i in range(a, e+1):
                j, h, k = at(i+1), at(i-1), at(i+2)
                if m < 5 or not (F[i] & 1 and F[j] & 1) or not 0 < math.dist(P[i], P[j]) <= 2.3: continue
                d, u, v = (P[j][0]-P[i][0], P[j][1]-P[i][1]), (P[i][0]-P[h][0], P[i][1]-P[h][1]), (P[k][0]-P[j][0], P[k][1]-P[j][1]); lu, lv = math.hypot(*u), math.hypot(*v)
                if min(lu, lv) < 2 or abs(u[0]*v[1]-u[1]*v[0]) > .12*lu*lv or u[0]*v[0]+u[1]*v[1] < 0 or abs(u[0]*d[1]-u[1]*d[0]) < .4*lu: continue
                if lv >= lu: P[j] = P[i]          # the longer edge gives way
                else: P[i] = P[j]
                hit = True; done += 1
            a = e+1
        if hit: q.recalcBounds(g)
    return done

def rooted(q, g):          # a round outline of handles only is allowed, but old programs stumble on it: it gets one real point, between two handles where that is a whole unit
    P, F, ends, a, new = list(q.coordinates), list(q.flags), [], 0, ([], [])
    for e in q.endPtsOfContours:
        c = list(range(a, e+1)); a = e+1; p, f = [P[i] for i in c], [F[i] for i in c]
        if p and not any(z & 1 for z in f):
            m = len(p); mid = lambda i: (p[i-1][0]+p[i][0], p[i-1][1]+p[i][1]); i = next((i for i in range(m) if mid(i)[0] % 2 == mid(i)[1] % 2 == 0), 0); x, y = mid(i)
            p, f = [(round(x/2), round(y/2))]+p[i:]+p[:i], [1]+f[i:]+f[:i]
        new[0].extend(p); new[1].extend(f); ends.append(len(new[0])-1)
    if len(new[0]) > len(P): q.coordinates = G.GlyphCoordinates(new[0]); q.flags = array('B', new[1]); q.endPtsOfContours = ends; q.recalcBounds(g)

def join(f, names=None):          # joins overlapping parts, drops contours that have shrunk to a point, and takes the "parts overlap" mark off
    removeOverlaps(f, names); level(f); g = f['glyf']
    for n in f.getGlyphOrder():
        q = g[n]
        if q.isComposite():
            for c in q.components: c.flags &= ~G.OVERLAP_COMPOUND
        elif q.numberOfContours > 0:
            a = 0; keep = []; P = list(q.coordinates); area = lambda c: abs(sum(P[c[i-1]][0]*P[c[i]][1]-P[c[i]][0]*P[c[i-1]][1] for i in range(len(c))))
            for e in q.endPtsOfContours: c = single(single(list(range(a, e+1)), P, q.flags), P, q.flags); a = e+1; keep += [c]*(len(c) > 2 and area(c) > 60)          # no point twice, no contour without an inside
            ix = [i for c in keep for i in c]
            if len(ix) < len(P):
                q.coordinates = G.GlyphCoordinates([P[i] for i in ix]); q.flags = array('B', [q.flags[i] for i in ix]); ends = []; t = -1
                for c in keep: t += len(c); ends.append(t)
                q.endPtsOfContours = ends; q.numberOfContours = len(ends); q.recalcBounds(g)
            rooted(q, g)
            if len(q.flags): q.flags[0] &= ~G.flagOverlapSimple

def reach(f):          # leaves out glyphs that no character and no feature can call
    o = subset.Options(); o.layout_features = ['*']; o.name_IDs = ['*']; o.name_languages = ['*']; o.name_legacy = True; o.glyph_names = o.notdef_outline = o.notdef_glyph = o.recommended_glyphs = o.hinting = True; o.passthrough_tables = True; o.recalc_timestamp = False; o.prune_unicode_ranges = o.prune_codepage_ranges = False
    s = subset.Subsetter(o); s.populate(unicodes=list(f.getBestCmap())); s.subset(f)

def web(f, name): f.flavor = 'woff2'; f.save(f'{WEB}/{name}.woff2')

def overlapping(f):          # the glyphs whose parts lie over each other
    gs = f.getGlyphSet(); hit = set()
    for n in f.getGlyphOrder():
        a, b = pathops.Path(), pathops.Path(); gs[n].draw(a.getPen(glyphSet=gs)); gs[n].draw(b.getPen(glyphSet=gs)); b.simplify(fix_winding=False, keep_starting_points=True)
        if abs(abs(a.area)-abs(b.area)) > 1 or len(list(a.contours)) != len(list(b.contours)): hit.add(n)
    return hit

def mark(f, hit):          # and says so in the file, as the format asks. Outlines and screen hints are not touched
    for n in f.getGlyphOrder():
        q = f['glyf'][n]
        if q.isComposite(): q.components[0].flags = q.components[0].flags & ~G.OVERLAP_COMPOUND | (G.OVERLAP_COMPOUND if n in hit else 0)
        elif q.numberOfContours > 0: q.flags[0] = q.flags[0] & ~G.flagOverlapSimple | (G.flagOverlapSimple if n in hit else 0)

def text(p): f = TTFont(p); level(f); mark(f, overlapping(f)); f.save(p); web(f, os.path.basename(p)[:-4])

def named(f, s, it, fixed):
    n = f['name']; ver = n.getDebugName(5); rib = not fixed or s in ('Regular', 'Bold'); sty = (s+(' '+it if it else '')).replace('Regular Italic', 'Italic')
    for i in (1, 2, 3, 4, 6, 16, 17, 25): n.removeNames(nameID=i)
    put = lambda i, v: n.setName(v, i, 3, 1, 0x409); ps = PSN+'-'+sty.replace(' ', '')
    put(1, FAM if rib else f'{FAM} {s}'); put(2, sty if rib else it or 'Regular'); put(4, f'{FAM} {sty}'); put(6, ps); put(3, f'{ver.split()[-1]};NONE;{ps}')
    if not rib: put(16, FAM); put(17, sty)
    if not fixed:
        put(25, PSN+it)
        for i in f['fvar'].instances: n.setName(n.getDebugName(i.postscriptNameID).replace('Vikarna-', PSN+'-'), i.postscriptNameID, 3, 1, 0x409)
    return ps

def one(a):
    s, it = a
    f = instantiateVariableFont(TTFont(SRC[it]), {'opsz': 48, 'wght': W[s]}, inplace=True); bake(f); join(f); reach(f)
    if 'STAT' in f: del f['STAT']
    ps = named(f, s, it, True); o = f['OS/2']; o.usWeightClass = W[s]; bold = s == 'Bold'; o.fsSelection = (o.fsSelection & ~0b1100001) | (0x20 if bold else 0) | (1 if it else 0) | (0x40 if not bold and not it else 0); f['head'].macStyle = (1 if bold else 0) | (2 if it else 0)
    o.recalcAvgCharWidth(f); f.save(f'{OUT}/{ps}.ttf'); web(f, ps)

def laps(p):          # a variable font keeps its overlapping parts
    f = TTFont(p); hit = set()
    for w in (100, 400, 900): hit |= overlapping(instantiateVariableFont(TTFont(p), {a.axisTag: w if a.axisTag == 'wght' else a.defaultValue for a in f['fvar'].axes}, inplace=True))
    mark(f, hit); f.save(p); web(f, os.path.basename(p)[:-4]); return len(hit)

def variable():
    from gftools.stat import gen_stat_tables_from_config
    P = [f'fonts/variable/{PSN}{it}[wght].ttf' for it in ('', '-Italic')]
    for it, p in zip(('', 'Italic'), P):
        f = TTFont(SRC[it])
        for i in f['fvar'].instances: i.coordinates['opsz'] = 48          # keeps the nine named weights
        f = instantiateVariableFont(f, {'opsz': 48}, inplace=True); del f['STAT']; f.save(p); f = TTFont(p); bake(f); reach(f); named(f, 'Regular', it, False); f['OS/2'].recalcAvgCharWidth(f); f.save(p)
    F = [TTFont(p) for p in P]; gen_stat_tables_from_config([a for a in yaml.safe_load(open('sources/config.yaml'))['stat'] if a['tag'] == 'wght'], F, has_italic=True)
    for f, p in zip(F, P): f.save(p)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with Pool(6) as p: p.map(one, [(s, it) for s in W for it in ('', 'Italic')]); p.map(text, sorted(glob.glob('fonts/ttf/Vikarna-*.ttf')))
    variable()
    with Pool(4) as p: print('glyphs with overlapping parts, variable fonts:', p.map(laps, sorted(glob.glob('fonts/variable/*.ttf'))))
