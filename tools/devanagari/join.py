"""Latin and Hindi in one variable font: join.py LATIN.ttf HINDI.ttf OUT.ttf
The Latin file is the base and none of its outlines, widths or rules are touched. The Hindi comes in beside it. Both have the axes opsz and wght,
and the Hindi designspace runs through the same bent axes (avar) as the Latin: moving the drawings to the bent places afterwards pulls the weights in between and even Bold out of shape"""
import sys, os; from fontTools.ttLib import TTFont, newTable; from fontTools.ttLib.tables import otTables as ot; from fontTools.varLib.models import piecewiseLinearMap, VariationModel, normalizeLocation
from fontTools.varLib.varStore import OnlineVarStoreBuilder; from fontTools.varLib.builder import buildVarDevTable; from fontTools.varLib.hvar import add_HVAR
SHARED = {'.notdef': '.notdef', 'space': 'space', 'comma': 'comma', 'zwj': 'uni200D'}          # drawn once, in the Latin
ON_BOTH = 'case dlig dnom frac numr ordn pnum rvrn ss01 ss02 ss03 ss04 subs sups tnum zero'.split()   # figures and signs inside a Hindi line are set by the Hindi script, so it needs the Latin features for them
def new(n): b, dot, e = n.partition('.'); return SHARED.get(n) or b+'Deva'+dot+e
def walk(x, fn, seen=None):
    """every part of a rule table"""
    seen = set() if seen is None else seen
    if id(x) in seen: return
    seen.add(id(x)); fn(x)
    for v in (x if isinstance(x, (list, tuple)) else x.values() if isinstance(x, dict) else vars(x).values() if hasattr(x, '__dict__') else ()):
        if isinstance(v, (list, tuple, dict)) or hasattr(v, '__dict__'): walk(v, fn, seen)
def add_store(font, store, tables):
    """the store of moves of one font behind that of the other; the rules that point into it are moved along"""
    S = font['GDEF'].table.VarStore; R = S.VarRegionList; at, n = len(R.Region), len(S.VarData); R.Region += store.VarRegionList.Region; R.RegionCount = len(R.Region)
    for d in store.VarData: d.VarRegionIndex = [i+at for i in d.VarRegionIndex]
    S.VarData += store.VarData; S.VarDataCount = len(S.VarData)
    def move(x):
        if isinstance(x, ot.Device) and x.DeltaFormat == 0x8000 and (x.StartSize, x.EndSize) != (0xFFFF, 0xFFFF): x.StartSize += n          # 0xFFFF twice: a place that never moves
    [walk(t, move) for t in tables]
def main(latin, hindi, out):
    L, D = TTFont(latin, lazy=False), TTFont(hindi, lazy=False); L.ensureDecompiled(); [L['gvar'].variations[n] for n in L.getGlyphOrder()]; old = D.getGlyphOrder(); D.setGlyphOrder([new(n) for n in old]); own = [new(n) for n in old if n not in SHARED]; assert not set(own) & set(L.getGlyphOrder()); axes = [a.axisTag for a in L['fvar'].axes]
    assert axes == [a.axisTag for a in D['fvar'].axes] and [(a.minValue, a.defaultValue, a.maxValue) for a in L['fvar'].axes] == [(a.minValue, a.defaultValue, a.maxValue) for a in D['fvar'].axes]
    assert L['avar'].segments == D['avar'].segments, 'the two fonts do not run through the weights and sizes in the same way: see the axis maps in the two designspaces'
    # outlines, widths, letters
    LG, DG = L['glyf'], D['glyf']; [DG[n] for n in own]; L.setGlyphOrder(L.getGlyphOrder()+own); LG.glyphOrder = L.getGlyphOrder()
    for n in own:
        assert not DG[n].isComposite(); LG.glyphs[n] = DG[n]; L['hmtx'].metrics[n] = D['hmtx'].metrics[n]; L['gvar'].variations[n] = D['gvar'].variations.get(n, [])
    codes = {c: n for c, n in D.getBestCmap().items() if 0x900 <= c < 0x980}
    for t in L['cmap'].tables:
        if t.isUnicode(): t.cmap.update(codes)
    # classes, store of moves
    L['GDEF'].table.GlyphClassDef.classDefs.update({n: c for n, c in D['GDEF'].table.GlyphClassDef.classDefs.items() if n in set(own)})
    circle(L, D); add_store(L, D['GDEF'].table.VarStore, [D['GPOS'].table])
    # rules
    for tag in ('GSUB', 'GPOS'): rules(L[tag].table, D[tag].table, tag)
    space(L, D, axes); add_HVAR(L)
    # what the font says about itself. Names, version and line height come from the Latin
    L['meta'] = L.get('meta') or newTable('meta'); L['meta'].data = {'dlng': 'Deva, Latn', 'slng': 'Deva, Latn'}; o = L['OS/2']; bits = o.getUnicodeRanges(); o.recalcUnicodeRanges(L); o.setUnicodeRanges(bits | o.getUnicodeRanges()); o.recalcAvgCharWidth(L)
    L.save(out); print('saved', out, os.path.getsize(out)//1024, 'KB', len(L.getGlyphOrder()), 'glyphs', len(L.getBestCmap()), 'characters')
def rules(A, B, tag):
    at = len(A.LookupList.Lookup)
    def move(x):
        if isinstance(x, (ot.SubstLookupRecord, ot.PosLookupRecord)): x.LookupListIndex += at
    walk(B.LookupList, move); A.LookupList.Lookup += B.LookupList.Lookup; A.LookupList.LookupCount = len(A.LookupList.Lookup); F = A.FeatureList.FeatureRecord; sc = {s.ScriptTag: s.Script for s in A.ScriptList.ScriptRecord}; latn = sc['latn'].DefaultLangSys.FeatureIndex
    for s in B.ScriptList.ScriptRecord:
        if s.ScriptTag == 'DFLT': continue
        ids = []
        for i in s.Script.DefaultLangSys.FeatureIndex:
            r = B.FeatureList.FeatureRecord[i]; q = ot.FeatureRecord(); q.FeatureTag = r.FeatureTag; q.Feature = ot.Feature(); q.Feature.FeatureParams = None; q.Feature.LookupListIndex = [k+at for k in r.Feature.LookupListIndex]
            if r.FeatureTag == 'kern': q.Feature.LookupListIndex = sorted(q.Feature.LookupListIndex+next(F[j].Feature.LookupListIndex for j in latn if F[j].FeatureTag == 'kern'))   # figures and signs keep their own kerning
            q.Feature.LookupCount = len(q.Feature.LookupListIndex); same = next((j for j, z in enumerate(F) if z.FeatureTag == q.FeatureTag and z.Feature.LookupListIndex == q.Feature.LookupListIndex), None)
            if same is None: same = len(F); F.append(q)
            ids.append(same)
        s.Script.DefaultLangSys.FeatureIndex = ids+[j for j in latn if tag == 'GSUB' and F[j].FeatureTag in ON_BOTH]; A.ScriptList.ScriptRecord.append(s)
    order(A)
def order(A):
    """features and scripts in the order of their names, as the format asks"""
    F = A.FeatureList.FeatureRecord; ix = sorted(range(len(F)), key=lambda i: (F[i].FeatureTag, i)); to = {i: k for k, i in enumerate(ix)}; A.FeatureList.FeatureRecord = [F[i] for i in ix]; A.FeatureList.FeatureCount = len(F); A.ScriptList.ScriptRecord.sort(key=lambda s: s.ScriptTag); A.ScriptList.ScriptCount = len(A.ScriptList.ScriptRecord)
    for s in A.ScriptList.ScriptRecord:
        for l in [s.Script.DefaultLangSys]+[r.LangSys for r in s.Script.LangSysRecord]: l.FeatureIndex = sorted(to[i] for i in l.FeatureIndex); l.FeatureCount = len(l.FeatureIndex)
    for r in A.FeatureVariations.FeatureVariationRecord if getattr(A, 'FeatureVariations', None) else ():
        z = r.FeatureTableSubstitution; [setattr(x, 'FeatureIndex', to[x.FeatureIndex]) for x in z.SubstitutionRecord]; z.SubstitutionRecord.sort(key=lambda x: x.FeatureIndex)
def circle(L, D):
    """the dotted circle carries a Hindi sign that has no letter: the sign sits over its middle, at the height it has on ka"""
    import copy; g = L['glyf']['uni25CC']; mid = (g.xMin+g.xMax)//2
    for l in D['GPOS'].table.LookupList.Lookup:
        for t in l.SubTable:
            if l.LookupType != 4 or 'kaDeva' not in t.BaseCoverage.glyphs: continue
            r = copy.deepcopy(t.BaseArray.BaseRecord[t.BaseCoverage.glyphs.index('kaDeva')])
            for a in r.BaseAnchor:
                if a is not None: a.XCoordinate = mid; a.XDeviceTable = None; a.Format = 3 if getattr(a, 'YDeviceTable', None) else 1
            t.BaseCoverage.glyphs.insert(0, 'uni25CC'); t.BaseArray.BaseRecord.insert(0, r); t.BaseArray.BaseCount += 1          # first, as the Latin glyphs come before the Hindi ones
def space(L, D, axes):
    """one word space serves both; between Hindi words it is as wide as it was in the Hindi font"""
    ax = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in L['fvar'].axes}; seg = L['avar'].segments; locs = [{'wght': w, 'opsz': o} for o in (14, 48) for w in range(100, 1000, 100)] if 'opsz' in ax else [{'wght': w} for w in range(100, 1000, 100)]
    nl = [{t: round(piecewiseLinearMap(round(v*16384)/16384, seg[t])*16384)/16384 for t, v in normalizeLocation(q, ax).items()} for q in locs]; wide = lambda f, q: f.getGlyphSet(location=q)['space'].width
    d = [round(wide(D, q))-round(wide(L, q)) for q in locs]; print('word space, Hindi less Latin', d); home = next(i for i, q in enumerate(locs) if q == {**q, 'wght': 400, **({'opsz': 14} if 'opsz' in ax else {})}); m = VariationModel([{k: v for k, v in q.items() if v} for q in nl], axes); b = OnlineVarStoreBuilder(axes); b.setModel(m); base, ix = b.storeMasters(d); base = round(base); assert base == d[home]
    v = ot.ValueRecord(); v.XAdvance = base; dev = buildVarDevTable(ix)
    if dev: v.XAdvDevice = dev
    p = ot.SinglePos(); p.Format = 1; p.Coverage = ot.Coverage(); p.Coverage.glyphs = ['space']; p.ValueFormat = v.getFormat(); p.Value = v; k = ot.Lookup(); k.LookupType = 1; k.LookupFlag = 0; k.SubTable = [p]; k.SubTableCount = 1; add_store(L, b.finish(), [k])
    A = L['GPOS'].table; A.LookupList.Lookup.append(k); A.LookupList.LookupCount += 1                    # it joins the feature that already carries the arms of the half letters
    for s in A.ScriptList.ScriptRecord:
        if s.ScriptTag in ('dev2', 'deva'):
            for i in s.Script.DefaultLangSys.FeatureIndex:
                q = A.FeatureList.FeatureRecord[i]
                if q.FeatureTag == 'dist' and A.LookupList.LookupCount-1 not in q.Feature.LookupListIndex: q.Feature.LookupListIndex.append(A.LookupList.LookupCount-1); q.Feature.LookupCount += 1; done = True
    assert done
    order(A)
def signs(font, fea, out):
    """the room between Hindi words and Latin signs. The rules are made in an empty copy of the font and then moved over"""
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString; F = TTFont(font, lazy=False); F.ensureDecompiled(); t = TTFont(font, lazy=False); del t['GSUB'], t['GPOS'], t['GDEF']; addOpenTypeFeaturesFromString(t, fea); B, A = t['GPOS'].table, F['GPOS'].table; add_store(F, t['GDEF'].table.VarStore, [B]); at = len(A.LookupList.Lookup)
    walk(B.LookupList, lambda x: setattr(x, 'LookupListIndex', x.LookupListIndex+at) if isinstance(x, ot.PosLookupRecord) else None); A.LookupList.Lookup += B.LookupList.Lookup; A.LookupList.LookupCount = len(A.LookupList.Lookup); more = [i+at for i in B.FeatureList.FeatureRecord[0].Feature.LookupListIndex]
    d = next(r.Feature for r in A.FeatureList.FeatureRecord if r.FeatureTag == 'dist'); d.LookupListIndex += more; d.LookupCount = len(d.LookupListIndex); F.save(out)
if __name__ == '__main__': main(*sys.argv[1:4])
