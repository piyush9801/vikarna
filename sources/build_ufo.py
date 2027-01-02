"""Writes eight masters, a reading cut and a headline cut at Thin, Regular, Bold and Black, and the designspace.

The weight axis counts from 20 to 170; Thin, Regular, Bold and Black stand at 20, 70, 104 and 170. Thin, Regular and Bold carry the same
advance widths and the same kerning, so a line keeps its length from Thin to Bold. The Black is wider and has
spacing and kerning of its own; ExtraBold lies halfway between Bold and Black."""
import os, sys, copy, shutil, math, collections, unicodedata as ud
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import ufoLib2, glyphsets
from fontTools.agl import UV2AGL
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, RuleDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.pens.basePen import AbstractPen
from pen import *
from extras import build
from more import name_of, LETTERS, STACK
import letters
from letters import FIT, FITB, ITAL, SLOPE, SWAP, WIDE

HERE = os.path.dirname(os.path.abspath(__file__))
FAMILY, VERSION = 'Vikarna', (1, 204)
REPO = 'https://github.com/piyush9801/vikarna'
MAKER = 'Piyush Kumar'; DESIGNER = 'Piyush Kumar, Aayush Kumar'
CUTS = [('', 1, 14), ('Title', 0, 48)]                    # the reading cut is the default
MASTERS = [('Thin', 0, 100, 20), ('Regular', 1, 400, 70), ('Heavy', 2, 900, 130)]          # drawn by the rules; the heavy end is not a weight of its own, the Bold is taken from the way there
BOLD_AT = (.92, .79)      # how far the Bold stands on the way from the Regular to the heavy end, reading cut and headline cut: every step from Regular to Black then adds the same share of weight
BOLD, BLACK = 104, 170; OUT = [('Thin', 100, 20), ('Regular', 400, 70), ('Bold', 700, BOLD), ('Black', 900, BLACK)]
WEIGHTS = [('Thin', 100, 20), ('ExtraLight', 200, 33), ('Light', 300, 50), ('Regular', 400, 70), ('Medium', 500, 80), ('SemiBold', 600, 91), ('Bold', 700, BOLD), ('ExtraBold', 800, 137), ('Black', 900, BLACK)]
GAP = 40
ROOM = (.765, .73)         # white between the letters of the Black, against the Regular: reading cut, headline cut
CAPS = 50                # least room between two capitals in the headline Black: 44 left CD, KE and RI almost touching, 54 opened the Regular too far
SETS = ('GF_Latin_Core', 'GF_Latin_Plus', 'GF_Latin_Vietnamese', 'GF_Latin_PriAfrican')
uni = sorted({u for n in SETS for u in glyphsets.unicodes_per_glyphset(n)} | set(range(0x100, 0x180))-{0x149, 0x17F} | {0x2070, 0x2080, 0x2126, 0x3A9, 0x2BB, 0x17F, 0x1E6, 0x1E7, 0x1E8, 0x1E9, 0x1FC, 0x1FD, 0x1FE, 0x1FF, 0x21E, 0x21F})      # and all of Latin Extended-A in use today
DRAWN = {0x259, 0x18F, 0x1DD, 0x18E, 0x197, 0x268, 0x244, 0x289, 0x189, 0x256, 0x196, 0x269, 0x194, 0x263, 0x1B2, 0x28B, 0x28C, 0x245, 0x294, 0x191, 0x24C, 0x24D, 0x192, 0xA78B, 0xA78C, 0x201B, 0x201F, 0x2BD, 0x2BE, 0x2BF, 0x207F, 0x2B0, 0x2B7,
         *range(0x207A, 0x207F), *range(0x208A, 0x208F), 0x2150, 0x2151, *range(0x2155, 0x215F), 0x2103, 0x2109, 0x2120, 0x2117, 0x2713, 0x2717, 0x2605, 0x2606}
LEAVE = {0x1E9B, *range(0x200, 0x218), 0x1E14, 0x1E15, 0x1E54, 0x1E55, 0x1E8A, 0x1E8B, 0x1E2, 0x1E3}          # rare letters left out: no larger language in Google's list needs them
LOW2 = (0x331, 0x330, 0x32D, 0x32E, 0x324, 0x325); LIGS = {0xFB00: 'f f', 0xFB01: 'f i', 0xFB02: 'f l', 0xFB03: 'f f i', 0xFB04: 'f f l'}
SPACES = {0x2000: 500, 0x2001: 1000, 0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167, 0x2009: 200, 0x200A: 100, 0x202F: 200, 0x205F: 222} | {u: 0 for u in (0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2028, 0x2029, 0x2060, 0xFEFF)}
ARROWS = {'uni%04X' % u: u for u in (0x20B9, 0x2190, 0x2191, 0x2192, 0x2193, 0x2196, 0x2197, 0x2198, 0x2199, 0x25A0, 0x25CF, 0x25C6, 0x25CC)}
cp = dict(acutecomb=0x301, gravecomb=0x300, circumflexcomb=0x302, caroncomb=0x30C, tildecomb=0x303, macroncomb=0x304, brevecomb=0x306,
          dotaccentcomb=0x307, dieresiscomb=0x308, ringcomb=0x30A, hungarumlautcomb=0x30B, commaturnedabovecomb=0x312, commaaccentcomb=0x326, cedillacomb=0x327, ogonekcomb=0x328, uni0309=0x309, uni0323=0x323, uni0329=0x329, uni031B=0x31B, **{'uni%04X' % u: u for u in LOW2})
def parts(u):
    d = ud.decomposition(chr(u)); return [] if not d or d[0] == '<' or len(d.split()) != 2 else [int(x, 16) for x in d.split()]
have = set(uni) | DRAWN | set(cp.values())
for _ in range(2): have |= {u for u in (*range(0x180, 0x250), *range(0x1E00, 0x1EFA)) if u not in LEAVE and parts(u) and all(x in have for x in parts(u))}          # every accented letter whose parts exist
uni = sorted(have)
PAIR = {(a, b): f'{x}_{y}' for a, x in ((0x302, 'circumflex'), (0x306, 'breve')) for b, y in ((0x301, 'acute'), (0x300, 'grave'), (0x309, 'hook'), (0x303, 'tilde'))}
PAIR |= {(a, b): f'm{a:04X}_{b:04X}' for a, b in STACK}
mark = {u: name_of(u) for u in cp.values()}; LOWS = (0x326, 0x327, 0x328, 0x323, 0x329)+LOW2
NARROW = {0x30C: .74, 0x302: .74, 0x303: .72, 0x304: .68, 0x308: None}
MX = -200
FIGS = 'zero one two three four five six seven eight nine'.split(); TFS = {1: 600, 0: 560}
APOS = dict(dcaron='d', lcaron='l', Lcaron='L', tcaron='t'); COMMA = {'G', 'K', 'L', 'N', 'R', 'k', 'l', 'n', 'r'}
ALT = dict(E='E.ss01', W='W.ss01', a='a.ss02', y='y.ss03'); SP = {1: 268, 0: 228}
IT = 'Italic' if ITAL else ''; STY = lambda s: s if not ITAL else 'Italic' if s == 'Regular' else s+' Italic'
STAND = {'.notdef'} | {n for n, u in ARROWS.items() if u != 0x20B9} | {'uni2194', 'uni2195'} | {name_of(u) for u in uni if 0x25A0 <= u <= 0x25FF or u in (0x2605, 0x2606, 0x2713, 0x2717)}          # arrows and plain shapes stay upright in the italic
PLAIN = STAND | set('multiply plus minus equal plusminus divide less greater lessequal greaterequal notequal approxequal logicalnot asciicircum asciitilde percent perthousand guilsinglleft guilsinglright guillemotleft guillemotright asterisk copyright registered degree bullet infinity emptyset uni2205 uni2113 uni24B9 uni2117'.split())          # signs built on exact circles and 45 degrees: heavier in the Black, not wider
ROUNDS = ['b', 'd', 'p', 'q', 'dcroat', 'dcaron', 'uni0253', 'uni0257', 'uni0256']
CASE = 'hyphen endash emdash parenleft parenright bracketleft bracketright braceleft braceright guilsinglleft guilsinglright guillemotleft guillemotright periodcentered bullet exclamdown questiondown at'.split()


class Rounded(AbstractPen):
    """whole units, and the same number of points in every weight. Where a curve runs smoothly through a point at an angle,
    its handles go to the nearest whole units that keep the line through the point straight"""
    def __init__(s, pen): s.p = pen; s.q = []
    def moveTo(s, a): s.q = [[a]]
    def lineTo(s, a): s.q.append([a])
    def curveTo(s, *a): s.q.append(list(a))
    def closePath(s):
        r = lambda q: (round(q[0]), round(q[1])); E = s.q; O = [[r(p) for p in c] for c in E]; n = len(E); shut = math.dist(E[0][0], E[-1][-1]) < .01
        ring_ = E[1:] if shut or n < 2 else E[1:]+[[E[0][0]]]; out = O[1:] if shut or n < 2 else O[1:]+[[O[0][0]]]; N = len(ring_)
        for i in range(N):
            a, b, A, B_ = ring_[i], ring_[(i+1) % N], out[i], out[(i+1) % N]; P, Q = a[-1], A[-1]
            if len(a) == 1 and len(b) == 1: continue
            for c, C_, k, w in ((a, A, 1, b[0]), (b, B_, 0, ring_[i-1][-1])):          # a curve that runs into an upright or level line: its handle keeps to that line
                if len(c) == 3 and len(a)+len(b) == 4:
                    for z in (0, 1):
                        if abs(w[z]-P[z]) < .01 and 0 < abs(C_[k][z]-Q[z]) <= 1 and abs(c[k][1-z]-P[1-z]) > 20: C_[k] = (Q[0], C_[k][1]) if z == 0 else (C_[k][0], Q[1])
            back = a[1] if len(a) == 3 else ring_[i-1][-1]; ahead = b[0]; u, v = (P[0]-back[0], P[1]-back[1]), (ahead[0]-P[0], ahead[1]-P[1]); lu, lv = math.hypot(*u), math.hypot(*v)
            if min(lu, lv) < 2 or abs(u[0]*v[1]-u[1]*v[0]) > .06*lu*lv or u[0]*v[0]+u[1]*v[1] < 0 or min(abs(u[0]), abs(u[1])) < .02*lu: continue          # a corner, or level or upright already
            near = lambda e, o, free: [(e[0]+dx, e[1]+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)] if free else [e]; best = None
            fb, fa = A[1] if len(a) == 3 else out[i-1][-1], B_[0]
            for g in near(fb, back, len(a) == 3):
                for h in near(fa, ahead, len(b) == 3):
                    x, y = (Q[0]-g[0], Q[1]-g[1]), (h[0]-Q[0], h[1]-Q[1]); lx, ly = math.hypot(*x), math.hypot(*y)
                    if min(lx, ly) < 1: continue
                    c = abs(x[0]*y[1]-x[1]*y[0])/lx/ly*57.3*2+math.dist(g, back)*(len(a) == 3)+math.dist(h, ahead)*(len(b) == 3)
                    if best is None or c < best[0]: best = (c, g, h)
            if best:
                if len(a) == 3: A[1] = best[1]
                if len(b) == 3: B_[0] = best[2]
        w = Path(); w.p = [('M', O[0][0]), *[('L' if len(c) == 1 else 'C', *c) for c in O[1:]]]; O = [[O[0][0]], *[list(c[1:]) for c in settle(w).p[1:]]]
        s.p.moveTo(O[0][0])
        for c in O[1:]: s.p.lineTo(c[0]) if len(c) == 1 else s.p.curveTo(*c)
        s.p.closePath()
    def endPath(s): raise ValueError('open path')


ONLY = set(os.environ.get('ONLY', '').split())
SHARE = {}          # italic: which upright edges carry a point where another part of the same letter joins them
def joints(n, ps, T):
    """leaning puts every point on whole units by itself, so an edge that runs past a joint of another part can miss it by one unit.
    The edge gets a point of its own there, the same in every weight, and both go through the same whole number"""
    E = lambda q: [(i, a, b) for i, (a, b) in enumerate(zip([c[-1] for c in q.p], [c[-1] for c in q.p[1:]]+[q.p[0][-1]])) if (i+1 == len(q.p) or q.p[i+1][0] == 'L') and abs(a[0]-b[0]) < .01 and abs(a[1]-b[1]) > 30]
    if (T, n) not in SHARE:
        S = SHARE[T, n] = {}
        for i, q in enumerate(ps):
            for e, a, b in E(q):
                for j, r in enumerate(ps):
                    if j == i: continue
                    for k, c in enumerate(r.p):
                        if abs(c[-1][0]-a[0]) < .01 and min(a[1], b[1])+4 < c[-1][1] < max(a[1], b[1])-4: S.setdefault((i, e), {})[round(c[-1][1], 1)] = (j, k)
    out = []
    for i, q in enumerate(ps):
        todo = {e: list(v.values()) for (z, e), v in SHARE[T, n].items() if z == i}
        if todo:
            r = Path(); r.hole = q.hole; P = [c[-1] for c in q.p]+[q.p[0][-1]]
            for e, c in enumerate(q.p):
                r.p.append(c); a, b = P[e], P[e+1]; ts = sorted(min(.98, max(.02, (ps[j].p[k][-1][1]-a[1])/(b[1]-a[1]))) for j, k in todo.get(e, ())) if abs(b[1]-a[1]) > 1 else [(z+1)/(len(todo.get(e, ()))+1) for z in range(len(todo.get(e, ())))]
                r.p += [('L', (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)) for t in ts]
            r.x, r.y = r.p[-1][-1]; q = r
        out.append(q)
    return out


def bare(q):
    """upright letters: no point in the middle of an upright or level edge"""
    if any(c[0] == 'M' for c in q.p[1:]): return q
    P = [c[-1] for c in q.p]; n = len(P); keep = [k for k in range(n) if not (0 < k and q.p[k][0] == 'L' and q.p[(k+1) % n][0] in 'LM' and any(abs(P[k-1][z]-P[k][z]) < .01 and abs(P[k][z]-P[(k+1) % n][z]) < .01 and (P[k][1-z]-P[k-1][1-z])*(P[(k+1) % n][1-z]-P[k][1-z]) > 0 for z in (0, 1)))]
    if len(keep) == n: return q
    r = Path(); r.hole = q.hole; r.p = [q.p[k] for k in keep]; r.x, r.y = r.p[-1][-1]; return r
EASED = []          # which curves were given a gentle start, for tools/easy.py


def master(style, W, wght, T, wide=False):
    """wide: the Black. Its letters are drawn narrow and widened here by F; marks, arrows and exact signs keep their width"""
    letters.BLACK = None; F = 1
    if ITAL and wght != 400 and not any(t == T for t, _ in SHARE): master('Regular', 1, 400, T)
    if wide:
        letters.BLACK = letters.SIGNS; D0, _, _ = build(W, T); letters.BLACK = letters.MARKS; _, M, _ = build(W, T); letters.BLACK = WIDE; D, _, k = build(W, T); letters.BLACK = None; F = k.F; D.update({n: D0[n] for n in PLAIN if n in D0})
    else: D, M, k = build(W, T)
    D['uni0237'] = D.pop('dotlessj'); X, H, A, DE = k.X, k.H, k.A, k.DE; own = set(PLAIN)
    f = ufoLib2.Font(); i = f.info
    i.familyName, i.styleName = FAMILY, STY(style); i.versionMajor, i.versionMinor = VERSION
    i.unitsPerEm, i.capHeight, i.xHeight, i.ascender, i.descender = 1000, H, X, A, DE
    i.copyright = f'Copyright 2026 The Vikarna Project Authors ({REPO})'
    i.openTypeNameDesigner = DESIGNER; i.openTypeNameManufacturer = MAKER
    i.openTypeNameLicense = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
    i.openTypeNameLicenseURL = 'https://openfontlicense.org'; i.openTypeNameVersion = 'Version %d.%03d' % VERSION
    i.openTypeOS2VendorID = 'NONE'; i.openTypeOS2Type = []; i.openTypeOS2Selection = [7]; i.openTypeOS2WeightClass = wght; i.openTypeOS2WidthClass = 5
    i.openTypeHheaAscender = i.openTypeOS2TypoAscender = 1080; i.openTypeHheaDescender = i.openTypeOS2TypoDescender = -480          # room for the signs over and under Hindi letters; the italic keeps the same line
    i.openTypeHheaLineGap = i.openTypeOS2TypoLineGap = 0; i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = -120, 50
    i.openTypeHeadCreated = '2026/12/22 00:00:00'
    if ITAL: i.italicAngle = -round(math.degrees(math.atan(SLOPE)), 2); i.styleMapStyleName = 'italic'; i.styleMapFamilyName = FAMILY if style == 'Regular' else f'{FAMILY} {style}'; i.openTypeHheaCaretSlopeRise, i.openTypeHheaCaretSlopeRun, i.openTypeHheaCaretOffset = 1000, round(1000*SLOPE), -round(SLOPE*X/2)

    def new(n, width, u=None):
        gl = f.newGlyph(n); gl.width = int(round(width)) if F == 1 else width; gl.unicodes = [] if u is None else [u]; return gl
    def ink(gl, ps, dx=0, dy=0):
        fx = 1 if gl.name in own else F; ps = joints(gl.name, ps, T) if ITAL and gl.name not in STAND else [bare(q) for q in ps]
        for q in shift(ps, dx, dy):
            if ONLY and gl.name not in ONLY: draw(q, gl.getPen()); continue          # a quick look at a few letters: the others are only roughed in
            if ITAL and gl.name not in STAND: q = slant(q.right(), SLOPE/fx, X/2)
            q = q if fx == 1 else q.map(lambda x, y: (x*fx, y)); r = eased(even(q)); EASED.append((gl.name, q, r)) if r.p != q.p else 0; draw(r, Rounded(gl.getPen()))
    num = round if F == 1 else float
    def anchor(gl, n, x, y): gl.appendAnchor(dict(name=n, x=num(x), y=round(y)))
    pos = lambda n, a: next((q.x, q.y) for q in f[n].anchors if q.name == a)
    def comp(gl, base, dx=0, dy=0): gl.getPointPen().addComponent(base, (1, 0, 0, 1, num(dx), round(dy)))

    mix_ = lambda a, b, c: a+(b-a)*W if W <= 1 else b+(c-b)*(W-1)
    # .notdef: the square and its diagonal
    nd = new('.notdef', 600); t = 40; sq = k.box(60, 0, 540, 480); hole = lambda *p: setattr(q_ := poly(*p), 'hole', True) or q_
    own |= {'.notdef'}; ink(nd, [sq, hole(60+t, 480-t*2.4, 540-t*2.4, t, 60+t, t), hole(540-t, t*2.4, 60+t*2.4, 480-t, 540-t, 480-t)])
    new('space', SP[T], 0x20); new('uni00A0', SP[T], 0xA0)
    for u, w_ in SPACES.items(): new('uni%04X' % u, w_, u); own.add('uni%04X' % u)
    new('uni2007', TFS[T], 0x2007); new('uni2008', D['period']['w'], 0x2008); ink(new('figuredash', TFS[T], 0x2012), [k.hy(TFS[T]-110)], 55)

    # ---- drawn glyphs and their anchors
    u_of = {name_of(u): u for u in uni} | ARROWS | {'brokenbar': 0xA6, 'uni2126': 0x2126}
    for n, d in D.items():
        if n != 'space': ink(new(n, d['w'], u_of.get(n)), d['p'])
    f['hyphen'].unicodes = [0x2D, 0x2010, 0x2011]; f['emdash'].unicodes = [0x2014, 0x2015]; f[name_of(0x2713)].unicodes = [0x2713, 0x2714]; f[name_of(0x2717)].unicodes = [0x2717, 0x2715]          # the same mark under its other codes
    SOLO = ('IJ', 'ij', 'Ldot', 'ldot', *[name_of(q) for q in (0x294, 0x192, 0xA78B, 0xA78C, 0x2BD, 0x2BE, 0x2BF, 0x207F, 0x2B0, 0x2B7)])
    ROUND = {'c': k.Rx, 'e': k.Rx, 'C': k.Rc, 'E.ss01': k.Rc, 'G': k.Rc, 'oe': k.ow*.9}
    for n_, d in D.items():
        n = n_.replace('.round', ''); b0 = n.split('.')[0]; u = u_of.get(b0)
        if u is None or n == 'space' or not ud.category(chr(u)).startswith('L') or n in ('ordfeminine', 'ordmasculine', 'uni2113', 'uni2126', 'uni00B5', 'uni03C0', 'uni2116', 'uni02BC', 'uni24B9', 'uni212E') or n in SOLO: continue
        gl = f[n_]; x0, _, x1, _ = bounds(d['p']); cap = chr(u).isupper(); cx = (x0+x1)/2
        top = H if cap else A if n in ('b', 'd', 'h', 'k', 'l', 'f', 'thorn', 'hbar', 'dcroat', 'lslash', 'germandbls', 'eth') else X+max(120, k.th_t-32) if n == 't' else X
        if n in ROUND: cx = x0+ROUND[n]
        if n in ('i', 'dotlessi', 'I'): cx = d['w']/2
        if n in ('j', 'uni0237'): cx = x1-k.V/2 if n == 'uni0237' else x1-k.pd if k.pd > k.V/2 else x1-k.V/2
        if n in ('l', 'k', 'h', 'b', 'lslash'): cx = d['w']*0+x0+k.V/2 if n != 'lslash' else cx
        if n == 'L': cx = x0+k.VC/2+20
        if n in ('d', 'dcroat'): cx = x0+k.Rx
        if n in ('a', 'a.ss02', 'g', 'q'): cx = x0+(k.aw/2 if n == ('a.ss02' if ITAL else 'a') else k.Rx)
        if n in ('R', 'P', 'B'): cx = x0+k.RP
        if n == 'D': cx = x0+k.Dw*.48
        if n == 'E': cx = x0+(k.Lw+20)*.54
        if n in ('i', 'j'): top = k.di+k.pd
        if n == 'y': cx = x0+k.vw/2
        if n in LETTERS and not cap and bounds(d['p'])[3] > X+60: top = A; cx = x0+(k.Rx if n in ('uni0253', 'uni0257', 'uni0256') else (x1-x0)/2)          # a hook above the letter: accents go over it, not through it
        anchor(gl, 'top', cx, top); bx = (x0+x1)/2
        if n in ('t', 'l'): bx = x0+k.vh/2+40+(k.tl if n == 't' else 0)
        if n == 't': cx = x0+k.tl+k.vh/2
        if n == 'f': bx = x0+k.fl+k.vh/2
        if n in ('r', 'p', 'P', 'F', 'thorn'): bx = x0+k.V/2
        if n in ('q', 'j', 'uni0237', 'y', 'g'): bx = x1-k.V/2
        if n == 'y': bx = x0+k.vw/2
        if n == 'L': bx = x0+k.Lw*.5
        if n in ROUND: bx = x0+ROUND[n]
        if n == 'G': bx = x0+k.Rc
        if n in ('o', 'u', 'O', 'U'): anchor(gl, 'horn', x1-mix_(*((58, 66, 76) if n == 'o' else (70, 80, 92) if n == 'O' else (6, 12, 20))), (X if n in 'ou' else H)-mix_(*((86, 92, 100) if n == 'o' else (100, 108, 118) if n == 'O' else (74, 80, 94))))
        if n == 'y': anchor(gl, 'dot', x0+k.vw*.74, 0)
        if n == 'y.ss03': anchor(gl, 'dot', x1+mix_(40, 46, 50), 0)
        low = bounds(d['p'])[1]          # a tail below the letter: marks go under it
        anchor(gl, 'bottom', bx, min(DE, low-mix_(0, 0, 8)) if n in ('g', 'j', 'p', 'q', 'y', 'y.ss03', 'uni0237', 'thorn') else low if n in LETTERS and low < -60 else 0)
        # an ogonek hangs from the lower right foot
        og = mix_(k.V, 24, 26)          # the round of the hook leaves exactly at the left corner of the stem: no small step beside it
        foot = {'A': x1-k.c8+og, 'E': x1-mix_(78, 80, 96), 'I': d['w']/2-k.VC/2+og, 'a': x1-k.V+og, 'a.ss02': x1-k.V+og, 'i': d['w']/2-k.V/2+og, 'dotlessi': d['w']/2-k.V/2+og}.get(n)
        if foot: anchor(gl, 'ogonek', foot, 0)
        # under a round letter it hangs where that letter has the same slope as the end of the hook, so the edge runs on without a corner
        bow = {'e': (k.Rx, k.Rx, k.R), 'o': (k.Rx, k.Rx, k.R), 'O': (k.Rc, k.Rc, H/2+12), 'E.ss01': (k.Rc, k.Rc, H/2+12), 'U': (k.ru, k.ru, k.ru), 'u': ((x1-x0)/2,)*3}.get(n)
        if bow: c_, rx, ry = bow; xs = mix_(26, 44, 92); ye, sl_ = hookend(xs, k.Rx*F, k.R); t_ = math.atan(sl_*rx*F/ry); anchor(gl, 'ogonek', x0+c_+(rx*F*math.sin(t_)-xs)/F, -12+ry*(1-math.cos(t_))-ye)
    for a_, y_ in (('top', X), ('bottom', 0), ('ogonek', 0), ('horn', X*.8), ('dot', 0)): anchor(f['uni25CC'], a_, D['uni25CC']['w']/2, y_)

    # ---- marks: zero width, sitting over the letter before them
    inked = set()
    def put(nm, ps, u, code=None):
        own.add(nm)
        gl = new(nm, 0, code); low = u in LOWS; b = bounds(ps); inked.add(nm)
        if u == 0x31B: ink(gl, ps, MX*F, X-mix_(86, 92, 100)); anchor(gl, '_horn', MX, X-mix_(86, 92, 100)); return
        ink(gl, ps, MX*F, 0 if low else X+GAP)
        if low:
            anchor(gl, '_ogonek' if u == 0x328 else '_bottom', MX, 0)
            if u == 0x323: anchor(gl, '_dot', MX, 0)
            if u != 0x328: anchor(gl, 'bottom', MX, b[1])
        else: anchor(gl, '_top', MX, X); anchor(gl, 'top', MX, X+GAP+b[3])
    for n, u in cp.items(): put(mark[u], M[n], u, u)
    for u, fx in NARROW.items():
        src = next(q for q, v in cp.items() if v == u); put(mark[u]+'.narrow', M['dieresis.narrow'] if fx is None else [q.map(lambda x, y: (x*fx, y)) for q in M[src]], u)
    for nm in PAIR.values(): put(nm, M[nm], 0x302)
    put('uni031B.u', M['horn.u'], 0x31B)
    put('uni0328.flat', M['ogonek.flat'], 0x328)
    g_ap = new('apostrophemod', 0); ap = scale([k.com], .92); b = bounds(ap); ap = shift(ap, -b[0], -b[1]); ab = bounds(ap); ink(g_ap, ap)

    # ---- composites
    def laid(gl, base, dx=0):
        cs = list(f[base].components)
        if cs:
            for q in cs: comp(gl, q.baseGlyph, q.transformation[4]+dx, q.transformation[5])
        else: comp(gl, base, dx)
    def foot_of(g): return sorted({q.x for c in f[g].contours for q in c.points if q.segmentType and abs(q.y) < .5})[-2:]          # the two ends of a flat foot, the right one if there are more
    def accented(n, base, b, u, pair=None):
        an = 'ogonek' if b == 0x328 else 'horn' if b == 0x31B else 'bottom' if b in LOWS else 'top'
        if b == 0x323 and base[0] == 'y': an = 'dot'
        wide = {'dotlessi': 100, 'I': 160, 'i': 80}.get(base, 0)*(b in (0x302, 0x303, 0x304, 0x306, 0x308, 0x30C, 0x330)); extra = HORN[base[0]] if b == 0x31B else 90 if b == 0x323 and base == 'y.ss03' else 0        # room for an accent wider than its stem
        gl = new(n, f[base].width+wide+extra, u); laid(gl, base, wide/2); mk = pair or 'uni031B.u' if b == 0x31B and base in 'uU' else pair or mark[b]+('.narrow' if base in ('dotlessi', 'uni0237') and b in NARROW else '')
        flat = b == 0x328 and base in ('a', 'a.ss02', 'A', 'i', 'dotlessi', 'I', 'E'); mk = 'uni0328.flat' if flat else mk
        (bx, by), (mx, my) = pos(base, an), pos(mk, '_'+an); by -= mix_(0, 0, 30)*(base == 'h' and b == 0x302); bx -= 45*(base == 'D' and b == 0x327); by += (5*(base == 'D')+4*(base == 't'))*(b == 0x327); bx += mix_(70, 58, 45)*(base == 't' and b == 0x327);          # the cedilla of t hangs from the level part of its foot
                  # D rises to the right: its cedilla hangs from the level part
        # the hook leaves at the left corner of the stem. In the two-storey a, where the bowl runs on to the left, it meets the right corner. In Thin the stem is hardly wider than the hook, so it sits in the middle
        if flat and base == ('a.ss02' if ITAL else 'a'): bx = mx+(foot_of(base)[1]-foot_of(mk)[-1])/F          # F: the Black is widened later
        elif flat and base != 'E' and W < 1: bx = mx+(sum(foot_of(base))-sum(foot_of(mk)))/2
        comp(gl, mk, bx-mx+wide/2, by-my)
        for q in f[base].anchors:
            if q.name != an: anchor(gl, q.name, q.x+wide/2, q.y)
        if an not in ('ogonek', 'horn', 'dot'): tx, ty = pos(mk, an); anchor(gl, an, bx+wide/2, ty+by-my)
    HORN = {'o': 24, 'O': 20, 'u': 70, 'U': 70}
    alts = {'one': [('E', 'E.ss01'), ('W', 'W.ss01')], 'two': [('a', 'a.ss02')], 'three': [('y', 'y.ss03')]}; tag = {'ss01': 'one', 'ss02': 'two', 'ss03': 'three'}
    def both(n, base, b, u, pair):
        accented(n, base, b, u, pair)
        for ss in tag:
            if base+'.'+ss in f: accented(n+'.'+ss, base+'.'+ss, b, None, pair); alts[tag[ss]].append((n, n+'.'+ss))
    later = []
    for u in uni:
        n = name_of(u)
        if n in f: continue
        dec = ud.decomposition(chr(u))
        if dec and not dec.startswith('<'):
            if len(dec.split()) != 2: print('SKIP', hex(u), dec); continue
            a, b = [int(x, 16) for x in dec.split()]; pair = None; d2 = ud.decomposition(chr(a)).split()
            if len(d2) == 2 and (int(d2[1], 16), b) in PAIR: pair = PAIR[int(d2[1], 16), b]; a, b = int(d2[0], 16), int(d2[1], 16)      # one letter, one drawn pair of marks
            base = name_of(a)
            if n in APOS:
                base = APOS[n]; w0 = f[base].width; x0, _, x1, _ = bounds(D[base]['p']); R_ = lambda v: k.mix(*v)
                if n == 'Lcaron': gl = new(n, w0, u); comp(gl, base); comp(gl, 'apostrophemod', x0+k.VC+R_((60, 50, 30)), H-ab[3])
                elif n == 'tcaron': gl = new(n, w0+70, u); comp(gl, base); comp(gl, 'apostrophemod', x0+k.tl+k.vh+R_((86, 86, 70)), A-ab[3]+20)
                elif n == 'lcaron': gl = new(n, w0+60, u); comp(gl, base); comp(gl, 'apostrophemod', x0+k.vh+R_((55, 45, 30)), A-ab[3])
                else: gl = new(n, w0+110, u); comp(gl, base); comp(gl, 'apostrophemod', x1+R_((36, 28, 26)), A-ab[3]); g2 = new('dcaron.round', f['d.round'].width+110); comp(g2, 'd.round'); comp(g2, 'apostrophemod', bounds(D['d.round']['p'])[2]+R_((36, 28, 26)), A-ab[3])
                continue
            if base in ('i', 'j') and b not in LOWS: base = 'dotlessi' if base == 'i' else 'uni0237'
            if b == 0x327 and base in COMMA: b = 0x326
            if u == 0x123: b = 0x312
            if base not in f: later.append((n, base, b, u, pair)); continue
            both(n, base, b, u, pair)
            continue
        sp = {0x60: 0x300, 0xB4: 0x301, 0xA8: 0x308, 0xAF: 0x304, 0xB8: 0x327, 0x2C6: 0x302, 0x2C7: 0x30C, 0x2D8: 0x306, 0x2D9: 0x307, 0x2DA: 0x30A, 0x2DB: 0x328, 0x2DC: 0x303, 0x2DD: 0x30B}.get(u)
        if sp == 0x328: b = bounds(M['ogonek.alone']); own.add(n); ink(new(n, 220, u), M['ogonek.alone'], 110-(b[0]+b[2])/2); continue
        if sp:
            b = bounds(M[next(q for q, v in cp.items() if v == sp)]); wd = {0x327: 220, 0x328: 220, 0x307: 220, 0x300: 280, 0x301: 280, 0x30A: 300}.get(sp, 400)
            gl = new(n, wd, u); comp(gl, mark[sp], wd/2-(b[0]+b[2])/2-MX*F, 0); own.add(n); continue
        print('MISSING', hex(u), chr(u), n)
    for q in later: both(*q)
    for u, seq in LIGS.items():
        gl = new(name_of(u), sum(f[q].width for q in seq.split()), u); x_ = 0
        for q in seq.split(): comp(gl, q, x_); x_ += f[q].width
    alts['four'] = [(n, n+'.round') for n in ROUNDS]
    TF = TFS[T]
    for n in FIGS+['zero.zero']: gl = new(n+'.tf', TF); comp(gl, n, (TF-D[n]['w'])/2)
    for n in CASE: gl = new(n+'.case', D[n]['w']); comp(gl, n, 0, 90 if n not in ('exclamdown', 'questiondown') else H-X)      # two squares up, level with the capitals
    SUP = [name_of(q) for q in (0x2070, 0xB9, 0xB2, 0xB3, *range(0x2074, 0x207A))]; SUB = [name_of(0x2080+q) for q in range(10)]; DEN = [n+'.dnom' for n in FIGS]

    tops = [n for u, n in mark.items() if u not in LOWS and u != 0x31B]; lows = [mark[u] for u in LOWS]+['uni031B']; J = ' '.join
    ss = lambda tg, key, label: f'feature {tg} {{\n  featureNames {{ name "{label}"; }};\n  sub [{J(a for a, _ in alts[key])}] by [{J(b for _, b in alts[key])}];\n}} {tg};\n'
    lig = '\n'.join(f'    sub {name_of(u)} by {q};' for u, q in LIGS.items()); SG_ = ['plus', 'minus', 'equal', 'parenleft', 'parenright']
    f.features.text = f"""languagesystem DFLT dflt;
languagesystem latn dflt;
languagesystem latn ROM;
languagesystem latn MOL;
languagesystem latn CAT;
languagesystem latn TRK;
languagesystem latn AZE;
languagesystem latn CRT;
languagesystem latn KAZ;
languagesystem latn TAT;

@TOPMARK = [{J(tops)}];
@LOWMARK = [{J(lows)}];

feature ccmp {{
  lookup pasted {{
{lig}
  }} pasted;
  lookup softdot {{
    sub uni0268' @TOPMARK by uni0268.dotless;
    sub uni0268' @LOWMARK @TOPMARK by uni0268.dotless;
    sub [i j]' @TOPMARK by [dotlessi uni0237];
    sub [i j]' @LOWMARK @TOPMARK by [dotlessi uni0237];
    sub [i j]' @LOWMARK @LOWMARK @TOPMARK by [dotlessi uni0237];
    sub iogonek' @TOPMARK by dotlessi uni0328;
    sub {name_of(0x1E2D)}' @TOPMARK by dotlessi uni0330;
    sub {name_of(0x1E2D)}' @LOWMARK @TOPMARK by dotlessi uni0330;
    sub uni1ECB' @TOPMARK by dotlessi {mark[0x323]};
    sub uni1ECB' @LOWMARK @TOPMARK by dotlessi {mark[0x323]};
    sub iogonek' @LOWMARK @TOPMARK by dotlessi uni0328;
  }} softdot;
  lookup besideletter {{ sub [d d.round l L t] uni030C' by uni030C.alt; sub [d d.round l L t] @LOWMARK uni030C' by uni030C.alt; }} besideletter;
}} ccmp;

feature locl {{
  script latn;
  language ROM;
    lookup commabelow {{ sub [Scedilla scedilla {name_of(0x162)} {name_of(0x163)}] by [{name_of(0x218)} {name_of(0x219)} {name_of(0x21A)} {name_of(0x21B)}]; }} commabelow;
  language MOL;
    lookup commabelow;
  language CAT;
    lookup middledot {{ sub l periodcentered' l by periodcentered.loclCAT; sub L periodcentered' L by periodcentered.loclCAT.case; }} middledot;
  language TRK;
    lookup dotted {{ sub i by i.loclTRK; }} dotted;
  language AZE;
    lookup dotted;
  language CRT;
    lookup dotted;
  language KAZ;
    lookup dotted;
  language TAT;
    lookup dotted;
}} locl;

feature sups {{ sub [{J(FIGS+SG_)} n] by [{J(SUP+[name_of(0x207A+q) for q in range(6)])}]; }} sups;
feature subs {{ sub [{J(FIGS+SG_)}] by [{J(SUB+[name_of(0x208A+q) for q in range(5)])}]; }} subs;
feature numr {{ sub [{J(FIGS)}] by [{J(SUP)}]; }} numr;
feature dnom {{ sub [{J(FIGS)}] by [{J(DEN)}]; }} dnom;

feature frac {{
  lookup numerators {{ sub [{J(FIGS)}] by [{J(SUP)}]; }} numerators;
  lookup line {{ sub slash by fraction; }} line;
  lookup denominators {{ sub [fraction {J(DEN)}] [{J(SUP)}]' by [{J(DEN)}]; }} denominators;
}} frac;

feature ordn {{ sub [{J(FIGS)}] [A a]' by ordfeminine; sub [{J(FIGS)}] [O o]' by ordmasculine; }} ordn;
feature case {{ sub [{J(CASE)}] by [{J(n+'.case' for n in CASE)}]; }} case;
feature zero {{ sub [zero zero.tf] by [zero.zero zero.zero.tf]; }} zero;
feature dlig {{ sub hyphen greater by uni2192; sub less hyphen by uni2190; }} dlig;

feature tnum {{ sub [{J(FIGS)}] by [{J(n+'.tf' for n in FIGS)}]; }} tnum;
feature pnum {{ sub [{J(n+'.tf' for n in FIGS)}] by [{J(FIGS)}]; }} pnum;
""" + ss('ss01', 'one', 'Round E and square W') + ss('ss02', 'two', 'Two-storey a' if ITAL else 'Round a') + ss('ss03', 'three', 'Round y') + ss('ss04', 'four', 'Stem melts into the bowl of b d p q')
    hidden = [mark[u]+'.narrow' for u in NARROW]+list(PAIR.values())+['uni031B.u']
    cats = {n: 'mark' for n in list(mark.values())+hidden}; cats.update({gl.name: 'base' for gl in f if gl.name not in cats}); f.lib['public.openTypeCategories'] = cats
    f.lib['public.skipExportGlyphs'] = hidden+['apostrophemod']; f.lib['public.openTypeMeta'] = {'dlng': ['Latn'], 'slng': ['Latn']}
    order = ['.notdef', 'space', 'uni00A0']+[name_of(u) for u in uni if name_of(u) in f and u not in (0x20, 0xA0)]; f.lib['public.glyphOrder'] = order+[gl.name for gl in f if gl.name not in order]
    if F != 1:                                                 # the Black: widths, anchors and the places of parts grow with the letters
        for n in CASE: own |= {n+'.case'} if n in own else set()
        for gl in f:
            fx = 1 if gl.name in own else F; gl.width = int(round(gl.width*fx)); fa = F if gl.name in inked else fx
            for q in gl.anchors: q.x = round(q.x*fa)
            for q in gl.components: t = list(q.transformation); t[4] = round(t[4]*fx); q.transformation = type(q.transformation)(*t)
        D = {n: d if n in own else dict(d, p=[q.map(lambda x, y: (x*F, y)) for q in d['p']], w=round(d['w']*F)) for n, d in D.items()}
    if ITAL:                                                   # accents and parts follow the lean of what they stand on
        for gl in f:
            for q in gl.anchors: q.x = round(q.x+SLOPE*(q.y-X/2))
            for q in gl.components: t = list(q.transformation); t[4] = round(t[4]+SLOPE*t[5]); q.transformation = type(q.transformation)(*t)
    for n in CASE: D[n+'.case'] = dict(p=shift(D[n]['p'], 0, 90 if n not in ('exclamdown', 'questiondown') else H-X), w=D[n]['w'])
    return f, D


def profile(D, n, ys):
    """nearest ink on each scan line, from the left and from the right"""
    segs = []
    for q in D[n]['p']:
        P = q.p; last = P[0][1]
        for c in P[1:]+[('L', P[0][1])]:
            if c[0] == 'L': segs.append((last, c[1]))
            else:
                pts = [at((last,)+c[1:], t/12)[0] for t in range(13)]; segs += list(zip(pts, pts[1:]))
            last = c[-1]
    L, R = [], []
    for y in ys:
        xs = [a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]) for a, b in segs if (a[1] <= y) != (b[1] <= y)]
        L.append(min(xs) if xs else None); R.append(D[n]['w']-max(xs) if xs else None)
    return L, R


def pairs():
    """how often two letters meet: lowercase words, words with a capital, words in capitals"""
    C = collections.Counter()
    for w in open('/usr/share/dict/words'):
        w = w.strip().lower()
        if w.isascii() and w.isalpha() and len(w) > 2:
            for a, b in zip(w, w[1:]): C[a, b] += 1; C[a.upper(), b.upper()] += .5
            C[w[0].upper(), w[1]] += 1
    n = sum(C.values()); return {k: v/n for k, v in C.items()}


YS = [y-2 if y else 2 for y in range(-200, 780, 20)]; CAP = 230            # lines that catch the corners at the base, the x-height and the capitals
def shut(p, k=8):
    """an opening between two arms, as in E or c, counts as filled: only the outer shape is spaced"""
    q = [999 if v is None else v for v in p]; out = [min(v, max(min(q[max(0, i-k):i+1]), min(q[i:i+k+1]))) for i, v in enumerate(q)]; return [None if v >= 999 else v for v in out]
SLANT_ = (0, 4, 18)                   # parts 20 or 40 units apart in height need less room between them


def near(pr, a, b):
    r_, l_ = pr[a][1], pr[b][0]; return min([r_[i]+l_[i+j]+SLANT_[abs(j)] for i in range(len(YS)) for j in (-2, -1, 0, 1, 2) if 0 <= i+j < len(YS) and r_[i] is not None and l_[i+j] is not None] or [999])


def area(pr, a, b):
    r_, l_ = pr[a][1], pr[b][0]; za = [i for i, v in enumerate(r_) if v is not None]; zb = [i for i, v in enumerate(l_) if v is not None]
    lo, hi = max(za[0], zb[0]), min(za[-1], zb[-1])
    if hi-lo < 4: lo, hi = min(za[0], zb[0]), max(za[-1], zb[-1])
    tot = [min((CAP if r_[i] is None else min(r_[i], CAP))+(CAP if l_[i] is None else min(l_[i], CAP)), CAP) for i in range(lo, hi+1)]; return sum(tot)/len(tot)


def spaced(D):
    """the characters that are spaced and kerned"""
    letters = [n for n in D if len(n) == 1 and n != '_']+list(ALT.values())+['AE', 'OE', 'ae', 'oe', 'Eth', 'eth', 'Thorn', 'thorn', 'Oslash', 'oslash', 'germandbls', 'uni1E9E', 'dotlessi', 'uni0237', 'Lslash', 'lslash', 'Hbar', 'hbar', 'dcroat']+LETTERS
    punct = 'period comma colon semicolon hyphen endash emdash quoteright quoteleft quotedblright quotedblleft quotesingle quotedbl slash parenleft parenright guilsinglleft guilsinglright guillemotleft guillemotright question exclam ampersand at asterisk ellipsis quotesinglbase quotedblbase'.split()
    return letters, punct+[n+'.case' for n in CASE if n in punct]


def apart(a, b, letters):
    """a sign at the height of the capitals never meets a small letter"""
    return any(p.endswith('.case') and q in letters and not q[0].isupper() for p, q in ((a, b), (b, a)))


def solve_fit(W_, n1, n2, g1, g2, letters):
    """side space for every letter, by least squares: what most of its pairs ask for"""
    import numpy as np
    k1, k2 = [a for a in n1 if a in letters], [b for b in n2 if b in letters]; of1 = {m: k for k, ms in g1.items() for m in ms}; F = collections.Counter(); r1 = {m: ms[0] for ms in g1.values() for m in ms}; r2 = {m: ms[0] for ms in g2.values() for m in ms}
    for (a, b), q in pairs().items(): F[r1[a], r2[b]] += q
    A, y = [], []
    for i, a in enumerate(k1):
        for j, b in enumerate(k2):
            q = (F[a, b]+4e-5)**.5; row = np.zeros(len(k1)+len(k2)); row[i] = row[len(k1)+j] = q; A.append(row); y.append(q*W_[a, b])
    # one room for one shape: sides that look the same get the same room, and a symmetrical letter gets it on both sides
    def tie(p, q, d=0):
        row = np.zeros(len(k1)+len(k2))
        for (n, side), z in ((p, 3.), (q, -3.)): row[k1.index(r1[n]) if side else len(k1)+k2.index(r2[n])] += z
        if row.any(): A.append(row); y.append(d*3.)
    for side, ms in ((0, 'cdegoq'), (0, 'bhiklmnpr'), (0, 'CGOQ'), (0, 'BDEFHIKLMNPR'), (1, 'obp'), (1, 'idq'), (1, 'nhm'), (1, 'OD'), (1, 'HIMN')):
        for m_ in ms[1:]: tie((ms[0], side), (m_, side))
    for m_ in 'oOHIivwxAVWTYUuMNX': tie((m_, 0), (m_, 1))
    A.append(np.r_[np.ones(len(k1)), -np.ones(len(k2))]*.02); y.append(0); A = np.vstack(A+[np.eye(len(k1)+len(k2))*.004]); y = np.r_[y, np.zeros(len(k1)+len(k2))]
    s = np.linalg.lstsq(A, y, rcond=None)[0]; R = dict(zip(k1, s)); L = dict(zip(k2, s[len(k1):])); fit = {}
    for n in letters: t = 2*round((L[r2[n]]+R[r1[n]])/2); dl = round((L[r2[n]]-R[r1[n]]+t)/2); fit[n] = (dl, t-dl)
    return fit


def keep_fit(file, name, out):
    with open(os.path.join(HERE, file), 'w') as fh:
        fh.write(f'"""Side space of each letter (left, right), solved by build_ufo.py --fit from how often letters meet.\nIndex 0 is the headline cut, 1 the reading cut."""\n{name} = (\n' + ',\n'.join('    {'+', '.join(f"'{n}': {v}" for n, v in f_.items() if v != (0, 0))+'}' for f_ in out)+')\n')


def kerning(fonts, DD, refit=False):
    """one table for the weights of a cut: spaced by eye-area in Regular, checked for collisions in Black and Thin"""
    TARGETS = (182, 150)
    letters, punct = spaced(DD[1])
    prof = [{n: profile(D, n, YS) for n in letters+punct} for D in DD]
    for i, p in enumerate(prof):                                                   # measured as if no letter had been fitted
        for n in letters:
            dl, dr = FIT[CUTS[i//3][1]].get(SWAP.get(n, n), (0, 0)); L, R = p[n]; p[n] = ([None if v is None else v-dl for v in L], [None if v is None else v-dr for v in R])
    shp = [{n: tuple(map(shut, p[n])) for n in p} for p in prof]
    key = lambda p: tuple(None if v is None else round(v/8) for v in p); g1, g2 = collections.OrderedDict(), collections.OrderedDict()
    for n in letters+punct: g1.setdefault(sum((key(p[n][1]) for p in prof), ()), []).append(n); g2.setdefault(sum((key(p[n][0]) for p in prof), ()), []).append(n)
    f = fonts[1]; members = collections.defaultdict(list)
    for gl in f:
        if len(gl.components) > 1 and gl.components[0].baseGlyph in prof[1] and gl.name not in APOS and not set(gl.unicodes) & set(LIGS): members[gl.components[0].baseGlyph].append(gl.name)
    for n in ROUNDS: members[n].append(n+'.round')
    horned = {gl.name for gl in f if any(q.baseGlyph.startswith('uni031B') for q in gl.components)}              # a horn fills the space on the right, so these keep their own spacing there
    def write(gr, side):
        out = {}
        for ms in gr.values():
            nm = f'public.kern{side}.{ms[0]}'; out[ms[0]] = nm
            for q in fonts: q.groups[nm] = ms+[x for m in ms for x in members[m] if side == 2 or x not in horned]
        return out
    n1, n2 = write(g1, 1), write(g2, 2); T_ = [{}, {}]; W_ = {}
    for a in n1:
        for b in n2:
            if a in punct and b in punct or apart(a, b, letters): continue
            vs = []; tight = []
            for c, TARGET in enumerate(TARGETS):
                pr = prof[c*3:c*3+3]; av = area(shp[c*3+1], a, b); mn = [near(p, a, b) for p in pr]; floor = ((60, 62, 52), (52, 54, CAPS if a[0].isupper() and b[0].isupper() and a in letters and b in letters else 44))[c]; soft = tuple(q-10 for q in floor)
                v = -min((av-TARGET)*.8, 110) if av > TARGET+16 else 0
                v = max([v]+[q-m for q, m in zip(floor, mn)]) if v or min(m-q for q, m in zip(soft, mn)) < 0 else 0
                vs.append(2*round(v/2)); tight.append(min(m-q for q, m in zip(floor, mn)))
            W_[a, b] = vs; low = lambda n: n[0].islower() and n in letters; least = 20 if a in punct or b in punct else 26 if low(a) and not low(b) else 12      # rare meetings only when they show
            for (c, (_, T, _)), v in zip(enumerate(CUTS), vs):
                fs = FIT[T].get(SWAP.get(a, a), (0, 0))[1]*(a in letters)+FIT[T].get(SWAP.get(b, b), (0, 0))[0]*(b in letters); v -= fs; must = tight[c]+fs < -16 and not (a in punct or b in punct)      # what the letters' own side space left too close
                if must: v = max(v, -tight[c]-fs-6)
                if must or abs(v) >= (10 if v > 0 and not (low(a) and not low(b)) else least): T_[c][(n1[a], n2[b])] = 2*round(v/2)
    if refit:
        out = [solve_fit({q: v[c] for q, v in W_.items()}, n1, n2, g1, g2, letters) for c in (1, 0)]          # FIT is indexed by T: 0 headline, 1 reading
        keep_fit('fit.py', 'FIT', out)
    for i, q in enumerate(fonts): q.kerning.update(T_[i//3])
    print('kerning pairs', len(T_[0]), len(T_[1]), 'classes', len(n1), len(n2))


def kerning_black(wide, DB, f0, D1, refit=False):
    """the Black, spaced and kerned by the same eye as the Regular. Its white is measured against its own letters: they are darker inside, so they stand closer"""
    letters, punct = spaced(DB[0]); g1, g2 = [{ms[0]: [m for m in ms if m in DB[0]] for g, ms in f0.groups.items() if g.startswith(f'public.kern{z}')} for z in (1, 2)]; n1, n2 = [{a: f'public.kern{z}.{a}' for a in g} for z, g in ((1, g1), (2, g2))]
    P = pairs(); out = {}
    for c, (q, D) in enumerate(zip(wide, DB)):
        T = CUTS[c][1]; F = WIDE[1]; TARGET = (182, 150)[c]*ROOM[c]; prof = {n: profile(D, n, YS) for n in letters+punct}; side = lambda n, z: FITB[T].get(SWAP.get(n, n), (0, 0))[z]*F*(n in letters)
        for n in letters: L, R = prof[n]; prof[n] = ([None if v is None else v-side(n, 0) for v in L], [None if v is None else v-side(n, 1) for v in R])
        shp = {n: tuple(map(shut, prof[n])) for n in prof}; W_ = {}; K = {}
        for a in n1:
            for b in n2:
                if a in punct and b in punct or apart(a, b, letters): continue
                av, mn = area(shp, a, b), near(prof, a, b); floor = (56, CAPS if a[0].isupper() and b[0].isupper() and a in letters and b in letters else 46)[c]
                v = -min((av-TARGET)*.8, 120) if av > TARGET+16 else 0
                v = max(v, floor-mn) if v or mn < floor-10 else 0; W_[a, b] = 2*round(v/2); low = lambda n: n[0].islower() and n in letters; least = 20 if a in punct or b in punct else 26 if low(a) and not low(b) else 12
                fs = side(a, 1)+side(b, 0); v = W_[a, b]-fs; must = mn-floor+fs < -16 and not (a in punct or b in punct)
                if must: v = max(v, floor-mn-fs-6)
                if must or abs(v) >= (10 if v > 0 and not (low(a) and not low(b)) else least): K[n1[a], n2[b]] = 2*round(v/2)
        if refit:
            fit = out[T] = solve_fit(W_, n1, n2, g1, g2, letters); least_ = (32, 23)[c]          # two rounds that meet keep this much each, or in the Black they would read as one dark spot
            def belly(p):
                """how near a round side comes to the edge; None for a side that is not round"""
                q = [i for i, v in enumerate(p) if v is not None]; i = min(q, key=lambda i: p[i]); return p[i] if min(p[q[0]], p[q[-1]])-p[i] > 40 and q[0]+3 < i < q[-1]-3 else None
            for n in letters: fit[n] = tuple(v if (z := belly(p)) is None or z+v >= least_ else round(least_-z) for v, p in zip(fit[n], prof[n]))
        q.groups.update({g: list(ms) for g, ms in f0.groups.items()}); q.kerning.update(K)
        m = sum(P.get((a, b), 0)*area(shp, a, b) for a in letters for b in letters if len(a)+len(b) == 2)/sum(P.get((a, b), 0) for a in letters for b in letters if len(a)+len(b) == 2)
        print(CUTS[c][0] or 'reading', 'Black: kerning pairs', len(K), 'mean white', round(m), 'aimed at', round(TARGET))
    if refit: keep_fit('fit_black.py', 'FITB', [{n: tuple(round(z/WIDE[1]) for z in v) for n, v in out[T].items()} for T in (0, 1)])


def touch(fonts, black):
    """the pairs set by eye, touch.py: whole classes for letters and signs, single pairs for figures"""
    from touch import TOUCH
    per = len(fonts)//2; g1, g2 = [{m: g for g, ms in fonts[0].groups.items() if g.startswith(f'public.kern{z}') for m in ms} for z in (1, 2)]
    for A_, B_, read, head in TOUCH:
        ps = {(g1.get(a, a), g2.get(b, b)) for a in A_.split() for b in B_.split()}
        for i, f in enumerate(fonts):
            v = (read, head)[i//per][black]
            for q in ps: f.kerning[q] = f.kerning.get(q, 0)+v


def lend(f, T, black):
    """Side space for when an app leaves kerning off: heavy T V W Y A would touch each other. open.json says how much each letter needs (tools: kern/open.py).
    With kerning on every pair gives it back, so nothing moves. The room of signs in touch.py is not given back"""
    import json
    from touch import room_of
    cats = f.lib['public.openTypeCategories']; hid = set(f.lib['public.skipExportGlyphs'])
    for z in (1, 2):                  # figures, symbols and everything else that is not kerned by class: one class, so that it gets the room back as well
        has = {m for g, ms in f.groups.items() if g.startswith(f'public.kern{z}') for m in ms}; f.groups[f'public.kern{z}.others'] = [gl.name for gl in f if gl.name not in has and gl.name not in hid and gl.width and (gl.contours or gl.components) and cats.get(gl.name) != 'mark']
    J = json.load(open(os.path.join(HERE, 'open.json')))[f'{T}'+'B'*black]; cm = {u: gl.name for gl in f for u in gl.unicodes}; cls = [{g: ms for g, ms in f.groups.items() if g.startswith(f'public.kern{z}')} for z in (2, 1)]; need = [{}, {}]
    for c, v in J.items():
        if c.isalpha(): need[0][cm[ord(c)]], need[1][cm[ord(c)]] = v
    of = [{m: g for g, ms in c.items() for m in ms} for c in cls]; give = [{g: max([need[z].get(m, 0) for m in ms]) for g, ms in cls[z].items()} for z in (0, 1)]          # one shape, one room
    own = {n: v[black] for n, v in room_of(T).items()}; own |= {n+'.case': v for n, v in own.items() if n+'.case' in f}
    L, R = [{gl.name: give[z].get(of[z].get(gl.name), 0)+own.get(gl.name, (0, 0))[z] for gl in f} for z in (0, 1)]; lig = {name_of(u): q.split() for u, q in LIGS.items()}
    for gl in f:
        l, r = L[gl.name], R[gl.name]
        if gl.name in lig: continue
        for c in gl.contours:
            for q in c: q.x += l
        for q in gl.components: t = list(q.transformation); t[4] += l-L[q.baseGlyph]; q.transformation = type(q.transformation)(*t)
        for q in gl.anchors: q.x += l
        gl.width += l+r
    for n, seq in lig.items():
        x = 0; assert len(f[n].components) == len(seq), n
        for q, m in zip(f[n].components, seq): t = list(q.transformation); t[4] = x; q.transformation = type(q.transformation)(*t); x += f[m].width
        f[n].width = x
    kr = f.kerning; lent = lambda a, b: give[1].get(a if a in give[1] else of[1].get(a), 0)+give[0].get(b if b in give[0] else of[0].get(b), 0); sign = lambda g: g.endswith('.others') or not any(m in f and f[m].unicodes and chr(f[m].unicodes[0]).isalpha() for m in f.groups[g])
    for q in list(kr): kr[q] -= lent(*q)
    for a in give[1]:
        for b in give[0]:
            if (a, b) not in kr and lent(a, b) and not (sign(a) and sign(b)): kr[a, b] = -lent(a, b)


def halfway(a, b, t, style, wght):
    """the Bold: a point on the way from the Regular to the heavy end, so everything from Thin to Bold is what it was before the wide Black came"""
    f = copy.deepcopy(a); w = lambda p, q: round(p+(q-p)*t); f.info.styleName = STY(style); f.info.openTypeOS2WeightClass = wght
    if ITAL: f.info.styleMapFamilyName = f'{FAMILY} {style}'
    for gl in f:
        h = b[gl.name]; gl.width = w(gl.width, h.width); assert len(gl.contours) == len(h.contours) and len(gl.components) == len(h.components), gl.name
        for p, q in zip(gl.contours, h.contours):
            assert len(p) == len(q) or ONLY and gl.name not in ONLY, gl.name
            for u, v in zip(p, q): u.x, u.y = w(u.x, v.x), w(u.y, v.y)
        for p, q in zip(gl.components, h.components): r = list(p.transformation); r[4], r[5] = w(r[4], q.transformation[4]), w(r[5], q.transformation[5]); p.transformation = type(p.transformation)(*r)
        for p, q in zip(gl.anchors, h.anchors): assert p.name == q.name; p.x, p.y = w(p.x, q.x), w(p.y, q.y)
    return f


def tail(f, by=8):
    """the headline Bold: the top edge of the tail of Q a little lower, along its own sides, so its corner ends inside the ring and leaves no notch"""
    c = next(c for c in f['Q'].contours if len(c) == 4); P = list(c); top = max(p.y for p in P); at = [i for i, p in enumerate(P) if p.y == top]; assert len(at) == 2
    for i in at: p = P[i]; q = next(P[k] for k in ((i+1)%4, i-1) if P[k].y != top); p.x, p.y = round(p.x+(q.x-p.x)*by/(p.y-q.y)), p.y-by


def clear(fonts, per=3, FLOOR=((26, 24, 14), (22, 18, 10)), RARELY=((14, 12, 8), (12, 10, 7))):
    """No two characters may touch. Every pair that can meet in real text is measured in Thin, Regular and Black, accents and punctuation included;
    the few that come too close get their own value, the same in every weight"""
    import numpy as np
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    B, Y0, N = 10, -340, 144; f0 = fonts[0]; cats = f0.lib['public.openTypeCategories']; skip = set(f0.lib['public.skipExportGlyphs'])
    uni_of = {}
    for gl in f0:
        for u in gl.unicodes[:1]: uni_of[gl.name] = u
    def kind(n):
        b = n.split('.')[0]; u = uni_of.get(n, uni_of.get(b))
        if u is None or cats.get(n) == 'mark' or n in skip or n.endswith('.dnom') or u in LIGS or u == 0x2044 or not f0[n].width: return None
        c = chr(u); g = ud.category(c)
        if c == '_': return '_'
        if n.endswith('.tf'): return 't'
        if g[0] == 'L': return 'n' if g == 'Lm' and u > 0x2C0 else ('U' if g == 'Lu' else 'l') if u > 0x7F else ('A' if g == 'Lu' else 'a')
        if g in ('Nd', 'No'): return '9' if g == 'Nd' else 'n'
        return {'S': '$' if g == 'Sc' else 's', 'P': 'p'}.get(g[0])
    names = [gl.name for gl in f0 if kind(gl.name)]; K = np.array([kind(n) for n in names]); is_ = lambda ks: np.isin(K, list(ks))
    C = [chr(uni_of.get(n, uni_of.get(n.split('.')[0]))) for n in names]; case = np.array([n.endswith('.case') for n in names]); RARE = np.array([c in '‟‛ʽ‖⟨⟩†‡¶⁄′″‰ſ№ℓ℮' for c in C])
    alphabets = [set(q.strip()) for q in open(os.path.join(HERE, 'languages.txt'), encoding='utf-8')]; own = np.array([[c in q for q in alphabets] for c in C], int); plain = np.array([ord(c) < 128 for c in C]); L_ = is_('UlAa')
    meet = (own @ own.T > 0) | np.outer(plain, own.any(1) | ~L_) | np.outer(own.any(1) | ~L_, plain) | np.outer(~L_ & ~RARE, own.any(1) | ~L_) | np.outer(own.any(1) | ~L_, ~L_ & ~RARE)          # two letters meet only if one alphabet has both
    ok = np.zeros((len(names),)*2, bool)
    for a, b in (('UlAa', 'la'), ('UA', 'UA'), ('a', 'A'), ('UlAa', 'p'), ('p', 'UlAap'), ('9', '9p$aAns'), ('p$aAs', '9'), ('$', 'pA'), ('pA', '$'), ('aA', 'ns'), ('s', 'aAp'), ('n', 'paA9'), ('p', 'ns'), ('_', 'UlAa9'), ('UlAa9', '_')): ok |= np.outer(is_(a), is_(b))
    ok &= meet & ~np.outer(case, is_('la')) & ~np.outer(is_('la'), case); rare = np.zeros_like(ok)          # and what hardly ever meets, a small letter before a capital or a tabular figure after a letter: it only may not touch
    for a, b in (('UlAa', 'UA9$st'), ('9$snpt', 'UlAa'), ('$9s', 'p$9s'), ('p$s', 't'), ('t', 'p$s')): rare |= np.outer(is_(a), is_(b))
    rare &= meet & ~ok & ~np.outer(case, is_('la')) & ~np.outer(is_('la'), case)
    def sides(f):
        L, R = np.full((len(names), N), 1e6), np.full((len(names), N), 1e6)
        for i, n in enumerate(names):
            p = DecomposingRecordingPen(f); f[n].draw(p); segs = []; last = st = None
            for o, a in p.value:
                if o == 'moveTo': last = st = a[0]
                elif o == 'lineTo': segs.append((last, a[0])); last = a[0]
                elif o == 'curveTo': pts = [at((last, *a), t/12)[0] for t in range(13)]; segs += zip(pts, pts[1:]); last = a[-1]
                elif st: segs.append((last, st))
            for (x0, y0), (x1, y1) in segs:
                t = np.linspace(0, 1, max(2, int(max(abs(x1-x0), abs(y1-y0))/5))); r = ((y0+(y1-y0)*t-Y0)//B).astype(int).clip(0, N-1); x = x0+(x1-x0)*t
                np.minimum.at(L[i], r, x); np.minimum.at(R[i], r, f[n].width-x)
        return np.minimum.reduce([L, np.roll(L, 1, 1), np.roll(L, -1, 1)]), R
    g1 = {m: g for g, ms in f0.groups.items() if g.startswith('public.kern1') for m in ms}; g2 = {m: g for g, ms in f0.groups.items() if g.startswith('public.kern2') for m in ms}; made = {0: {}, 1: {}}
    for c in (0, 1):
        kr = fonts[c*per].kerning; now = np.array([[kr.get((g1.get(a), g2.get(b)), 0) for b in names] for a in names]); more_ = np.zeros_like(now, float)
        for m in range(per):
            L, R = sides(fonts[c*per+m]); gap = np.array([(R[i][None]+L).min(1) for i in range(len(names))])+now; more_ = np.maximum(more_, np.where(rare, RARELY[c][m], FLOOR[c][m])+12*(K[None] == 't')*(is_('UlAa')[:, None])-gap)          # Q2, K2 in a table are common enough to need real room
        for i, j in np.argwhere((ok | rare) & (more_ > 1)): made[c][names[i], names[j]] = int(2*math.ceil((now[i, j]+more_[i, j])/2))
        made[c, 'now'] = now
    ix = {n: i for i, n in enumerate(names)}
    for c in (0, 1):
        for q in made[1-c].keys()-made[c].keys(): made[c][q] = int(made[c, 'now'][ix[q[0]], ix[q[1]]])          # both cuts list the same pairs
        for f in fonts[c*per:c*per+per]: f.kerning.update(made[c])
    print('pairs that needed room of their own', len(made[0]))
    return made


def catalan(f):
    """The dot between two l. It stands in the middle of the white between the two stems, in the ready-made letters (one code for l and dot) and in the pair of l
    and dot that people type: periodcentered.loclCAT and its capital form bring the next l to the same place, so both ways of writing look the same"""
    def stem(gl, y, last):
        xs = []
        for c in gl.contours:
            if c in dots: continue
            for p, q in zip(c, [*c[1:], c[0]]):
                if min(p.y, q.y) <= y <= max(p.y, q.y) and p.y != q.y: xs.append(p.x+(q.x-p.x)*(y-p.y)/(q.y-p.y))
        return max(xs) if last else min(xs)
    d0 = f['periodcentered']; x0, y0 = (min(q[i] for q in ((p.x, p.y) for p in d0.contours[0])) for i in (0, 1)); cats = f.lib['public.openTypeCategories']
    for one, l, n in (('ldot', 'l', 'periodcentered.loclCAT'), ('Ldot', 'L', 'periodcentered.loclCAT.case')):
        gl = f[one]; dots = [gl.contours[-1]]; dot_ = gl.contours[-1]; a, b = min(p.x for p in dot_), max(p.x for p in dot_); y = (min(p.y for p in dot_)+max(p.y for p in dot_))/2; low = min(p.y for p in dot_)
        assert len(dot_) == len(d0.contours[0]) and abs((b-a)-(max(p.x for p in d0.contours[0])-x0)) <= 2, one          # the same dot as the plain sign
        go = round((stem(gl, y, True)+gl.width+stem(f[l], y, False)-a-b)/2)
        for p in dot_: p.x += go
        off = min(p.x for p in gl.contours[0])-min(p.x for p in f[l].contours[0]); wide = gl.width-off-f[l].width; w_ = max(wide, 20)          # a width of its own, kerning takes back what is too much
        g = f.newGlyph(n); g.width = w_; g.getPointPen().addComponent('periodcentered', (1, 0, 0, 1, round(a+go-off-f[l].width-x0), round(low-y0))); f.kerning[n, l] = wide-w_; cats[n] = 'base'
        f.lib['public.glyphOrder'].append(n)


def upright_caron(f):
    """The caron of d l L t is a small stroke beside the letter. uni030C.alt is that stroke as a mark of its own, for a caron that is typed after the letter and not joined to it by the app"""
    n = 'uni030C.alt'; g = f.newGlyph(n); g.width = 0; mx, my = -200, round(f.info.xHeight)
    ap = lambda gl: next(q for q in gl.components if q.baseGlyph == 'apostrophemod').transformation; ay = ap(f['lcaron'])[5]
    g.getPointPen().addComponent('apostrophemod', (1, 0, 0, 1, mx, ay)); g.appendAnchor(dict(name='_topright', x=mx, y=my))
    for done, base in (('dcaron', 'd'), ('dcaron.round', 'd.round'), ('lcaron', 'l'), ('Lcaron', 'L'), ('tcaron', 't')):
        t, b = ap(f[done]), f[done].components[0].transformation; assert f[done].components[0].baseGlyph == base
        f[base].appendAnchor(dict(name='topright', x=round(t[4]-b[4]), y=round(my+t[5]-ay)))
    f.lib['public.openTypeCategories'][n] = 'mark'; f.lib['public.glyphOrder'].append(n)


def turkish_i(f):
    """i.loclTRK: the i of Turkish and its relatives, which keeps its dot. It is our i, with the same room and the same kerning"""
    n = 'i.loclTRK'; i = f['i']; g = f.newGlyph(n); g.width = i.width; g.getPointPen().addComponent('i', (1, 0, 0, 1, 0, 0))
    for q in i.anchors: g.appendAnchor(dict(name=q.name, x=q.x, y=q.y))
    for ms in f.groups.values():
        if 'i' in ms: ms.append(n)
    for (a, b), v in list(f.kerning.items()):
        if 'i' in (a, b): f.kerning[n if a == 'i' else a, n if b == 'i' else b] = v
        if (a, b) == ('i', 'i'): f.kerning['i', n] = f.kerning[n, 'i'] = v
    f.lib['public.openTypeCategories'][n] = 'base'; f.lib['public.glyphOrder'].append(n)


if __name__ == '__main__':
    refit = '--fit' in sys.argv; built = [master(s, W, w, T) for _, T, _ in CUTS for s, W, w, _ in MASTERS]; light = [b[0] for b in built]; kerning(light, [b[1] for b in built], refit and '--black' not in sys.argv)
    made = [master('Black', 2, 900, T, wide=True) for _, T, _ in CUTS]; wide = [b[0] for b in made]; kerning_black(wide, [b[1] for b in made], light[0], built[1][1], refit)
    if refit: sys.exit()
    touch(light, 0); touch(wide, 1); clear(light); clear(wide, 1, ((14,), (10,)), ((8,), (7,))); fonts = []
    for c in (0, 1): thin, reg, end = light[c*3:c*3+3]; fonts += [thin, reg, halfway(reg, end, BOLD_AT[c], 'Bold', 700), wide[c]]; c and tail(fonts[-2])
    for i, f in enumerate(fonts): lend(f, CUTS[i//4][1], int(i%4 == 3))
    for f in fonts: catalan(f); upright_caron(f); turkish_i(f)
    every = {q for f in fonts for q in f.kerning}; back = [{m: g for g, ms in light[0].groups.items() if g.startswith(f'public.kern{z}') for m in ms} for z in (1, 2)]
    for f in fonts:                                            # every weight lists the same pairs, a pair it does not need with the value it has anyway
        kr = dict(f.kerning); val = lambda a, b: next((kr[q] for q in ((a, b), (a, back[1].get(b)), (back[0].get(a), b), (back[0].get(a), back[1].get(b))) if q in kr), 0); f.kerning.update({q: val(*q) for q in every if q not in kr})
    room = os.path.join(HERE, 'room.json')                     # pairs that a test of every letter beside every other found touching, mostly an accented small letter before a capital: a few units more
    if os.path.exists(room):
        import json; R = json.load(open(room)); cm = {u: gl.name for gl in fonts[1] for u in gl.unicodes}; pairs = {p for x in R.values() for d in x.values() for p in d}
        for i, f in enumerate(fonts):
            more = R.get(('14', '48')[i//4], {}).get(('Thin', 'Regular', 'Bold', 'Black')[i%4], {}); kr = f.kerning; val = lambda a, b: next((kr[q] for q in ((a, b), (a, back[1].get(b)), (back[0].get(a), b), (back[0].get(a), back[1].get(b))) if q in kr), 0)
            kr.update({(cm[ord(p[0])], cm[ord(p[1])]): val(cm[ord(p[0])], cm[ord(p[1])])+more.get(p, 0) for p in pairs})
    from lineup import lineup; put = lineup(fonts)[0]; print('smooth points put back on one line', len(put), 'in', len({q[0] for q in put}), 'glyphs')
    ys = []
    for f in fonts:
        def ext(n, dy=0):
            for c in f[n].contours: ys.extend(p.y+dy for p in c)
            for q in f[n].components: ext(q.baseGlyph, dy+q.transformation[5])
        for gl in f: ext(gl.name)
    ds = DesignSpaceDocument()
    op = AxisDescriptor(tag='opsz', name='Optical Size', minimum=14, default=14, maximum=48); op.map = [(14, 14), (20, 16), (32, 32), (48, 48)]; ds.addAxis(op)
    ax = AxisDescriptor(tag='wght', name='Weight', minimum=100, default=400, maximum=900); ax.map = [(w, d) for _, w, d in WEIGHTS]; ds.addAxis(ax)
    for i, f in enumerate(fonts):
        (cut, _, z), (s, w, d) = CUTS[i//4], OUT[i%4]; main = i == 1; nm = f'Vikarna{cut}{IT}-{s}'
        f.info.openTypeOS2WinAscent, f.info.openTypeOS2WinDescent = max(1110, int(max(ys))), max(610, int(-min(ys))); p = os.path.join(HERE, nm+'.ufo')
        if os.path.exists(p): shutil.rmtree(p)
        f.save(p); ds.addSource(SourceDescriptor(filename=nm+'.ufo', name=nm, familyName=FAMILY, styleName=STY(s), location={'Weight': d, 'Optical Size': z}, copyInfo=main, copyFeatures=main, copyLib=main))
    for s, w, d in WEIGHTS: ds.addInstance(InstanceDescriptor(name=f'Vikarna {STY(s)}', familyName=FAMILY, styleName=STY(s), styleMapFamilyName=FAMILY if s in ('Regular', 'Bold') else f'{FAMILY} {s}', styleMapStyleName=' '.join(x for x in ('bold' if s == 'Bold' else '', 'italic' if ITAL else '') if x) or 'regular', filename=f"instances/Vikarna-{STY(s).replace(' ', '')}.ufo", location={'Weight': d, 'Optical Size': 14}))
    ds.write(os.path.join(HERE, 'Vikarna-Italic.designspace' if ITAL else 'Vikarna.designspace')); ITAL and print('worst fitted curve, units off:', round(max(__import__('pen').WORST), 2)); print('y range', min(ys), max(ys), 'glyphs', len(fonts[1]))
