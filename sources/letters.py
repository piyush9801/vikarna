"""Vikarna: a geometric sans drawn on one grid of squares and their diagonals, in two cuts.

The grid
  x-height, capital height and the full line stand 3 : 4 : 5, the sides of the oldest right triangle:
  540, 720 and 900 units, with a descender of 180. One square is 45 units, a quarter of the descender,
  so the x-height is 12 squares, capitals 16, ascenders 17, descenders 4.
The two cuts (optical size)
  T = 0, headline: true circles, a light diagonal stress (thick to thin about 1.3), close spacing.
  T = 1, reading: the circle is a little narrower, the stress almost level, strokes sturdier, spacing open.
Rules
  1. The outside of a round is a circle; the inside is an ellipse that leans along the falling diagonal.
  2. So contrast runs along the diagonal: strokes that fall are thicker, strokes that rise are thinner, uprights
     and levels sit in between. Every straight stroke weighs what the O weighs at its angle.
  3. A stem is a tangent of its circle: b d p q g are one shape, turned over. A curve never meets a straight with its whole
     roundness at once: it starts further back, almost flat, and tightens (pen.eased).
  4. A curve ends on a 45 degree line, a level stroke ends upright. The dot is a square standing on its corner.
  5. From Thin to Bold the advance width of a glyph is the same in every weight of a cut, so a line never reflows.
     Above Bold the letters grow wider as well as heavier, and carry their own spacing: a Black that keeps the width of
     the Bold has no room left to look any darker than it.
Each cut is drawn at three weights (Thin 100, Regular 400 and the heavy end of that range, which sets Bold 700), and once
more, wider, for Black 900, by the same instructions."""
import os
from pen import *
try: from fit import FIT               # each letter's own side space, solved from letter-pair frequencies by build_ufo.py --fit
except ImportError: FIT = ({}, {})

try: from fit_black import FITB       # the same for the Black, which has its own widths
except ImportError: FITB = FIT

BLACK = None                  # the wide Black: (how much heavier its strokes are drawn, how much wider its letters). None: the range from Thin to Bold
WIDE = (1.15, 1.11)           # strokes and letters of the Black
SIGNS = (1.12, 1.0)           # its exact signs, arrows and shapes keep their width
MARKS = (1.05, 1.0)           # and its accents, which have no room to grow
ADVS = {0: {}, 1: {}}         # advance widths of the headline cut and the reading cut
LEFT = {0: {}, 1: {}}         # where the ink starts in the Regular
EDGE = {0: {'C': 20, 'J': -18, **dict.fromkeys('BDEFHKLMNPR', 54)}, 1: {'C': 47, 'J': -8, **dict.fromkeys('BDEFHKLMNPR', 62)}}          # and in the Black of each cut: every upright starts at the same place, so heavy capitals keep an even rhythm
SQR = 45                     # one square of the grid
ITAL = os.environ.get('ITAL') == '1'
SLOPE = 1/6 if ITAL else 0   # the italic leans one square for every six: two squares over the x-height, 9.46 degrees
SWAP = {'a': 'a.ss02', 'a.ss02': 'a'} if ITAL else {}          # in the italic the one-storey a is the plain one


def core(W, T=0, F=None):
    """F: the letters of the Black are drawn narrow here and widened by F when the font is written, so everything that has to
    run at 45 degrees, and the square of the dot, is drawn steeper by F"""
    ADV = ADVS[T]
    if not ADV and W != 1: core(1, T)
    HV = BLACK if W > 1 else None
    if F is None: F = 1+(HV[1]-1)*(W-1) if HV else 1
    def mix(a, b, c, *t):
        """a value at Thin, Regular and Black; three more numbers give the reading cut its own"""
        if t and T: a, b, c = t
        if HV and 14 <= a <= 32 and 35 <= b and c >= 1.05*b: c *= HV[0]          # a stroke, not a width: heavier in the Black
        return a+(b-a)*W if W <= 1 else b+(c-b)*(W-1)
    up = lambda k: 1+(k-1)*(W-1) if HV else 1                              # the wide Black is stretched sideways, so its uprights gain and its level strokes do not: they are drawn heavier by k
    X, H, A, DE, o = 12*SQR, 16*SQR, 17*SQR, -4*SQR, 12
    snap = lambda v, n=5: max(n, round(v/n)*n)
    V, h, hs = mix(20, 72, 134, 28, 87, 138), mix(19, 65, 105, 26, 78, 109), mix(19, 57, 75, 25, 66, 78)               # stems, level strokes, level strokes stacked three high
    VC, hC, hc = mix(20, 80, 146, 29, 94, 150)*up(.98), mix(19, 72, 114, 27, 84, 118)*up(1.12), mix(19, 63, 93, 26, 74, 96)*up(1.12)             # capitals
    # a round is a little thicker at its side than a stem, or it looks thinner. One bar alone is thicker than one of three
    ro_ = mix(1, 1.03, 1.03); Vo, VCo = V*ro_, VC*ro_; hH, hE = mix(19, 63, 108, 26, 74, 112)*up(1.1), mix(19, 63, 100, 26, 74, 104)*up(1.16)
    st, rd, dg, op = mix(72, 60, 38, 84, 74, 48), mix(42, 36, 22, 54, 45, 28), mix(18, 11, 4, 28, 20, 8), mix(38, 30, 18, 50, 40, 26)
    fx = 1-.07*T                                                          # the reading cut narrows its circles
    sx = mix(0, 10, 30)                                                   # how far a stem stands outside its circle
    ln, lc = mix(.014, .085, .13, .013, .066, .10), mix(.012, .075, .12, .011, .060, .095)                       # how far the inside leans, small rounds and large
    if ITAL:
        # leaning a ring makes its falling side heavier and its rising side lighter; the inside gives that back beforehand
        back = lambda v, l, R: .174/F*(v+l)/2/(R-(v+l)/2); ln -= back(V, h, X/2+12); lc -= back(VC, hC, H/2+12)
    def th(s2, rise, v=V, l=h, R=X/2+10, s=ln):
        """rule 3: the weight of a straight stroke is what the O weighs at that angle. rise: +1 for /, -1 for \\"""
        a, b = R-v, R-l; n = (1+s2)**.5; nx, ny = s2**.5/n, rise/n          # square to the stroke
        return R-(a*a*nx*nx+b*b*ny*ny+2*a*b*s*nx*ny)**.5
    lev = lambda s2, rise: th(s2, rise)*(1+1/s2)**.5                     # the same stroke measured level
    cap = lambda s2, rise: th(s2, rise, VC, hC, H/2+10, lc)*(1+1/s2)**.5
    u1, u2, u8, d1, d2, d8 = [snap(lev(s2, q)) for q in (1, -1) for s2 in (F*F, 2, 8)]            # u rises, d falls
    U1, U2, U8, c1, c2, c8 = [snap(cap(s2, q)) for q in (1, -1) for s2 in (F*F, 2, 8)]
    k_ = mix(1, 1, .88); d1, d2, c1, c2 = [snap(q*k_) for q in (d1, d2, c1, c2)]           # in Black the falling strokes give way, or the letters clog
    G = {}

    def g(n, l, r, *paths, w=None, al=.5):
        if l or r: l += 5; r += 5
        fl_, fr_ = (FITB if HV else FIT)[T].get(SWAP.get(n, n).replace('.round', ''), (0, 0)); l += fl_; r += fr_
        if not T and n in ('zero', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'): l += 8; r += 8          # figures are not kerned, so they carry their own room
        ps = list(paths); b = bounds(ps); x0, x1 = (b[0], b[2]) if w is None else w; adv = l+(x1-x0)+r
        if HV: adv = snap(adv, 2); G[n] = dict(p=shift(ps, l-x0), w=adv); return          # its own width
        if W == 1: ADV[n] = snap(adv, 2)
        l += (ADV[n]-adv)*al
        if W == 1: LEFT[T][n] = l
        elif W > 1 and n in EDGE[T]: l = LEFT[T][n]+(EDGE[T][n]-LEFT[T][n])*(W-1)
        G[n] = dict(p=shift(ps, l-x0), w=ADV[n])

    def box(x0, y0, x1, y1): return poly(x0, y0, x1, y0, x1, y1, x0, y1)
    def loop(cs, hole=False):
        p = Path()
        for c in cs: p.b(c)
        p.hole = hole; return p
    def el(cx, cy, rx, ry=None): return [arc(cx, cy, rx, rx if ry is None else ry, q) for q in range(4)]
    def inside(x0, y0, x1, y1, s=ln): return lean(x0, y0, x1, y1, s)
    def inn(cx, cy, rx, ry, s=ln): return lean(cx-rx, cy-ry, cx+rx, cy+ry, s)
    op_ = mix(1, .85, .6)          # an open shape: its inside leans less, or its tight end sits right beside the opening
    def ring(cx, cy, R, v=V, ht=h, s=ln, rx=None): q = rx or R; return [loop(el(cx, cy, q, R)), loop(inside(cx-q+v, cy-R+ht, cx+q-v, cy+R-ht, s), True)]
    SG = {0: (1, 1), 1: (-1, 1), 2: (-1, -1), 3: (1, -1)}
    slim = mix(1, .97, .86, 1, .98, .87)                                  # how much of its weight a tail still has at the cut
    reach = mix(0, .03, .12)                                             # and how much further round it goes, in quarters
    turn = math.radians(42)
    wide = mix(.95, .95, 1.12)          # how far the inside of an open round reaches towards the opening, in half widths
    def ends(O, I, q, cx=None, cy=None, tp=None, far=1, wd=None):
        """the 45 degree cut in quarter q: through the centre, or through the point where the inside itself runs at 45.
        The stroke tapers towards it: the inside of that quarter is redrawn from its level point to the slimmer end"""
        s = SG[q]; tp = slim if tp is None else tp
        if q % 2 == 0 and tp != 1:          # the inside leans, so its tight end lies beside this opening: there the round is widened towards the opening and the end simply carries it on
            nb = I[q+1]; (ex, ey), (sx_, sy_) = nb[0], nb[3]; mid = (I[q][0][0]+sx_)/2; w_ = abs(mid-sx_); nx = sx_+s[0]*w_*max(abs(ex-sx_)/w_, wd or wide)
            I[q+1] = rev(tuple((sx_+s[0]*x_, sy_+s[1]*y_) for x_, y_ in turn90(abs(nx-sx_), abs(ey-sy_), hook(I[q+2 if q == 0 else 0], 0))))
        own = cx is None
        if own: (cx, cy), _ = at(I[q], slope45(I[q], -s[0]*s[1]/F))
        t, u = ray(O[q], cx, cy, s[0]/F, s[1]), ray(I[q], cx, cy, s[0]/F, s[1])
        if tp == 1: return t, u
        P, Q = at(O[q], t)[0], at(I[q], u)[0]; e, E = I[q+1][0] if q % 2 == 0 else I[q][0], O[q][3] if q % 2 == 0 else O[q][0]; way_ = 1 if q % 2 else -1; tn = min(math.dist(P, Q)*tp, abs(E[1]-e[1])*mix(9, 1.06, .90))/2**.5
        if own: t += reach*far*way_
        for _ in range(20):                                             # a heavy tail goes on until its inside has turned far enough, or it ends in a nib
            P = at(O[q], t)[0]; Q = (P[0]-s[0]*tn/F, P[1]-s[1]*tn); dx, dy = (Q[0]-e[0])*s[0], abs(Q[1]-e[1])
            if W <= 1 or (dx > 0 and 2*math.atan2(dy, dx) > turn*far*(W-1)): break
            if _ < 19: t += .01*way_
        assert dx > 0, ('tail', q, W, e, Q)
        up = 1 if Q[1] > e[1] else -1; nb = I[(q+1) % 4 if q % 2 == 0 else q-1]          # it takes over the bend of the round it leaves, then opens out
        c = tuple((e[0]+s[0]*x_, e[1]+up*y_) for x_, y_ in runout(dx, dy, hook(nb, q % 2)))
        I[q] = rev(c) if q % 2 == 0 else c; return t, float(q % 2)
    SQ = (math.pi/2)**.5
    def dot(cx, cy, r): d = r*SQ; return poly(cx, cy-d, cx+d/F, cy, cx, cy+d, cx-d/F, cy)
    def rot_(ps, a, cx=0, cy=0): return [q.map(lambda x, y: (cx+(x-cx)/F, y)) for q in rot(ps, a, cx, cy)]
    def leg(xt, wt, yt, xb, wb, yb): return poly(xb, yb, xb+wb, yb, xt+wt, yt, xt, yt)
    def ring_cut(cx, cy, O, I, qa, qb, far=1):
        """a round open from quarter qa on, running counter-clockwise to quarter qb"""
        (a, ai), (b, bi) = ends(O, I, qa, cx, cy, far=far), ends(O, I, qb, far=far); p = Path().b(split(O[qa], a, 1)); q = (qa+1) % 4
        while q != qb: p.b(O[q]); q = (q+1) % 4
        p.b(split(O[qb], 0, b)).b(rev(split(I[qb], 0, bi))); q = (qb-1) % 4
        while q != qa: p.b(rev(I[q])); q = (q-1) % 4
        return p.b(rev(split(I[qa], ai, 1)))
    def hung(y, R, v, ht, stem, x=None):
        """a full circle hung on a stem: the circle starts just inside the stem, its inside touches the stem"""
        x = sx if x is None else x; return [loop(el(x+R, y, R)), loop(inside(stem, y-R+ht, x+2*R-v, y+R-ht), True)]

    # ------------------------------------------------------------ rounds
    m = X/2; R = m+o; Rx = R*fx; ow = 2*Rx
    # a stem is a tangent of its circle, so b d p q and g are one shape turned over, on a full stem at every size.
    # The .round forms, where the stem melts into the circle, are a stylistic set (ss04)
    s0, s1 = 0, X
    bo = ring(Rx, m, R, Vo, rx=Rx); g('o', rd, rd, *bo)
    cut = 22 if HV else 0                                                 # the wide stem would swallow the notch where the round leaves it
    dp_ = mix(0, 34, 30); bi, Rb = (mix(8, 38, 50), Rx-mix(0, 12, 14)) if T else (3+cut+dp_, Rx-1.5-(cut+dp_)/2); bw = 2*Rb+bi          # bi: how far the circle starts inside the stem. The further in, the deeper the notch above it and the lighter the joint
    bL, bR = [[loop(el(x_+Rb, m, Rb, R)), loop(inside(l_, m-R+h, r_, m+R-h), True)] for x_, l_, r_ in ((bi, V, bw-Vo), (0, Vo, bw-V))]
    # where the inside of the bowl touches the stem, the stem steps back a little inside the ink: once both lean, two lines that only touch would cut a nick
    nk = min(4, V*.16)
    dn = ln*(R-h)                                                         # the inside leans, so it touches a stem on the left above the middle, one on the right below it
    def staff(y0, y1, z=1): y = m+z*dn; return poly(0, y0, V, y0, V, y-44, V-nk, y-44, V-nk, y+44, V, y+44, V, y1, 0, y1)
    g('b', st, rd, staff(s0, A), *bL); g('q', rd, st, *flip([staff(DE, s1, -1)], bw), *bR)
    g('p', st, rd, staff(DE, s1), *bL); g('d', rd, st, *flip([staff(s0, A, -1)], bw), *bR)
    Oo = el(Rx, m, Rx, R); g('b.round', st, rd, graft(box(0, m, V, A), Oo, 1), bo[1]); g('q.round', rd, st, graft(box(ow-V, DE, ow, m), Oo, 3), bo[1]); g('p.round', st, rd, graft(box(0, DE, V, m), Oo, 2), bo[1]); g('d.round', rd, st, graft(box(ow-V, m, ow, A), Oo, 0), bo[1])
    O, I = el(Rx, m, Rx, R), inn(Rx, m, Rx-Vo, R-h, ln*op_); g('c', rd, op-14, ring_cut(Rx, m, O, I, 0, 3))
    def ee(R, m, v, ht, hb, s=ln, rx=None):
        """the round e, small and as tall as a capital"""
        s *= mix(1, 1, .68); x = rx or R; O, I = el(x, m, x, R), inn(x, m, x-v, R-ht, s); yb = round(m-hb/2); yt = yb+round(hb); td, ti = ends(O, I, 3)
        e = Path(2*x, yb).l(2*x, m).b(O[0]).b(O[1]).b(O[2]).b(split(O[3], 0, td)).b(rev(split(I[3], 0, ti))).b(rev(split(I[2], level(I[2], yb), 1)))
        # the eye closes on the bar's upper edge. With little or no lean that lies above its widest point, so the cut falls on the quarter before
        over = I[2][0][1] < yt; top = I[2][0][1] < yt+64; yc = yt+(I[1][0][1]-yt)*.45; a = split(I[1], 0, level(I[1], yc)) if top else I[1]; b = (split(I[1], level(I[1], yc), level(I[1], yt)) if over else bend(I[1], level(I[1], yc), I[2], level(I[2], yt))) if top else split(I[2], 0, level(I[2], yt))
        eye = Path().b(split(I[0], level(I[0], yt), 1)).b(a)
        if s or top: eye.b(b)          # without a lean too, or the bar's upper edge would slope, as it did in the estimated sign of version 1.0
        eye.hole = True
        return [e, eye]
    g('e', rd, rd-4, *ee(R, m, Vo, h, hs, rx=Rx))

    # ------------------------------------------------------------ arches: half a circle on two legs
    def arch(x0, x1, v=V, ht=h, top=X+o, foot=0, sx=sx, cut=None):
        r = (x1-x0-sx)/2; cx, cy = x1-r, top-r; O = el(cx, cy, r); rx = (x1-x0)/2-v; I = inn(x0+v+rx, cy, rx, r-ht); I[1] = lead(I[1], None, (999, (0, -1)), .16)
        # the curve leaves the stem at height yj, at a node the stem has too; below it the arch hides inside the stem.
        # cut: the height at which the next arch leaves this one's right leg; the leg then hides inside its own stem as well
        yj = I[1][3][1]; c0 = O[0] if cut is None else split(O[0], level(O[0], cut), 1); xr = c0[0][0]
        q = Path(x1-v, foot).l(xr, foot).b(c0).b(O[1]).l(x0+sx, cy-60, x0+v-min(6, v*.3), cy-60, x0+v-min(6, v*.3), yj, x0+v, yj).b(rev(I[1])).b(rev(I[0])); q.yj = yj; return q
    def post(x0, y0, x1, y1, q):
        """a stem with a node exactly where the arch q leaves it, so the two never part at a slant"""
        return poly(x0, y0, x1, y0, x1, q if isinstance(q, float) else q.yj, x1, y1, x0, y1)
    sa = mix(0, 38, 60)+(10 if HV else 0); nw = mix(432, 440, 478, 432, 446, 484)
    an = arch(0, nw, sx=sa); g('n', st, st-10, post(0, 0, V, X, an), an); g('h', st, st-10, post(0, 0, V, A, an), an)
    def cup(w, v, ht, top, s):
        """two stems and the half circle between them"""
        r = w/2; O, I = el(r, r-o, r), inn(r, r-o, r-v, r-ht, s); return Path(0, top).b(O[2]).b(O[3]).l(w, top, w-v, top).b(rev(I[3])).b(rev(I[2])).l(v, top)
    uw = mix(428, 436, 472, 430, 442, 480); U = [cup(uw, V, h, X, ln*.6)]; g('u', st-10, st-10, *U)
    mw, vm = mix(716, 724, 762, 724, 742, 786), mix(20, 72, 124, 27, 80, 128); mp = (mw-vm)/2
    a2_ = arch(mp, mw, vm, sx=sa); a1_ = arch(0, mp+vm, vm, sx=sa, cut=a2_.yj); g('m', st, st-10, post(0, 0, vm, X, a1_), a1_, a2_, poly(mp+vm*.3, 0, mp+vm, 0, mp+vm, a2_.yj, mp+vm*.3, a2_.yj))
    rr = mix(160, 162, 156, 158, 160, 158); sr = mix(0, 48, 95); O, I = el(sr+rr, X+o-rr, rr), inside(V, X+o-2*rr+h, sr+2*rr-V*.86, X+o-h, ln*mix(1, .6, .1)); t, u = ends(O, I, 0, sr+rr, X+o-rr, wd=mix(.95, .95, .98)); I[1] = lead(I[1], None, (999, (0, -1)), .16)
    yj = float(I[1][3][1]); g('r', st, op-16, post(0, 0, V, X, yj), Path().b(split(O[0], t, 1)).b(O[1]).l(sr, O[1][3][1]-60, V-min(6, V*.3), O[1][3][1]-60, V-min(6, V*.3), yj, V, yj).b(rev(I[1])).b(rev(split(I[0], u, 1))))

    # ------------------------------------------------------------ one hook for f, t, l and j
    def foot(x, top, v, ht, r, e, ri):
        """a stem that turns on a quarter circle of radius r and runs level to e; ri is the radius inside the turn"""
        return Path(x+v, top).l(x, top).b(arc(x+r, r, r, r, 2)).l(x+e, 0, x+e, ht).b(rev(arc(x+v+ri, ht+ri, ri, ri, 2)))
    def tail(x, top, r, cy, v=V, ht=h, rx=None, nk=0, yk=0):
        """a stem with its right edge at x that turns left on a circle around (x-r, cy). nk: how far it steps back inside the ink at the height yk, where a bowl touches it"""
        q = rx or r; O, I = el(x-q, cy, q, r), inn(x-q, cy, q-v, r-ht, ln*op_); t, u = ends(O, I, 2, x-q, cy)
        return Path().b(split(O[2], t, 1)).b(O[3]).l(x, top, x-v, top, *((x-v, yk+44, x-v+nk, yk+44, x-v+nk, yk-44, x-v, yk-44) if nk else ())).b(rev(I[3])).b(rev(split(I[2], u, 1)))
    vh = mix(20, 72, 130, 28, 86, 137); hh_ = mix(19, 62, 98, 25, 73, 102); hk = (mix(120, 130, 150), mix(180, 196, 236), mix(100, 66, 40)); hj = (hk[0], mix(180, 196, 244), hk[2])
    g('l', st, op-10, foot(0, A, vh, hh_, *hk))
    tb_ = mix(140, 136, 118); tl = mix(56, 54, 44, 80, 76, 56)                 # the head of t is cut at 45
    tt = foot(0, X, vh, hh_, *hk); th_t = mix(120, 120, 150, 120, 126, 156); th_t = max(th_t, vh*F+24) if HV else th_t; tt.p[0] = ('M', (vh, X+th_t)); tt.p[1] = ('L', (0, X+th_t-vh*F))          # above the bar the stem always shows before it is cut
    g('t', op-20, op-20, tt, box(-tl, X-h, vh+tb_, X), w=(-tl, vh+tb_+6))
    fl = mix(56, 54, 44, 80, 76, 56); ft = shift(flop([foot(0, A, vh, hh_, *hk)], A), fl)[0]
    g('f', op-20, op-34, ft, box(0, X-h, fl+vh+mix(118, 114, 96), X))
    pd = mix(30, 60, 84, 38, 66, 86) if not HV else mix(30, 60, 91/HV[0], 38, 66, 93/HV[0]); pr = pd/SQ; di = X+mix(80, 60, 40)+pd
    jt = shift(flip([foot(0, X-DE, V, hh_, *hj)], V), 0, DE)[0]
    g('i', st, st, box(0, 0, V, X), dot(V/2, di, pr), w=(0, V)); g('dotlessi', st, st, box(0, 0, V, X))
    g('j', st, st, jt, dot(V/2, di, pr), w=(0, V))
    # g is q with a tail, and the tail is its bowl again, moved down by exactly the descender
    g('g', rd, st, *bR, tail(bw, s1, R, m+DE-mix(0, 6, 26), V, h*mix(1, 1, .90), rx=bw/2, nk=nk, yk=m-dn))
    g('y.ss03', st-10, st, *U, tail(uw, X, uw/2, DE-o+uw/2))
    # a: a quarter of the arch over a half-circle bowl
    aw = mix(412, 424, 456, 420, 440, 474); ra = mix(200, 206, 222, 204, 214, 230); O, I = el(aw-ra, X+o-ra, ra), inn(aw-ra, X+o-ra, ra-V, ra-h); t, u = ends(O, I, 1, aw-ra, X+o-ra)
    a1 = Path(aw-V, 0).l(aw, 0).b(O[0]).b(split(O[1], 0, t)).b(rev(split(I[1], 0, u))).b(rev(I[0]))
    # and an oval bowl that grows out of the stem and comes back to it, as the bowl of d does. Its outside is drawn, its inside follows at an even distance:
    # the weight of the bar at the stem swells to the weight of an upright at the left and thins again on the way back
    yt, hb_ = mix(312, 318, 346, 312, 322, 350), mix(19, 58, 75, 25, 67, 79); xs = aw-V; yl = yt*mix(.49, .485, .48); vl = V*mix(1, 1, .88); xi = vl+(xs-vl)*mix(.44, .43, .44); xb, xe = xi-(V-h)*.35, xs+V*mix(.9, .58, .60)
    p2 = quarter('vh', (0, yl), (xb, -o), .56, .56); p1 = rev(tuple((x_, yl+y_) for x_, y_ in turn90(xs+V*.5, yt-yl, hook(p2, 0))))          # both halves of the bowl are equally round where they meet at the left
    p3 = quarter('hv', (xb, -o), (xe, yl*1.04), .57, .55); p3 = split(p3, 0, upright(p3, xs+V*.4))
    hl = h*mix(1, 1, .92); yi = yl+(V-hb_)*.05; i1 = beside(p1, hb_, vl, (xs, yt-hb_), (vl, yi), (-1., 0.), (0., -1.)); i1 = (i1[0], (min(i1[1][0], xs-mix(.1, .2, .34)*(xs-vl)), i1[1][1]), (vl, max(i1[2][1], yi+mix(.2, .3, .50)*(yt-hb_-yi))), i1[3]); i2 = quarter('vh', (vl, yi), (xi, hl-o), .57, .57)          # both halves of the inside are round where they meet at the left
    a2 = Path().b(p1).b(p2).b(p3)
    a3 = Path().b(i1).b(i2).b(quarter('hv', (xi, hl-o), (xs, (hl-o)+(yt-hb_-hl+o)*mix(.56, .56, .60)), .56, .56)).l(xs, yt-hb_); a3.hole = True
    g(SWAP.get('a', 'a'), rd-2, st-4, a1, a2, a3)
    if ITAL: g('a', rd, st, *flip([staff(0, X, -1)], bw), *bR)                 # d without its ascender
    ro = m+o/2; rq_ = ro*fx; O = el(rq_, ro, rq_, ro)
    if not ITAL: g('a.ss02', rd, st, loop([O[0], O[1], O[2]]).l(2*rq_, 0), loop(inn(rq_, ro, rq_-V, ro-h), True))

    # ------------------------------------------------------------ s: two half-height circles and one falling spine
    def ess(w, T, v, ht, ru, sp, S, inset=0, ov=o, stop=(False, False), s=ln*.8, out=mix(1.21, 1.23, 1.10)):
        """out: how much wider than the closed side each open end is drawn. As two plain circles the ends stopped short on both sides, and the letter leaned back by 9 degrees"""
        tot = T+2*ov+ht; rl = tot/2-ru; yu, yl = T+ov-ru, -ov+rl; cx = w/2; l, ri = inset, w-v
        Ou, Iu = el(cx, yu, cx-l, ru), inn(cx, yu, cx-l-v, ru-ht, s*op_); Ol, Il = el(cx, yl, cx, rl), inn(cx, yl, cx-v, rl-ht, s*op_)
        Ou[0] = arc(cx, yu, (cx-l)*out, ru, 0); Ol[2] = arc(cx, yl, cx*out, rl, 2); wid = lambda c, e, x: tuple((e+(p_[0]-e)*(x-e)/(c[0][0]+c[3][0]-2*e), p_[1]) for p_ in c); Iu[0] = wid(Iu[0], Iu[1][0][0], cx+(cx-l)*out-v); Il[2] = wid(Il[2], Il[3][0][0], cx-cx*out+v)          # the insides go along, from the point they share
        t, u = ends(Ou, Iu, 0, wd=mix(.86, .86, 1)); t2, u2 = ends(Ol, Il, 2, wd=mix(.86, .86, 1)); yi, yj = Iu[2][0][1], Il[0][0][1]; dx, dy = ri-l, yu-yj
        sl = (2*dy-S)/(2*dx); tv = sp*(1+sl*sl)**.5; df = (tv-v*sl)*4/3; a, b = (S+df)/2, (S-df)/2
        p = Path() if stop[0] else Path().b(split(Ou[0], t, 1))
        p.b(Ou[1]).c(l, yu-a, ri, yj+b, ri, yj).b(rev(Il[3]))
        if not stop[1]: p.b(rev(split(Il[2], u2, 1))).b(split(Ol[2], t2, 1))
        p.b(Ol[3]).c(w, yl+a, l+v, yi-b, l+v, yi).b(rev(Iu[1]))
        return p if stop[0] else p.b(rev(split(Iu[0], u, 1)))
    g('s', op+3, op+1, ess(mix(350, 366, 404, 364, 394, 430), X, mix(20, 71, 129, 27, 82, 131), hs*mix(1, 1.05, 1.03)*up(1.1), mix(142, 147, 154), mix(21, 68, 118, 27, 83, 119)*up(1.08), mix(284, 294, 330), mix(11, 13, 14), s=ln*.45))

    # ------------------------------------------------------------ straight letters
    def vee(w, top, f, e, j, dp=0):
        """a falling stroke f and a rising stroke e, both measured level, that meet on a foot of width j.
        dp: how much deeper the white reaches than two even strokes would let it, so both thin out where they meet"""
        ft = j; l0 = (w-ft)/2; r0 = l0+ft; k = cross((f, top), (l0+f, 0), (w-e, top), (r0-e, 0))
        lx, rx = (lambda y: l0*(1-y/top)), (lambda y: r0+(w-r0)*y/top); q = (k[0]-lx(k[1]))/(rx(k[1])-lx(k[1])); y_ = k[1]-dp; k = (lx(y_)+q*(rx(y_)-lx(y_)), y_); return dict(l0=l0, r0=r0, k=k, p=Path(l0, 0).l(r0, 0, w, top, w-e, top, *k, f, top, 0, top))
    dv, tv = mix(0, 14, 56, 0, 14, 50), mix(1, 1, .97)
    vw, vf = mix(446, 470, 486, 460, 498, 516), mix(20, 78, 124, 28, 84, 128); g('v', dg, dg, vee(vw, X, d8*tv*mix(1, 1, .98), u8*tv*mix(1, 1.02, 1.08), vf, dv)['p'])
    def double(w, top, f, e, j, ap, dp=0):
        hw = (w+ap)/2; a = vee(hw, top, f, e, j, dp); dx = w-hw; m_ = cross((a['r0'], 0), (hw, top), (a['l0']+dx, 0), (dx, top)); m_ = (m_[0]+((dx+hw)/2-m_[0])*dp*.7/(top-m_[1]), m_[1]+dp*.7); k1 = a['k']
        return Path(a['l0'], 0).l(a['r0'], 0, *m_, a['l0']+dx, 0, a['r0']+dx, 0, w, top, w-e, top, k1[0]+dx, k1[1], dx+f, top, hw-e, top, *k1, f, top, 0, top)
    dw = mix(0, 16, 64, 0, 16, 58); g('w', dg+2, dg+2, double(mix(712, 752, 768, 742, 798, 814), X, d8*mix(1, .93, .87), u8*mix(1, 1, .96), mix(20, 70, 120, 28, 78, 122), mix(20, 70, 110, 28, 76, 112), dw))
    dy_ = mix(0, 8, 34); v = vee(vw, X, d8, u8, vf); sl = (vw-v['r0'])/X; gy_ = mix(0, 5, 14, 0, 6, 14); v['k'] = cross((d8, X), (v['l0']+d8-gy_*.6, 0), (vw-u8, X), (v['r0']-u8, 0)); v['k'] = (v['k'][0]+dy_*sl*.1, v['k'][1]-dy_); tr_, tl_ = v['r0']+DE*sl, v['r0']+DE*sl-u8
    g('y', dg, dg, Path(tl_, DE).l(tr_, DE, vw, X, vw-u8, X, *v['k'], d8, X, 0, X, *cross((0, X), (v['l0']+gy_, 0), (tl_, DE), (vw-u8, X))))
    def ex(w, top, f, e, i=0): return [leg(i, f, top, w-f, f, 0), leg(w-e-i, e, top, 0, e, 0)]
    g('x', dg+4, dg+4, *ex(mix(424, 452, 472, 440, 480, 508), X, d2, u2, mix(0, 10, 10)))
    foot_ = 10                                                            # the eye wants a base a little wider than the top
    def zed(w, top, ht, f):
        """two bars and a line from corner to corner, at 45 degrees in the Regular"""
        return Path(0, 0).l(w+foot_, 0, w+foot_, ht, f, ht, w, top-ht, w, top, 0, top, 0, top-ht, w-f, top-ht, 0, ht)
    g('z', op, op, zed(mix(400, 414, 444, 410, 428, 456), X, h, u1*(1.1 if HV else 1)))
    def kay(v, top, w, e, f):
        """an arm e that runs down to the stem and a leg f that leaves it at half height, both at 45 degrees"""
        xs, cx, q = v*.5, w-top/2/F, e*.2; xl = w-f/2-top/2/F
        return [Path(xs, top-(w-xs)*F).l(w, top, w-e, top, xs, top-(w-e-xs)*F), Path(w-f+foot_, 0).l(w+foot_, 0, cx-q/F+foot_/2, top/2+q+foot_/2*F, xl-q/F+foot_/2, top/2-f*F/2+q+foot_/2*F)]
    g('k', st, dg+14, box(0, 0, vh, A), *kay(vh, X, mix(410, 456, 522, 420, 472, 532), u1, d1))

    # ------------------------------------------------------------ capitals: the square
    sC, rC = st+4, rd+4; RC = H/2+o; M_ = H/2; Rc = RC*fx; Ow = 2*Rc
    g('O', rC, rC, *ring(Rc, M_, RC, VCo, hC, s=lc, rx=Rc))
    qi = RC*math.cos(math.radians(45)); ql = mix(130, 110, 14); qc = c1; qx = Rc*(1+2**-.5)+(M_-qi)/F-qc/2+mix(14, 14, 0)        # the tail of Q runs at 45 degrees and stands on the baseline, clear of the circle
    qh = M_-qi+hC+ql; g('Q', rC, rC, *ring(Rc, M_, RC, VCo, hC, s=lc, rx=Rc), leg(qx-qh/F, qc, qh, qx, qc, 0), w=(0, Ow+40))
    OC, IC = el(Rc, M_, Rc, RC), inn(Rc, M_, Rc-VCo, RC-hC, lc*op_)
    g('C', rC, op-14, ring_cut(Rc, M_, OC, list(IC), 0, 3, mix(1, 1, .8, 1, 1, .88)))
    g('E.ss01', rC, rC-6, *ee(RC, M_, VCo, hC, hc, lc, rx=Rc))
    IT = list(IC); t, u = ends(OC, IT, 0, Rc, M_); gy = M_-hC/2; gx = Rc+mix(0, 10, 10)
    # the bar's lower edge meets the inside; when the inside is widest above the bar, the cut falls on the quarter below
    under = IC[0][0][1] > gy; low = IC[0][0][1] > gy-50; yc = gy-(gy-IC[3][0][1])*.45; g3 = rev(split(IC[3], 0, level(IC[3], yc)) if low else IC[3]); g0 = rev((split(IC[3], level(IC[3], yc), level(IC[3], gy)) if under else bend(IC[3], level(IC[3], yc), IC[0], level(IC[0], gy))) if low else split(IC[0], 0, level(IC[0], gy)))
    g('G', rC, rC, Path().b(split(OC[0], t, 1)).b(OC[1]).b(OC[2]).b(OC[3]).l(Ow, gy+hC, gx, gy+hC, gx, gy).b(g0).b(g3).b(rev(IC[2])).b(rev(IT[1])).b(rev(split(IT[0], u, 1))))
    mv = mix(20, 80, 140, 28, 88, 142); Mw = mix(730, 736, 776, 730, 748, 790); mf = c1; me = min(U1, mv-4)
    M1 = [box(0, 0, mv, H), box(Mw-mv, 0, Mw, H), Path(0, H).l((Mw-mv+me)/2, H-(Mw-mv+me)/2*F, Mw-mv+me, H, Mw-mv, H, (Mw-mv+mf)/2, H-(Mw-mv-mf)/2*F, mf, H)]
    g('M', sC, sC, *M1); g('W.ss01', sC, sC, *spin(M1, Mw, H))
    g('Z', op+2, op+2, zed(mix(540, 552, 590, 540, 560, 596), H, hC, U1*(1.1 if HV else 1)))
    g('X', dg+4, dg+4, *ex(mix(580, 604, 640, 590, 624, 656), H, c2, U2, mix(0, 10, 10)))

    # ------------------------------------------------------------ capitals: half the square
    vb = mix(20, 80, 138, 28, 88, 140)
    def dee(w, y0, y1, v, ht):
        """half a circle on a stem; its inside leans and keeps its two square corners at the stem"""
        ld = lc*mix(1, .85, .62)          # beside a flat edge the inside leans less, so the low corner stays round
        ry = (y1-y0)/2; cy = (y0+y1)/2; O = el(w-ry, cy, ry); rx = min((w-v-VC-14)/(1+ld), (ry-v)*mix(1.0, 1.10, 1.2)); I = inn(w-v-rx, cy, rx, ry-ht, ld)
        q = Path(VC, y0+ht).b(I[3]).b(I[0]).l(VC, y1-ht); q.hole = True; return [Path(0, y0).b(O[3]).b(O[0]).l(0, y1), q]
    Pw, Pr = mix(430, 446, 484, 440, 468, 504), mix(208, 212, 224); RP = Pw*.52; yp = H-2*Pr; bowl = dee(Pw, yp, H, vb, hc)
    g('P', sC, op-8, box(0, 0, VC, H), *bowl)
    Rr = mix(508, 520, 560, 512, 540, 578); ry = yp+hc*.5; k_r = .781/F; ck = snap(c1*mix(1, 1, .94, 1, 1, .94)); cR = ck*.8975; xl = Rr-cR-k_r*yp
    if HV and 0 < xl-VC < 26: Rr -= xl-VC; xl = VC          # beside the wide stem no sliver of a flat stays: the leg starts from the corner
    # the leg falls at 52 degrees in every weight and is as thick as the strokes at 45 degrees in K, Q and M
    g('R', sC, dg-6, box(0, 0, VC, H), *bowl, leg(xl-k_r*hc*.5, cR, ry, Rr-cR, cR, 0))
    r1 = mix(182, 190, 200); r2 = (H+hc)/2-r1; g('B', sC, rC-8, *dee(mix(420, 434, 474, 426, 454, 490), H-2*r1, H, vb, hc), *dee(mix(444, 460, 500, 450, 482, 516), 0, 2*r2, vb, hc))
    g('S', op+8, op+6, ess(mix(440, 456, 500, 446, 484, 520), H, mix(20, 82, 143, 28, 91, 143), mix(19, 63, 85, 26, 74, 88)*mix(1, 1.04, 1.03)*up(1.1), mix(180, 190, 197), mix(22, 70, 124, 28, 86, 126)*up(1.13), mix(358, 368, 405), mix(15, 17, 19), out=mix(1.23, 1.24, 1.14)))
    Dw = mix(530, 546, 572, 530, 566, 592); g('D', sC, rC, *dee(Dw, 0, H, VCo, hC))
    way = M_-hc/2+10; wE, wH = M_-hE/2+10, M_-hH/2+10; Lw = mix(384, 392, 420, 392, 416, 440)
    g('F', sC, op-14, box(0, 0, VC, H), box(VC*.5, H-hC, Lw, H), box(VC*.5, wE, Lw-40, wE+hE)); g('L', sC, op-16, box(0, 0, VC, H), box(VC*.5, 0, Lw, hC))
    g('E', sC, op, box(0, 0, VC, H), box(VC*.5, 0, Lw+30, hC), box(VC*.5, H-hC, Lw+20, H), box(VC*.5, wE, Lw-10, wE+hE))
    Hw = mix(520, 540, 580, 524, 560, 602); g('H', sC, sC, box(0, 0, VC, H), box(Hw-VC, 0, Hw, H), box(VC*.5, wH, Hw-VC*.5, wH+hH))
    g('I', sC, sC, box(0, 0, VC, H)); rj = mix(178, 190, 210, 178, 196, 215); g('J', op-10, sC-4, *shift([tail(2*rj, H, rj, rj-o, VC, hC)], 0))
    g('K', sC, dg-6, box(0, 0, VC, H), *kay(VC, H, mix(510, 560, 620, 520, 582, 636), U1, ck))
    Nw = mix(556, 588, 632, 556, 606, 650); nf = snap(c2*mix(1, .88, .90)); nf = mv if HV and abs(nf-mv) < 16 else nf; nd = mix(0, 4, 12); g('N', sC, sC, box(0, 0, mv, H), box(Nw-mv, 0, Nw, H), leg(nd, nf-nd, H, Nw-nf, nf-nd, 0))          # three strokes in a narrow letter: the falling one gives way
    Tw = mix(500, 508, 552, 510, 528, 564); g('T', op-10, op-10, box(Tw/2-VC/2, 0, Tw/2+VC/2, H), box(0, H-hC, Tw, H))
    ru = Hw/2; O, I = el(ru, ru-o, ru), inn(ru, ru-o, ru-VC, ru-hC, lc*.6); g('U', sC-4, sC-4, Path(0, H).b(O[2]).b(O[3]).l(Hw, H, Hw-VC, H).b(rev(I[3])).b(rev(I[2])).l(VC, H))
    Af = mix(20, 88, 156, 28, 96, 160); Aw = mix(590, 618, 660, 600, 640, 676); dA = mix(0, 14, 56); va = vee(Aw, H, c8, U8, Af, dA); by_ = mix(160, 152, 124)
    g('V', dg+5, dg+5, va['p']); g('A', dg+5, dg+5, *spin([va['p']], Aw, H), box((by_+hE)*(Aw-va['r0'])/H+U8*mix(.25, .5, .5), by_, Aw-(by_+hE)*va['l0']/H-c8*.5, by_+hE))
    g('W', dg, dg, double(mix(930, 950, 1000, 940, 980, 1020), H, c8*mix(1, 1, .95), U8*mix(1, 1, .95), mix(20, 80, 140), mix(20, 80, 130), mix(0, 18, 76)))
    Yw = mix(560, 586, 630, 570, 610, 644); yl_ = Yw/2-VC/2; yv = H-yl_*F; g('Y', dg, dg, Path(yl_, 0).l(yl_+VC, 0, yl_+VC, yv, Yw, H, Yw-U1, H, (Yw-U1+c1)/2, H-(Yw-U1-c1)/2*F, c1, H, 0, H, yl_, yv))

    # ------------------------------------------------------------ figures
    vN, hN, hn = mix(20, 76, 142, 27, 86, 146), mix(19, 68, 109, 26, 77, 112), mix(19, 61, 90, 26, 72, 93)*up(1.06)
    r0 = mix(212, 220, 240, 216, 234, 248); O, P, I, Q = el(r0, H+o-r0, r0), el(r0, r0-o, r0), inn(r0, H+o-r0, r0-vN, r0-hN), inn(r0, r0-o, r0-vN, r0-hN)
    g('zero', rd, rd, loop([O[0], O[1], P[2], P[3]]).l(2*r0, H+o-r0), loop([I[0], I[1], Q[2], Q[3]], True).l(*I[0][0]))
    f1 = mix(146, 156, 150, 160, 190, 184); q = snap(u1/2*mix(1, 1.15, 1.1)); g('one', op+6, st-10, Path(f1, 0).l(f1+vN, 0, f1+vN, H, f1, H, 0, H-f1*F, q/F, H-f1*F-q, f1, H-2*q))
    r2 = mix(204, 212, 226, 206, 220, 232); y2 = H+o-r2; l2_ = ln*mix(.8, .3, .2)          # an open figure: its inside leans less, so the diagonal keeps its weight
    O, I = el(0, 0, r2), inn(0, 0, r2-vN, r2-hN, l2_)
    to = slope45(O[3], 1/F); (px, py), _ = at(O[3], to); py += y2; ri_ = slope45(I[3], 1/F); (ix_, iy), _ = at(I[3], ri_); iy += y2        # the arc turns into the diagonal where it runs at 45
    x2 = r2+mix(0, 2, 6); e2 = iy/F-ix_; xb = x2-e2                                                  # the inner line meets the foot at x = 0
    x2 = e2-0; x2 = max(x2, 0); O, I = el(x2, y2, r2), inn(x2, y2, r2-vN, r2-hN, l2_); t, u = ends(O, I, 1, x2, y2)
    hz_ = hN*mix(1, 1.16, 1.14)                                         # an open figure stands on a heavier foot
    RUN = (1.3, 1.5)
    def run(c, m, k=.62):
        """the last quarter of the round opens slowly into the 45 degree line, so no bend shows where the straight begins.
        c: the quarter that ends upright at the right; m: how far down the line the curve reaches, in lengths of its upright part"""
        a_, b_, p_, e_ = c; t_ = slope45(c, 1/F); (qx, qy), _ = at(c, t_); ex, ey = e_; cy = qy+(ex-qx)*F; d = ey-cy; l = m*d/(1+F**2)**.5
        dx, dy = ex-l, cy-l*F; hx, hy = ex-l*(1-k), cy-l*F*(1-k)
        bend = abs(b_[0]-ex)/(ey-p_[1])**2; u_ = min(.95, (abs(hx-ex)/bend)**.5/d)          # starts as round as the quarter above ends
        return ((dx, dy), (hx, hy), (ex, ey-u_*d), e_)
    g('two', op+4, op+6, Path(0, 0).l(x2+r2-10, 0, x2+r2-10, hz_, x2+px-(py-hz_)/F, hz_).b(run(O[3], RUN[0])).b(O[0]).b(split(O[1], 0, t)).b(rev(split(I[1], 0, u))).b(rev(I[0])).b(rev(run(I[3], RUN[1]))).l(0, 0))
    tot = H+2*o+hn; r1 = mix(184, 194, 204); r2 = tot/2-r1; mb = -o+2*r2-hn; xw = mix(1, 1.02, 1.1, 1, 1.07, 1.13); c3 = r2*xw-mix(22, 20, 14); mx = c3-mix(70, 70, 66)
    O, I = el(c3, H+o-r1, r1*xw, r1), inn(c3, H+o-r1, r1*xw-vN*.95, r1-hn, ln*op_); t, u = ends(O, I, 1)
    t3 = Path(mx, mb).b(O[3]).b(O[0]).b(split(O[1], 0, t)).b(rev(split(I[1], 0, u))).b(rev(I[0])).b(rev(I[3])).l(mx, mb+hn)
    O, I = el(c3, -o+r2, r2*xw, r2), inn(c3, -o+r2, r2*xw-vN, r2-hn, ln*op_); t, u = ends(O, I, 2)
    b3 = Path().b(split(O[2], t, 1)).b(O[3]).b(O[0]).l(mx+30, mb+hn, mx+30, mb).b(rev(I[0])).b(rev(I[3])).b(rev(split(I[2], u, 1)))
    g('three', op, rd-4, t3, b3)
    y4 = mix(150, 146, 134); yB = y4+hN; f4 = snap(U2*1.04); x4 = mix(390, 364, 338, 392, 372, 346)                                 # regular: 12 squares up, 8.5 across
    hole = Path(f4, yB).l(x4, yB, x4, yB+(x4-f4)*(H-yB)/x4+mix(0, 8, 18)); hole.hole = True
    g('four', op-12, op-12, Path(x4, 0).l(x4+vN, 0, x4+vN, H, x4, H, 0, yB, 0, y4, x4, y4), hole, box(x4+vN*.5, y4, x4+vN+mix(80, 70, 50), yB))
    r5 = mix(212, 220, 236, 214, 230, 242); y5 = r5-o; x5 = r5-10; s5 = mix(30, 20, 10); v5 = mix(20, 70, 115); O, I = el(x5, y5, r5), inn(x5, y5, r5-vN, r5-hN, ln*op_); t, u = ends(O, I, 2, x5, y5)
    y5t = 2*r5-o; g('five', op, rd-2, Path().b(split(O[2], t, 1)).b(O[3]).b(O[0]).l(s5+v5*.5, y5t, s5+v5*.5, y5t-hN).b(rev(I[0])).b(rev(I[3])).b(rev(split(I[2], u, 1))), box(s5, y5t-hN, s5+v5, H), box(s5+v5*.5, H-hN, x5+r5-mix(40, 40, 36), H))
    r6 = mix(212, 222, 240, 214, 234, 248); y6 = r6-o; O = el(r6, y6, r6); RF = R2*F; t = root(lambda t: at(O[1], t)[1][1]-RF*at(O[1], t)[1][0]); (ax_, ay_), _ = at(O[1], t); Dn = th(2, 1)*mix(1, 1.06, 1.1)*(1+F)/2; n_ = 3**.5
    ox, oy = Dn*R2/n_/F, -Dn/n_; tx = lambda x, y: x+(H-y)/RF
    bx, by = ax_+ox, ay_+oy; tc = root(lambda t: (at(O[1], t)[0][0]-bx)*RF-(at(O[1], t)[0][1]-by)); tc = max(tc, .016); assert tc < t, ('six', W)          # where the leg's inner edge comes out of the bowl; in Black it narrows a little into the join
    six = [Path().b(split(O[1], t, 1)).b(O[2]).b(O[3]).b(O[0]).b(split(O[1], 0, tc)).l(tx(bx, by), H, tx(ax_, ay_), H), ring(r6, y6, r6, vN, hN)[1]]
    g('six', rd, rd-6, *six); g('nine', rd-6, rd, *spin(six, 2*r6, H))
    w7 = mix(410, 424, 466, 412, 444, 478); f7 = U8; g('seven', op+(4-6*T), op-(4+4*T), Path(w7-230-f7, 0).l(w7-230, 0, w7, H-hN, w7, H, 0, H, 0, H-hN, w7-f7, H-hN))
    xw = mix(1, 1.02, 1.12, 1, 1.08, 1.15)
    def oval(cx, cy, rx, ry, v, ht, dw=0): return [loop(el(cx, cy, rx, ry)), loop(inn(cx, cy+dw, rx-v, ry-ht), True)]          # dw: the inside moves away from the waist, which carries both rings
    wst = mix(0, 0, 5)*up(1.5); g('eight', rd, rd, *oval(r2*xw, -o+r2, r2*xw, r2, vN, hn, -wst), *oval(r2*xw, H+o-r1, r1*xw, r1, vN*.96, hn, wst))

    # ------------------------------------------------------------ punctuation, from one 45 degree stroke and the dot
    tk, th_, tx_ = mix(24, 78, 134, 32, 90, 138), mix(150, 178, 206, 156, 186, 208), mix(54, 58, 62, 50, 54, 58)
    def tick(top, s=1):
        """comma and quote: one short leaning stroke, as heavy as a stem, with level ends"""
        q = leg(tx_, tk, top, 0, tk, top-th_); return q if s > 0 else flip([q], tk+tx_)[0]
    low = pd-10; lo_ = dot(pd, low, pr); hi = dot(pd, X-pd+10, pr); com = tick(snap(low+pd*.86))
    g('period', op+4, op+4, lo_); g('comma', op-2, op+4, com)
    g('colon', op+10, op+10, lo_, hi); g('semicolon', op+4, op+10, *shift([com], pd-tx_-tk/2), hi)
    g('exclam', op+14, op+14, lo_, box(pd-VC*.5, mix(180, 200, 250), pd+VC*.5, H))
    rq = mix(176, 184, 202, 178, 192, 206); yq = H+o-rq; O, I = el(0, yq, rq), inn(0, yq, rq-vN, rq-hN, ln*op_); t, u = ends(O, I, 1, 0, yq); qb = mix(180, 200, 250)
    ques = [Path(-vN/2, yq-rq).b(O[3]).b(O[0]).b(split(O[1], 0, t)).b(rev(split(I[1], 0, u))).b(rev(I[0])).b(rev(I[3])).l(-vN/2, yq-rq+hN), box(-vN/2, qb, vN/2, yq-rq+hN)]
    g('question', op-6, op-2, *ques, *shift([lo_], -pd))
    qv = mix(20, 60, 100); qg = qv+mix(70, 60, 40); q_ = lambda x: box(x, H-mix(180, 180, 200), x+qv, H+20)
    g('quotesingle', op+16, op+16, q_(0)); g('quotedbl', op+16, op+16, q_(0), q_(qg))
    up_, dn_ = tick(H+20), tick(H+20, -1); gp = tk+mix(56, 50, 52, 64, 60, 58)+(8 if HV else 0)
    g('quoteright', op+8, op+8, up_); g('quotedblright', op+8, op+8, up_, *shift([up_], gp)); g('quoteleft', op+8, op+8, dn_); g('quotedblleft', op+8, op+8, dn_, *shift([dn_], gp))
    hw_ = mix(20, 50, 80); hy = lambda w: box(0, m-hw_/2-20, w, m+hw_/2-20)
    g('hyphen', op+10, op+10, hy(mix(250, 256, 280, 260, 280, 296))); g('endash', op, op, hy(500)); g('emdash', op, op, hy(900))
    g('slash', dg, dg, leg(290, vh*.86, A+20, 0, vh*.86, -80))
    a_, pw = mix(20, 65, 110), mix(190, 200, 230); p0, p1 = -140, A+30; ym = (p0+p1)/2; hh = (p1-p0)/2
    def bow(x, d):
        Rb = (hh*hh+d*d)/(2*d); a = math.asin(hh/Rb); L = 4/3*math.tan(a/4)*Rb
        return ((x, ym), (x, ym+L), (x+d-L*math.sin(a), p1-L*math.cos(a)), (x+d, p1))
    mir = lambda c: tuple((x, 2*ym-y) for x, y in c); pe = mix(20, 50, 80); A1, A2 = bow(0, pw-pe), bow(a_, pw-a_)
    par = Path().b(rev(A1)).b(mir(A1)).b(rev(mir(A2))).b(A2)
    g('parenleft', op+8, op-10, par); g('parenright', op-10, op+8, *flip([par], pw))
    pL, pc = mix(440, 440, 460), H/2-20; hp, vp_ = mix(20, 60, 90), mix(20, 60, 100)                # signs carry a little more level weight
    g('plus', op+8, op+8, box(0, pc-hp/2, pL, pc+hp/2), box(pL/2-vp_/2, pc-pL/2, pL/2+vp_/2, pc+pL/2))
    sp_ = 268 if T else 228; ADV.setdefault('space', sp_); G['space'] = dict(p=[], w=sp_)
    G['_'] = {k: v for k, v in locals().items() if k not in ('G', 'W')}
    return G
