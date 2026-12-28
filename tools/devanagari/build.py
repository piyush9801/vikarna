"""Hindi in Vikarna. Two uses:
build.py FONT   puts the Hindi into one variable font, in place. The font builder calls it for the upright and the italic text font (sources/config.yaml)
build.py        does the same for everything that tools/display.py makes: the two variable fonts of Vikarna Title and all fixed fonts, and writes the web fonts
The Latin stands on a grid of 1000 units, the Hindi on one of 2000, because its curves need the finer places. The Latin is doubled, so none of its points moves; then
1. the 18 Hindi drawings in sources/devanagari (nine weights, a reading cut and a headline cut) become one variable font
2. join.py puts it beside the Latin. No Latin outline, width or rule changes
3. sources/devanagari/signs.fea gives brackets, quotes and stops their room beside a Hindi word"""
import sys, os, re, glob, shutil; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(HERE+'/../..'); sys.path[:0] = [HERE, ROOT+'/tools']; SRC = ROOT+'/sources/devanagari/'; TMP = ROOT+'/fonts/.parts/'
from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont
W = dict(Thin=100, ExtraLight=200, Light=300, Regular=400, Medium=500, SemiBold=600, Bold=700, ExtraBold=800, Black=900); IT = [''] + ['Italic']*os.path.exists(SRC+'VikarnaDevanagariItalic.designspace')
def doubled(f):
    """the same font on a grid twice as fine"""
    from fontTools.ttLib.scaleUpem import scale_upem
    if f['head'].unitsPerEm != 2000:
        f.ensureDecompiled(); [f['gvar'].variations[n] for n in f.getGlyphOrder()] if 'gvar' in f else None; scale_upem(f, 2000)
        if 'cvt ' in f: f['cvt '].values = type(f['cvt '].values)(f['cvt '].values.typecode, [2*v for v in f['cvt '].values])
    return f
def hindi(it):
    """the Hindi on its own, as a variable font. Made once"""
    out = f'{TMP}Hindi{it}.ttf'
    if os.path.exists(out): return out
    import grid, ufo2ft, ufoLib2; from fontTools.designspaceLib import DesignSpaceDocument; from fontTools.ttLib.tables.TupleVariation import TupleVariation; from fontTools.varLib.instancer import setMacOverlapFlags
    o = TupleVariation.optimize; TupleVariation.optimize = lambda s, c, e, tolerance=0, isComposite=False: o(s, c, e, tolerance=0, isComposite=isComposite)          # nothing is rounded away: an upright stays upright between two weights
    d = DesignSpaceDocument.fromfile(f'{SRC}VikarnaDevanagari{it}.designspace'); d.loadSourceFonts(ufoLib2.Font.open); grid.quadratic(d); f = ufo2ft.compileVariableTTF(d, useProductionNames=False, inplace=True); setMacOverlapFlags(f['glyf']); os.makedirs(TMP, exist_ok=True); f.save(out); TupleVariation.optimize = o; return out
def whole(font, it, title=False):
    """one variable font. title: only the headline cut, without the size axis"""
    if 0x915 in TTFont(font, lazy=True).getBestCmap(): return print('Hindi is already in', os.path.basename(font))
    import join; h = hindi(it); fea = open(f'{SRC}signs{"-italic" if it else ""}.fea').read(); L = doubled(TTFont(font, lazy=False))
    if title:
        h_ = TMP+f'HindiTitle{it}.ttf'; instantiateVariableFont(TTFont(h), {'opsz': 48}, inplace=True).save(h_); h = h_; fea = re.sub(r'wght=(\d+),opsz=14:-?\d+ ?', '', fea).replace(',opsz=48', '')
    a = f'{TMP}latin{it}{title}.ttf'; b = f'{TMP}joined{it}{title}.ttf'; L.save(a); join.main(a, h, b); join.signs(b, fea, font); [os.remove(x) for x in (a, b)]
def fixed(p):
    """one fixed font: the Hindi of its weight out of the variable font, with overlapping parts merged. Its rules come along, they hold the Latin ones too"""
    import crisp; crisp.SMALL = 3.2; title = 'VikarnaTitle' in p; s = os.path.basename(p)[:-4].split('-')[1]; it = 'Italic' if s.endswith('Italic') else ''; s = s.replace('Italic', '') or 'Regular'; f = TTFont(p)
    if it not in IT or 0x915 in f.getBestCmap(): return
    doubled(f); src = f'{ROOT}/fonts/variable/VikarnaTitle{"-Italic"*bool(it)}[wght].ttf' if title else f'{ROOT}/fonts/variable/Vikarna{"-Italic"*bool(it)}[opsz,wght].ttf'
    at = {'wght': W[s], **({} if title else {'opsz': 14})}; v = instantiateVariableFont(TTFont(src), at, inplace=True); have = f.getGlyphOrder(); spare = {n for n in v.getGlyphOrder() if 'Deva' not in n}-set(have)          # building blocks of accents, which a fixed font has joined
    add = [n for n in v.getGlyphOrder() if 'Deva' in n]; assert [n for n in v.getGlyphOrder() if n not in spare] == have+add, 'the fixed font and the variable one do not hold the same Latin'
    crisp.recut(v, TTFont(src), at, add); hm, g = f['hmtx'].metrics, f['glyf']; [g[n] for n in have]; [v['glyf'][n] for n in add]; f.setGlyphOrder(have+add); g.glyphOrder = f.getGlyphOrder()
    for n in add:
        g.glyphs[n] = q = v['glyf'][n]; hm[n] = v['hmtx'].metrics[n]
        if q.numberOfContours > 0: q.flags[0] &= ~0x40          # no part lies over another any more
    v.ensureDecompiled(); [v['GDEF'].table.GlyphClassDef.classDefs.pop(n, None) for n in spare]
    for t in ('GSUB', 'GPOS', 'GDEF', 'meta'): f[t] = v[t]
    for r in f['GSUB'].table.FeatureList.FeatureRecord:          # the names of the letter alternates have other numbers in a fixed font
        q = r.Feature.FeatureParams; i = getattr(q, 'UINameID', None)
        if i: t = v['name'].getDebugName(i); q.UINameID = next((n.nameID for n in f['name'].names if n.nameID > 255 and n.toUnicode() == t), None) or f['name'].addMultilingualName({'en': t}, f, minNameID=255)
    codes = {c: n for c, n in v.getBestCmap().items() if n in set(add)}
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap.update(codes)
    o, q = f['OS/2'], v['OS/2']; o.setUnicodeRanges(q.getUnicodeRanges()); o.recalcAvgCharWidth(f); o.usMaxContext = q.usMaxContext; f.save(p)
def credit(p):
    """the copyright line of the licence, ours and that of Poppins, inside the font as well: a font often travels without its licence file"""
    f = TTFont(p); line = open(ROOT+'/OFL.txt').readline().strip()
    for r in f['name'].names:
        if r.nameID == 0: r.string = line
    f.save(p)
def web(p): f = TTFont(p); f.flavor = 'woff2'; f.save(f'{ROOT}/fonts/webfonts/{os.path.basename(p)[:-4]}.woff2')
def latin(p): return TMP+os.path.basename(p)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        p = os.path.abspath(sys.argv[1]); os.makedirs(TMP, exist_ok=True); shutil.copy(p, latin(p)); it = 'Italic' if 'Italic' in os.path.basename(p) else ''; whole(p, it) if it in IT else doubled(TTFont(p, lazy=False)).save(p)
    else:
        from multiprocessing import Pool
        for it in ('', 'Italic'): p = f'{ROOT}/fonts/variable/VikarnaTitle{"-Italic"*bool(it)}[wght].ttf'; whole(p, it, True) if it in IT else doubled(TTFont(p, lazy=False)).save(p)
        with Pool(int(os.environ.get('JOBS', 3))) as pool: pool.map(fixed, sorted(glob.glob(ROOT+'/fonts/ttf/*.ttf')), 1); pool.map(credit, sorted(glob.glob(ROOT+'/fonts/ttf/*.ttf')+glob.glob(ROOT+'/fonts/variable/*.ttf')), 1); pool.map(web, sorted(glob.glob(ROOT+'/fonts/ttf/*.ttf')+glob.glob(ROOT+'/fonts/variable/*.ttf')), 1)
        shutil.rmtree(TMP)
