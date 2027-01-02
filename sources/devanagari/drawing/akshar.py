"""Vikarna for Hindi: every letter as the path of a hand, in hundredths of the height. The line is 0, the top of the headline 100.
One circle makes the round letters; the pen (kalam.py) is thick where a stroke falls and thin where it rises, as in the English.

The paths below define Vikarna’s Devanagari letterforms. The design team used Poppins as a visual reference.
Poppins reference credit: Copyright 2020 The Poppins Project Authors (https://github.com/itfoundry/Poppins),
under the SIL Open Font License 1.1."""
import math
from hand import places, soft
from outline import at as along
from joined import meet
DEEP = ('da_va', 'da_dha', 'da_ba', 'da_gha', 'da_bha', 'da_ga')          # da with a letter at its lower left: the leg is the third stroke
R2 = 2**.5
NINE = [.1, .97]          # how far inside the ring the tail of the nine starts, and how much lighter it is than the ring
NECK = [10.4, 10.1, 7, 9, 75.8, 71.6]          # ttha: how far the upright stands to the right of the middle of the ring, how steeply the stroke falls from its foot, where its top edge sits
BOWL_L, BOWL_R, BOWL_U = (.56, .545), (.56, .535), (.62, .6)          # gha, dha: the turns of the lower bowl (left, right, upper left) as shares of a quarter: true curves, as in va
BOWL_T = (.75, .5)          # how much thick and thin that bowl has, as a share of the pen's own
HALF_L, HALF_R, HALF_U = (.55, .53), (.57, .58), (.60, .58)          # the same in their half forms
TT = [9, 76.8, 15]          # tta: how steeply the stroke falls from the foot of the upright, where its top edge sits in the light weights, how much of the upright shows under the headline
DD = [5, 8, 77.6, 14, 13, 11.5, 21.7, 38]          # dda: fall of the arm, fall of the middle stroke, top edge in the light weights, how much upright shows, height and width of the small turn, width of the big round, how steeply the tail ends
def behind(x, y, A, B, k, cx, cy, rx, ry, thn, left, m=.5):
    """the corner between an upright at x and a level stroke at y, behind a round stroke that runs from one into the other: a triangle whose long side lies under that round stroke. Nothing white stays in the corner, and no edge looks out
    A, B, k: the quarter round and its handles about (cx, cy); rx, ry, thn: half the pen and its share; left: the left edge of the upright"""
    C = [(cx+A, cy), (cx+A, cy+k*B), (cx+k*A, cy+B), (cx, cy+B)]; Q = []
    for i in range(401):
        t = i/400; u = 1-t; p, d = ([w0*C[0][j]+w1*C[1][j]+w2*C[2][j]+w3*C[3][j] for j in (0, 1)] for w0, w1, w2, w3 in ((u**3, 3*u*u*t, 3*u*t*t, t**3), (-3*u*u, 3*u*u-6*u*t, 6*u*t-3*t*t, 3*t*t)))
        n = d[1]*rx, -d[0]*ry; l = math.hypot(*n); Q.append((p[0]+thn*rx*n[0]/l, p[1]+thn*ry*n[1]/l))
    x1 = next(q[0] for q in Q if q[1] >= y-ry); y2 = next(q[1] for q in Q if q[0] <= left); gx, gy = x1-left, y-ry-y2          # where its outer edge meets the lower edge of the level stroke and the left edge of the upright
    if gx > -.2 or gy < .2: dx, dy = 1., 1.          # a heavy round stroke covers the corner by itself: the triangle hides inside
    else: dx, dy = -gx, gy
    l = math.hypot(dx, dy); f = lambda px: (y-ry)-(px-x1)*dy/dx-m*l/dx; X, Y = x1-((y-(y-ry))+m*l/dx)*dx/dy, f(x)
    if x-X < 1: X, Y = x-1, y-1          # in heavy weights the corner is covered already: the triangle keeps a smallest size inside the upright and never turns inside out between two weights
    return 'tri', X, y, x, Y
def write(v, h, hd, vs, D, hv, lean, leg, top, bot, t, fx=1):
    """v, h: weight of upright and of level strokes; hd: of the headline; vs: of the main uprights (dense letters are lighter inside, their upright is not); D: how much room heavy weights add; hv: 0 up to Regular, 1 from Bold on; t: 1 in the reading cut; fx: how much wider the heavy weights stand (the pen and its cut keep their true shape)"""
    G = {}; r, rs = v/2, vs/2; hi = 100-h/2; U = top-h/2; F = bot+h/2; N = lambda a, b: a+(b-a)*D/11.45; R = r+N(28.2, 28.4); cx = R; cy = (U+F)/2; rx = R-r; ry = (U-F)/2; bk = max(0, D-6)/3.5; Y = lambda y: bot+(y-11)*(top-bot)/71.8
    P = lambda d, a='sq', b='sq', l=None, k=1: ('pen', d, a, b, l, k); S = lambda x, y0=0, y1=99: ('box', x-rs, y0, x+rs, y1); s_ = lambda x, y0=0, y1=99: ('box', x-r, y0, x+r, y1); L_ = lambda x0, y, x1, k=1: ('box', x0, y-h/2*k, x1, y+h/2*k)
    lt = max(0, 10.5-v)*.6; gd = 4.7+.44*v                                                       # the dot, half its width
    def g(n, w, *q, l=8.5, rr=12, head=(None, None), top=None, bot=None, x0=0): G[n] = dict(w=w, q=list(q), l=l, r=rr, head=head, top=top, bot=bot, x0=x0)
    def half(n, *q, of=None, end=1, headline=True, x0=0):          # the last stroke is the arm; end: whether its end or its start reaches the next letter
        o = G[of or n.split('.')[0]]; G[n] = dict(q=list(q), l=o['l'], head=o['head'], arm=end, headline=headline)
    def bare(n, w, *q, headline=True): o = G[n.split('.')[0]]; G[n] = dict(q=list(q), l=o['l'], head=o['head'], arm=None, headline=headline, w=w)
    # ---- the parts
    ic = max(4, 5.6-.43*D); cc = max(10.2, r+ic); yq = Y(46+.55*D); sp = 1.6*max(0, h-8.71)/2          # the turn from a bowl into its arm: round inside in every weight (these strokes take the lean the pen finds by itself, calm in the small turn); the arm of a cup rises with the weight, so the cup stays round
    def tailx(x, y, xe, ye, yb):                  # where the tail crosses a height: the stroke it grows from ends exactly there, in every weight
        lo_, hi_ = 0., 1.
        for _ in range(44):
            t = (lo_+hi_)/2; lo_, hi_ = (t, hi_) if y*(1-t)**3+3*(y+.27*(ye-y))*t*(1-t)**2+3*(y+.62*(ye-y))*t*t*(1-t)+ye*t**3 > yb else (lo_, t)
        return x*(1-t)**3+3*(x+.27*(xe-x))*t*(1-t)**2+3*(x+.6*(xe-x))*t*t*(1-t)+xe*t**3
    foot = lambda y, o=1: y-(3 if o == 1 else 4.5)+.8*min(h/2, 3 if o == 1 else 4.5)          # where a short upright ends in the hook of ma: inside the hook in every weight
    def nk(x, c=12.4): c = max(c, r+4.6); return f'M {x} 99 L {x} {U+c} A {x-c} {U+c} {c} {c} 0 -90 L '            # an upright that turns left into the shoulder
    # ---- how the hand writes the hanging letters: a straight upright from the headline (the danda), then the stroke leaves its foot to the left
    rad = math.radians; th = lambda al: h+(v-h)*math.sin(rad(al))**2; ys_ = lambda yt, al, th=th: yt+v*math.tan(rad(al))-th(al)/2/math.cos(rad(al))          # where the stroke starts at the right edge of the upright, so that its top edge meets the left edge of the upright at yt
    danda = lambda x, ys, al=0: s_(x, ys-r*math.tan(rad(al)))
    ln = lambda x0, y0, x1, y1: f'C {x0+(x1-x0)/3} {y0+(y1-y0)/3} {x0+(x1-x0)*2/3} {y0+(y1-y0)*2/3} {x1} {y1} '          # a straight piece that slants: written as a curve, so the pen fits its true edges where it runs into a round
    def hang(xs, ys, al, cx_, rx_, yb):          # from the foot of the upright the stroke falls to the left at al degrees and swings into a bowl rx_ wide that stands on yb
        t = math.tan(rad(al)); lo_, hi_ = 4., 70.
        for _ in range(50):
            ry_ = (lo_+hi_)/2; be = math.atan(rx_/ry_*t); lo_, hi_ = (lo_, ry_) if yb+ry_*(1+math.cos(be))+(xs+r-cx_+rx_*math.sin(be))*t > ys else (ry_, hi_)
        be = math.atan(rx_/ry_*t); return f'M {xs+r} {ys} '+ln(xs+r, ys, cx_-rx_*math.sin(be), yb+ry_*(1+math.cos(be)))+f'A {cx_} {yb+ry_} {rx_} {ry_} {90+math.degrees(be)} ', yb+ry_, ry_
    def ringed(cx_, rx_, xs, yt, yb, y1=99, l=None):          # ttha: the upright stands right of the middle; from its foot the stroke falls to the left over a shoulder, as in tta, and goes round until it meets itself. yt: the top edge of the stroke at the upright, yb: the lowest point of the ring, y1: the top of the upright
        al = N(NECK[2], NECK[3]); q, cy_, ry_ = hang(xs, ys_(yt, al), al, cx_, rx_, yb); be = math.degrees(math.atan(rx_/ry_*math.tan(rad(al))))
        return s_(xs, cy_+ry_*math.sqrt(1-((xs-cx_)/rx_)**2)-.1*h, y1), P(q+f'{450+max(be, 7.6)}', 90, None, l)
    SP = 17
    def spine(x1, y1, a1, b1, u, x2, y2, a2, b2, w, f=.36):          # from one turn into the opposite one in a single S
        u, w = rad(u), rad(w); p, q_ = (x1+a1*math.cos(u), y1+b1*math.sin(u)), (x2+a2*math.cos(w), y2+b2*math.sin(w)); t, t2 = (-a1*math.sin(u), b1*math.cos(u)), (a2*math.sin(w), -b2*math.cos(w)); L = f*math.dist(p, q_); n, n2 = L/math.hypot(*t), L/math.hypot(*t2)
        return f'C {p[0]+t[0]*n} {p[1]+t[1]*n} {q_[0]-t2[0]*n2} {q_[1]-t2[1]*n2} {q_[0]} {q_[1]} '
    def ess(xs, ys, x1, a1, b1, x2, a2, yb, al1, al2, xe, ye, ps):          # dda: a small turn to the left, the stroke falls to the right at al2 degrees, swings round a big bowl and runs out to the left in a tail that ends at (xe, ye), rising at ps degrees
        t1, t2 = math.tan(rad(al1)), math.tan(rad(al2)); b_ = math.atan(a1/b1*t1); T1x = x1-a1*math.sin(b_); T1y = ys-(xs+r-T1x)*t1; y1 = T1y-b1*math.cos(b_)
        ga = math.atan(a1/b1*t2); Q1x, Q1y = x1-a1*math.sin(ga), y1-b1*math.cos(ga); lo_, hi_ = 4., 60.
        for _ in range(50):
            b2 = (lo_+hi_)/2; de = math.atan(a2/b2*t2); Q2x, Q2y = x2+a2*math.sin(de), yb+b2*(1+math.cos(de)); lo_, hi_ = (lo_, b2) if Q2y > Q1y-(Q2x-Q1x)*t2 else (b2, hi_)
        ye = yb+ye*b2; k2 = .33*math.hypot(x2-xe, ye-yb); ex, ey = xe+k2*math.cos(rad(ps)), ye-k2*math.sin(rad(ps)); d1 = math.sqrt(max(1, 2/3*(ey-yb)/(b2/a2**2)))
        return f'M {xs+r} {ys} '+ln(xs+r, ys, T1x, T1y)+f'A {x1} {y1} {a1} {b1} {90+math.degrees(b_)} {270-math.degrees(ga)-(17+14*max(0, D-4)/7.45)} '+spine(x1, y1, a1, b1, 270-math.degrees(ga)-(17+14*max(0, D-4)/7.45), x2, yb+b2, a2, b2, 90-math.degrees(de)-(17+14*max(0, D-4)/7.45))+f'A {x2} {yb+b2} {a2} {b2} {90-math.degrees(de)-(17+14*max(0, D-4)/7.45)} -90 C {x2-d1} {yb} {ex} {ey} {xe} {ye}', (Q1y+Q2y)/2, b2
    AL = DD[0]; ysd = ys_(N(75.2, 73.2), AL)
    def hung(X, x2, a, yy, rest, b='sq', l=None, k=1, al=None, ys=None):          # a letter that hangs: its upright, and the stroke that leaves the foot into a turn a wide that stands on yy
        al = AL if al is None else al; ys = ysd if ys is None else ys; return danda(X, ys, al), P(hang(X, ys, al, x2, a, yy)[0]+rest, 90, b, l, k)
          # the level arm of dda, ha, i, jha: it falls a little as it leaves the upright
    o = (lambda d=56: (lambda a, A: (A+(v-h)/2*-math.cos(2*a)+min(leg, 1)*A*.32*math.sin(2*a))/2/math.sin(math.radians(45+d))/R2)(math.radians(d), (v+h)/2))(); sm = .93; tip = -h/2+o*sm
    def legs(y, xe, x1=9): x, z = x1+tip/fx, y+tip; return P(f'M {x} {z} C {x+.16*xe} {z-.34*y} {xe-.42*xe} {.40*y} {xe} 4.2', ('lock', y), 45, leg, sm)
    bend = lambda x, y, x1: P(f'M {x} 99 C {x+2} 93 {x+2.8} {y+34} {x+2.8} {y+26.5} C {x+2.8} {y+10} {x-5.5} {y} {x-18} {y} L {x1} {y}', 0, 45, 0)
    def drop(y, x1, xe, ye=-2.6): x, z = x1+tip/fx, y+tip; A, B = xe-x, ye-z; return P(f'M {x} {z} C {x+.24*A} {z+.36*B} {x+.60*A} {z+.76*B} {xe} {ye}', ('lock', y), 45, leg, sm)
    tail = lambda x, y, xe, ye: P(f'M {x} {y} C {x+.27*(xe-x)} {y+.27*(ye-y)} {x+.6*(xe-x)} {y+.62*(ye-y)} {xe} {ye}', 45, 45, leg, .97)
    HE = N(12, 9)          # how far past the upright the bowl of da and ksha goes on turning
    def hook(cx, x, y, b, xe, ye):          # as the hand writes it: the bowl, level at (cx, y), rises in a round to x; the tail falls out of that rise to (xe, ye), so its outer side is one line
        Z = y+b; dx, L = xe-x, Z-ye; return f'A {cx} {Z} {x-cx} {b} 270 {360+max(7.3, HE*min(1, max(0, b-10)/9))}', (x, Z), P(f'M {x} {Z-1.2} C {x} {Z-.40*L} {x+.42*dx} {ye+.36*L} {xe} {ye}', math.degrees(math.atan(1.9/r)), 45, leg, 1)          # its start is cut so that the corner on the inside stays under the bowl
    def curl(cx, y, a, b, xe, ye, e, le=.2, be=47):          # i, jha, jnya: the bowl runs on, level at (cx, y), and opens into its left end in one calm curve, as wide and as high as an oval e degrees round; the tail falls out of that curve to (xe, ye): one line on the outside. le: the lean of the bowl, the tail takes the same or its start would show inside; be: how steeply the end stands, as steep as the tail that starts there
        q = math.radians(e); X1, Z1 = cx+a*math.cos(q), y+b+b*math.sin(q); W, H_ = cx-X1, Z1-y; be = rad(be); m = W-H_/math.tan(be); c = ((cx, y), (cx-.62*m, y), (X1+.62*(W-m), Z1-.62*H_), (X1, Z1)); t = 1.
        X, Z = (sum(w_*z[i] for w_, z in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), c)) for i in (0, 1)); u, w = (-sum(w_*(c[j+1][i]-c[j][i]) for j, w_ in enumerate(((1-t)**2, 2*t*(1-t), t*t))) for i in (0, 1)); n = math.hypot(u, w); A, B = xe-X, ye-Z; l = .30*math.hypot(A, B)
        return f'L {cx} {y} C {c[1][0]} {y} {c[2][0]} {c[2][1]} {X1} {Z1}', P(f'M {X} {Z} C {X+l*u/n} {Z+l*w/n} {xe-.36*A} {ye-.33*B} {xe} {ye}', 'sq', 45, le*lean, 1)
    ring = lambda x, y, a, b, k=1: P(f'A {x} {y} {a} {b} 0 360', None, None, None, k)
    side = lambda x1, x, y: P(f'M {x1} {y} L {x+9} {y} C {x} {y} {x-7} {y-4} {x-8} {y-14.5}', 90, 'sq', -.5)            # na, ma, bha: the level stroke hooks down at its left end
    rN, rY = Y(55), Y(57); reach = 10.4+.4*v; RB = 5; short = 8.5+.3*v                       # the rows on which half letters hand over: the point of ra, sa, na, sha; the point of ya and tha
    def hand(x, y, c=None): c = c or cc; return f'L {x} {y-c} A {x+c} {y-c} {c} {c} 180 90 L {x+r+reach+(c-9)} {y}'      # a bowl that turns softly to the right and runs into the next letter
    def arc_(cx_, yb, x, y):          # the arc of a half letter: it leaves the lowest point of the bowl level and arrives at xe rising at about 54 degrees, without a second turn
        xe = x+r+reach+(cc-9)-RB; W = xe-cx_; H = min(y-yb, N(.6, .43)*W); g_ = max(math.tan(rad(N(54, 43))), 2.2*H/W); ps = 2*math.atan(math.sqrt(1-2*H/W/g_)); return xe, W/math.sin(ps), H/(1-math.cos(ps)), math.degrees(ps)
    def rise(cx_, yb, x, y): xe, a, b, ps = arc_(cx_, yb, x, y); return f'A {cx_} {yb+b} {a} {b} 270 {270+ps}'
    def on_(cx_, yb, x, y, k): xe, a, b, ps = arc_(cx_, yb, x, y); return cx_+a*math.sin(rad(ps*k)), yb+b*(1-math.cos(rad(ps*k)))
    def glide(x, y, a, b, xe, ye, e=36):
        """from the top of a round (its half width a, half height b) down to the next letter in one curve that opens more and more, without a straight at its end"""
        q = math.radians(e); t = (a*math.sin(q), -b*math.cos(q)); n = math.hypot(*t); t = (t[0]/n, t[1]/n); best = None
        for i in range(8, 90):
            k2 = i/100*math.hypot(xe-x, ye-y); X, Z = xe-t[0]*k2, ye-t[1]*k2
            if Z >= y-.05: break
            k1 = math.sqrt(2/3*(y-Z)*a*a/b); c1 = 2/3*(t[0]*(Z-y)-t[1]*(X-x-k1))/k2**2*-1
            if X < x+k1*.9: continue
            z = abs(c1-.3*b/a**2)
            if best is None or z < best[0]: best = (z, k1, X, Z)
        _, k1, X, Z = best; return f'C {x+k1} {y} {X} {Z} {xe} {ye}'
    def over(x, c, a, b, row, y0, st=None, e=36, t=None): q = math.radians(e); X, Z = x+a+a*math.cos(q), c+b*math.sin(q); d = max(.12, (Z-row)/(b*math.cos(q))); return P((f'T 1 {t} {c-y0-4} {c-y0+.785*(a+b)+2} ' if t is not None else '')+f'M {x} {y0} L {x} {c} A {x+a} {c} {a} {b} 180 90 '+glide(x+a, c+b, a, b, X+a*math.sin(q)*d, Z-b*math.cos(q)*d, e), st, 45, .45*lean)       # an arch that leans over and falls to the next letter
    # ---- letters written as strokes of the hand (hand.py). wx_, wy_: where a place of the Regular letter stands in this weight: the outside of a round keeps its height, a low arm makes room under a heavy headline
    tk_ = D/11.45; arm_t = min(79.1-h/2, 100-hd-10.2-h/2); wx_ = lambda x, K=1.: r+(x-6)*(1+(K-1)*tk_)
    def wy_(y):
        a = [(-60., -60.-0), (-6., -6.), (10.2, 5.07+h/2), (74., arm_t), (94.87, 100-h/2)]; i = next((i for i in range(len(a)-2) if y < a[i+1][0]), len(a)-2); (p, q), (u, w) = a[i:i+2]; return q+(y-p)*(w-q)/(u-p)
    def H(txt, a='sq', b='sq', l=None, k=1, K=1.): return P(soft([[wx_(x, K), wy_(y), g_, n_] for x, y, g_, n_ in places(txt, tk_)]), a, b, l, k)
    def foot_(X, y, al, txt, b='sq', K=1., l=None, k=1):          # an upright from the headline; at its foot the hand turns and falls away to the left, al degrees steep
        x, yc, e = wx_(X, K), wy_(y), rad(N(al, al-4)); return s_(x, yc), P(soft([[x+r, yc+r*math.tan(e), 180+math.degrees(e), False]]+[[wx_(x_, K), wy_(y_), g_, n_] for x_, y_, g_, n_ in places(txt, tk_)]), 90, b, l, k)
    # ---- one circle
    circle = ring(cx, cy, rx, ry); xs = 2*R-r; K = dict(top=xs); sl_ = P(f'M {cx-rx*.728} {cy+ry*.686} L {cx+rx*(.749+.05*hv)} {cy-ry*(.666+.016*hv)}', None, None, .05, N(.84, .69))
    g('va', 2*R, circle, S(xs), **K); half('va.h', circle, L_(2*R-r*1.2, cy, 2*R+short)); bare('va.o.h', 2*R, circle)
    g('ba', 2*R, circle, sl_, S(xs), **K); half('ba.h', circle, sl_, L_(2*R-r*1.2, cy, 2*R+short)); bare('ba.o.h', 2*R, circle, sl_)
    ax = N(25.8, 26.2); thin_ = .32*(1-min(1, D/11.45)); arm = lambda x: P(f'T 1 {thin_} {cy-42} {cy+8} M {x} 38 L {x} {cy} A {x+ax} {cy} {ax} {ry} 180 -78', None, 90, .62*lean); q_ = math.pi*(rx+ry)/2; kring = P(f'T -1 {thin_} 0 {q_*.467} A {cx} {cy} {rx} {ry} 0 360', *circle[2:])          # ka, pha: ring, upright and arm meet in one place. Just there the outer edge of ring and arm dips by up to a third of its half, or the joint is the darkest spot of the letter; the inside stays a clean round. Heavy weights do not need it
    ao = max(17.5, r+6)+.2*D; an = U-Y(58)
    EJ, EL = N(41, 52), N(47, 57)
    FORM = (('.h', U, Y(49)), ('.s.h', Y(66), Y(N(45.5, 48))), ('.n.h', U, Y(64)), ('.j.h', U, Y(66.5)+N(3.4, 5.4)))          # the arm before most letters, before an open loop, before dda and ha, before ja
    g('ka', xs+2*ax+r, kring, S(xs), arm(xs), rr=8, **K)
    for f, u, row in FORM: half('ka'+f, kring, S(xs), over(xs, u-an, ao, an, row, 38, None, EJ if f == '.j.h' else 36, thin_))
    dh = h*(1-vs/v)/2; PB = N(31.4, 30.6)+dh; ucup = lambda x0, x1, y1=99: P(f'M {x0} 99 L {x0} {PB+(x1-x0)/2} A {(x0+x1)/2} {PB+(x1-x0)/2} {(x1-x0)/2} {(x1-x0)/2} 180 360 L {x1} {y1}', 0, 0)
    def swing(hw, y): y = max(y, PB+cc+N(11, 11)); x1 = hw-r; a = (x1-r)/2*1.08; x0, x3 = r+a, x1+cc; k = x3-x0; return x1, y, a, ((x0, PB), (x0+k*.62, PB), (x3-k*.56, y), (x3, y))
    def hcup(hw, y, full=0):
        if not full: x1 = hw-r; a = (x1-r)/2*.92; b = a*1.04; return P(f'M {r} 99 L {r} {PB+b} A {r+a} {PB+b} {a} {b} 180 270 '+rise(r+a, PB, x1, y), 0, 90)
        x1, y, a, c = swing(hw, y); b = a*.98; return P(f'M {r} 99 L {r} {PB+b} A {r+a} {PB+b} {a} {b} 180 270 C {c[1][0]} {c[1][1]} {c[2][0]} {c[2][1]} {c[3][0]} {c[3][1]} L {x1+r+reach+cc-9} {y}', 0, 90)          # before na the cup runs up into its arm in one calm turn and back: round inside, no corner
    w = 2*r+N(51.7, 53); g('pa', w, ucup(r, w-r, 62), S(w-r), l=11, top=w-r); hw = 44+.55*v+.4*D
    yp = Y(46+.24*D)          # the arms of pa and ssa end at about the same place under the bar in every weight
    for f, y in (('.h', Y(46+.1*D)), ('.s.h', Y(46+.1*D)), ('.n.h', rN)): half('pa'+f, hcup(hw, y, f == '.n.h'))
    g('ssa', w+1, ucup(r, w+1-r, 62), P(f'M {r+min(1, .12*r)} {N(86, 75)} L {w-r} {N(44.5, 38.5)+2*dh}', None, None, .05, N(.84, .69)), S(w+1-r), l=11, top=w+1-r); hw += 2
    for f, y in (('.h', yp), ('.s.h', yp), ('.n.h', rN)): bx, by = along(swing(hw, y)[3], .56)[0] if f == '.n.h' else on_(r+(hw-2*r)*.46, PB, hw-r, y, N(.76, .56)); half('ssa'+f, P(f'M {r+min(1, .12*r)} {N(84, 74)} L {bx} {by}', None, None, .05, N(.84, .69)), hcup(hw, y, f == '.n.h'))
    g('pha', w-r+2*ax+r, ucup(r, w-r, 62), S(w-r), arm(w-r), l=11, rr=8, top=w-r)
    for f, u, row in FORM: half('pha'+f, ucup(r, w-r, 62), S(w-r), over(w-r, u-an, ao, an, row, 38, None, EJ if f == '.j.h' else 36, thin_))
    c2 = 2*r+N(40.7, 43); w = 2*r+N(78, 85); g('nna', w, ucup(r, c2-r), S(w-r), l=11, top=w-r); bare('nna.h', c2, ucup(r, c2-r))
    # ---- ra, sa, sha, kha
    x = N(43.5, 49); g('ra', N(57, 64), bend(x, rN, 9), legs(rN, N(52, 56.5)), l=5, rr=8, top=x+1)
    w = N(89.5, 98); q = (bend(x, rN, 9), legs(rN, N(52, 56))); g('sa', w, *q, L_(24, rN, w-r), S(w-r), l=5, top=w-r)
    for f, y in (('.h', rN), ('.n.h', rN), ('.s.h', rY), ('.y.h', rY)): half('sa'+f, bend(x, y, 9), legs(y, N(52, 56)), L_(24, y, x+2.8+r+reach+3))
    thn = 1-.07*min(1.15, D/11.45)          # in the thick weights the small rings are drawn with a slightly thinner pen, so that their holes stay open. Their outer edge stays where it was: only the inside opens
    open_ = lambda x, y, a, b: ring(x, y, a+(1-thn)*r, b+(1-thn)*h/2, thn); rh = r*thn; barl = lambda x0, x1, y, x2: (L_(x0, y+(1-thn)*h/2, x1+2, thn), L_(x1, y, x2));  ga, gb = (1-thn)*r, (1-thn)*h/2; drop_ = lambda x, y0, y1, *t: (s_(x, y1, *t), ('box', x+r-2*rh, y0, x+r, y1+.3))          # drop_: the upright that runs down into such a ring: full above the bar, below it as thin as the ring
    loop = lambda y, c, a, x1=9: P(f'A {c} {(hi+y)/2} {a} {(hi-y)/2} 196 -90 L {x1} {y}', 0, 45, .42*lean)
    w = N(87.5, 101); q = (loop(rN, N(32, 34), N(22.5, 23)), legs(rN, N(51.5, 56))); g('sha', w, *q, S(w-r), l=5, head=(w-v-7, None), top=w-r); bare('sha.h', N(54.5, 57)+r, *q, headline=False)
    # ---- ta, la, ha
    w = 70+.7*D; yt = Y(67.5); TB = N(3, 5); by = (yt+F)/2+1.0
    g('ta', w, P(f'M {w-r} {yt} L 37 {yt} A 37 {(yt+TB)/2} {37-r} {(yt-TB)/2} 90 260', 90, 45, .62*lean), S(w-r), top=w-r)
    for f, y, row in (('.h', yt, Y(49)), ('.s.h', Y(62), Y(N(45.5, 48))), ('.n.h', yt, Y(64))):
        c = min(27., max(r+7.5, (y-row)*1.25))+6*min(1, D/8); e = math.radians(36); X, Z = 38.5+c*math.cos(e), y-c+c*math.sin(e); d = max(1.5, (Z-row)/math.cos(e)); half('ta'+f, P(f'A 38.5 {(y+TB)/2} {38.5-r} {(y-TB)/2} 258 90 '+glide(38.5, y, c, c, X+d*math.sin(e), Z-d*math.cos(e)), 45, 45, .55*lean))
    half('ta.j.h', P(f'M 40 {yt} L 37 {yt} A 37 {(yt+TB)/2} {37-r} {(yt-TB)/2} 90 260', None, 45, .62*lean), L_(38.5, yt, 38.5+cc+reach))
    m = 48+.6*D; w = 97+1.3*D; yl = Y(53); l1 = lambda u: P(f'M {m} {yl-18+u-U} L {m} {yl+u-U} A {(m+r)/2} {yl+u-U} {(m-r)/2} {U-yl} 0 180 C {r} {Y(40)+u-U} 12 {24+(u-U)*.4} 30.5 13', 0, 45, .6*lean)
    g('la', w, l1(U), P(f'M {m} {yl-10} L {m} {yl} A {(m+w-r)/2} {yl} {(w-r-m)/2} {U-yl} 180 0 L {w-r} 40', 0, 0), S(w-r), top=w-r)
    for f, u, row in FORM: half('la'+f, l1(u), over(m, u-U+yl, ao, U-yl, row, yl-15+u-U, 0, EL if f == '.j.h' else 36))
    y2 = Y(42.5); w = N(62, 69); xn = r+N(42.6, 36); hb = N(-8.6, -9.4); hc = r+N(18.6, 17.5); ha_ = N(15.2, 13.6); q0 = q = lambda k=1, y2=y2: P(f'M {r+N(28.4, 31)} {y2} L {r+N(26, 28.8)} {y2} C {r+N(11, 12.6)} {y2} {r} {y2-9} {r} {(y2+hb)/2} C {r} {hb+9} {r+12} {hb} {r+27} {hb} C {r+36} {hb} {r+43} {hb+N(2.4, 1)} {r+49} {hb+N(7.6, 5)}', N(122, 131), 135, .45*lean, k)
    g('ha', w, danda(xn, ysd, AL), P(hang(xn, ysd, AL, hc, ha_, y2)[0]+f'270 L {r+29} {y2} A {r+29} {y2-N(15.6, 14.5)} {w-2*r-29} {N(15.6, 14.5)} 90 {N(-40, -36)}', 90, 135), q(), rr=6, top=xn, bot=(r+27, hb-h/2))
    # ---- tta, ttha, da, ddha: one bowl under a short upright
    xt = r+N(42.2, 38.5); yst = ys_(N(75.8, 71.6), TT[0]); xc = r+N(31.8, 28.4); qh, cyt, ryt = hang(xt, yst, TT[0], xc, xc-r, N(11.4, 13.2)+dh); g('tta', xc+xc, danda(xt, yst, TT[0]), P(qh+'332', 90, 135), rr=2, top=xt, bot=(xc, N(11.4, 13.2)+dh-h/2)); xc = r+N(30.5, 27.4); xn_ = xc+N(NECK[0], NECK[1]); g('ttha', 2*xc, *ringed(xc, xc-r, xn_, N(NECK[4], NECK[5]), N(11.4, 13.2)+dh), top=xn_, bot=(xc, N(11.4, 13.2)+dh-h/2))
    w = N(66, 74); xd = r+N(45.4, 41); xc = r+N(24.6, 21.8); db = N(17.8, 17.4); tx = N(45.5, 48); te = N(62.5, 69); hx_ = N(51.6, 57.6); hb_ = N(21, 21); hk_ = hook(xc, hx_, db, hb_, te, 0); g('da', w, danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-r, db)[0]+'270 '+hk_[0], 90, 0), hk_[2], rr=2, top=xd, bot=(xc+4, db-h/2-3))
    hkr = hook(xc, hx_+.5, db+4, hb_-1, te, 4); yr0 = max(db+3.5, db+4+(hb_-1)*(1-math.sqrt(max(0, 1-((48+.2*D-xc)/(hx_+.5-xc))**2)))); g('da_ra', w, danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-r, db+4)[0]+'270 '+hkr[0], 90, 0), hkr[2], P(f'M {48+.2*D} {yr0} C {42+.2*D} {db-4} {34+.1*D} {db-13} {26} {db-20}', None, 'sq', None, .92), rr=2, top=xd, bot=(26, -9))
    yb_ = N(6, 7.4); xq = r+N(45.2, 46.4); qx = N(17, 18.4); qy = N(19, 17.6); xc = r+N(31, 28.5); bx = r+N(45.2, 37); qh, cyt, ryt = hang(xd, yst, TT[0], xc, xc-r, yb_); g('ddha', xq+qx+r, danda(xd, yst, TT[0]), P(qh+f'180 A {bx} {cyt} {bx-r} {ryt} 180 270', 90, None), L_(bx-2, yb_-gb, xq, thn), open_(xq, yb_+qy, qx, qy), rr=5, top=xd, bot=(bx, yb_-h/2))
    # ---- ma, ga, na, bha: the level stroke with a hook
    itp = lambda x, X, Y_: Y_[0] if x <= X[0] else Y_[-1] if x >= X[-1] else next(Y_[i]+(Y_[i+1]-Y_[i])*(x-X[i])/(X[i+1]-X[i]) for i in range(len(X)-1) if x <= X[i+1]); loopk_, loops_ = itp(v, (4.2, 5.4, 6.75, 7.8, 10.5, 12.5), (.69, .68, .66, .64, .59, .5523)), itp(v, (4.2, 5.4, 6.75, 7.8, 10.5, 12.5), (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)); knob = lambda x, y, a, b: (lambda A, B, s, k: P(f'M {x+A} {y} C {x+A} {y+k*B} {x+k*A} {y+B} {x} {y+B} A {x} {y} {A} {B} 90 360', None, None, None, thn))(a+(1-thn)*r, b+(1-thn)*h/2, loops_, loops_+(1-loops_)*loopk_)
    yb = Y(61); lb = N(18.8, 17.8)+dh; la_ = N(19.4, 21.4); c1 = r+2*la_; kr = knob(c1-la_, (yb+lb)/2, la_, (yb-lb)/2); itp = lambda x, X, Y_: Y_[0] if x <= X[0] else Y_[-1] if x >= X[-1] else next(Y_[i]+(Y_[i+1]-Y_[i])*(x-X[i])/(X[i+1]-X[i]) for i in range(len(X)-1) if x <= X[i+1]); plug = lambda x, y, a, b, le=None: behind(x, y, a+(1-thn)*r, b+(1-thn)*h/2, loops_+(1-loops_)*loopk_, x-a, y-b, r, h/2, thn, x-r if le is None else le); pm = plug(c1, yb, la_, (yb-lb)/2); knot = (pm, *drop_(c1, (yb+lb)/2, yb), kr)          # the loop of ma and bha: down, round to the left and back into the level stroke
    w = 2*r+N(74.6, 86); g('ma', w, *knot, *barl(c1-la_, c1, yb, w-r), S(w-r), l=6, top=w-r)
    for f, y, e in (('.h', yb, 13), ('.s.h', yb, 24), ('.o.h', yb, 13)): half('ma'+f, *knot, *barl(c1-la_, c1, yb, c1+r+e+.4*v))
    low = {}          # before sa and ya the bar of ma and bha lies on the row of theirs: one level stroke runs through both
    for f, y in (('.n.h', rN), ('.y.h', rY)): lb_ = lb-.4*(yb-y); low[f] = (plug(c1, y, la_, (y-lb_)/2), *drop_(c1, (y+lb_)/2, y), knob(c1-la_, (y+lb_)/2, la_, (y-lb_)/2)), *barl(c1-la_, c1, y, c1+r+13+.4*v); half('ma'+f, *low[f][0], *low[f][1:])
    w = 2*r+N(70.8, 78); ga_ = N(17.6, 20.2); gy = N(35.6, 32.6); gk = lambda x, y: P(f'M {x} 99 L {x} {y+ga_} A {x-ga_} {y+ga_} {ga_} {ga_} 0 -164', 0, 0, .3*lean); g('ga', w, gk(r+2*ga_, gy), S(w-r), l=6, top=w-r); bare('ga.h', 2*r+2*ga_, gk(r+2*ga_, gy))
    w = 2*r+N(73, 73.5); yn = Y(67.5); nb = N(20.8, 18.8); na_ = N(21.6, 21.8); w = 2*r+N(73, 81.4); no = open_(r+na_, (yn+nb)/2, na_, (yn-nb)/2); g('na', w, no, *barl(r+na_, r+2*na_-2, yn, w-r), S(w-r), l=6, top=w-r)
    for f, y in (('.h', rN), ('.s.h', rY), ('.j.h', rN)): half('na'+f, no, *barl(r+na_, r+2*na_-2, yn, 2*r+2*na_+6+.4*v))
    fc = min(20., max(r+7.5, (yn-Y(49))*.9)); fe = math.radians(36); fx_ = r+N(2.0, 2.25)*na_; fX, fZ = fx_+fc*math.cos(fe), yn-fc+fc*math.sin(fe); fd = max(1.5, (fZ-Y(49))/math.cos(fe)); fall = P(f'M {r+N(1, 1.85)*na_} {yn} L {fx_} {yn} '+glide(fx_, yn, fc, fc, fX+fd*math.sin(fe), fZ-fd*math.cos(fe)), 90, 45, .55*lean)          # before sa, ya and kha the bar of half na falls into the next letter, with the arm of ta
    for f in ('.n.h', '.y.h'): half('na'+f, no, L_(r+na_, yn+(1-thn)*h/2, r+N(1.05, 1.9)*na_, thn), fall)
    half('na.o.h', kr, *barl(c1-la_, c1, yb, c1+r+6+.4*v))          # half na before ma: the loop of ma, so that one bar runs through both
    ha = N(17.6, 18.2); w = 2*r+N(72, 84.4); q = (P(f'A {c1-ha} {hi-15.7} {ha} 15.7 190 0 L {c1} 60', 0, None), pm, *drop_(c1, (yb+lb)/2, yb, 66), kr); g('bha', w, *q, *barl(c1-la_, c1, yb, w-r), S(w-r), l=5, head=(c1+r+7, None), top=w-r)
    for f, e in (('.h', 13), ('.s.h', 24)): half('bha'+f, *q, *barl(c1-la_, c1, yb, c1+r+e+.4*v), headline=f == '.h')
    for f, y in (('.n.h', rN), ('.y.h', rY)): half('bha'+f, q[0], low[f][0][0], *drop_(c1, (y+lb)/2, y, 66), low[f][0][3], *low[f][1:], headline=f not in ('.y.h', '.n.h'))
    # ---- a, dda, nga, i, jha, u, uu, e
    y2 = rN+h/2-.8-.13*D; w = 2*r+N(80.4, 82.6); x1 = r+N(25.4, 24); a1 = N(22.6, 22); x2 = r+N(27.6, 27.4); a2 = N(22.8, 21.6); ab = N(11, 13.4); by_ = y2+.8+.13*D-h/2; b2 = (y2-ab)/2; low3 = lambda x2, a2, ab, y2: f'A {x2} {(y2+ab)/2} {a2} {(y2-ab)/2} 90 -90 C {x2-.56*(x2-r-1)} {ab} {r+1} {ab+N(8.6, 8.4)} {r+1} {ab+N(18.6, 19.5)}'; g('a', w, P(f'A {x1} {(hi+y2)/2} {a1} {(hi-y2)/2} 172 -90 L {N(22.5, 23.5)} {y2}', 0, 90), P(f'M {N(22.5, 23.5)} {y2} L {x2} {y2} '+low3(x2, a2, ab, y2), 90, 0), P(f'M {x2+a2*math.sqrt(max(0, 1-((by_-(y2+ab)/2)/b2)**2))+N(1.8, 2.6)-min(1.15, max(0, (7.5-v)/1.5))} {by_} L {w-r} {by_}', None, 90, 0), S(w-r), l=5, head=(w-v-N(15, 7.5), None), top=w-r)
    xd = r+N(46.2, 45); w = 2*r+N(54.6, 54); a2 = N(21, 20); a1 = N(13.6, 12.6); qd, ym, b2 = ess(xd, ysd, r+N(7, 10)+a1, a1, N(14.2, 13.2), w-r-a2, a2, N(3.6, 6), AL, DD[1]+5*max(0, D-4)/7.45, r-.4, N(.98, .94), N(DD[7], 34)); dda = (danda(xd, ysd, AL), P(qd, 90, 45)); g('dda', w, *dda, l=8, rr=6, top=xd, bot=(w-r-a2, 0)); xg = r+N(70.5, 78); g('nga', xg+gd, *dda, ('gem', xg, N(53, 50), gd*.95), l=8, rr=5, top=xd, bot=(w-r-a2, 0))
    y2 = Y(42.5); b = N(11.4, 10.8); cr = r+N(29, 25); qx = N(19, 18); qy = (y2-b)/2; ci = curl(cr-1, b, N(20, 20.4), N(18, 12.6), N(45, 50), N(-12.5, -10.5), N(-152, -150)); up = hung(r+N(40.4, 35), r+N(15.6, 15), N(15.6, 15), y2, f'270 L {cr} {y2} A {cr} {b+qy} {qx} {qy} 90 -90 '+ci[0], 'sq', .2*lean); dr = ci[1]
    g('i', cr+qx+r, *up, dr, l=4, rr=6, top=r+N(40.4, 35), bot=(N(45, 50), -12)); w = 2*r+N(78.2, 77); g('jha', w, *up, dr, L_(cr-2, y2, w-r), S(w-r), l=4, top=w-r); half('jha.h', *up, dr, L_(cr-2, y2, cr+qx+r+reach)); half('jha.s.h', *up, dr, L_(cr-2, y2, cr+qx+r+reach))
    y2 = Y(59.5); uw = 2*r+N(54.9, 53.4); xu = r+N(49, 48); ux = r+N(31, 30.5); ub = N(6, 9.4); uq = (P(f'M {xu} 99 L {xu} {y2+15} A {xu-15} {y2+15} 15 15 0 -90 L {N(24.5, 26)} {y2}', 0, 90), P(f'M {N(24.5, 26)} {y2} L {ux} {y2} '+low3(ux, uw-r-ux, ub, y2), 90, 0)); g('u', uw, *uq, l=5, rr=7, top=xu, bot=(32, 0))
    e = r+N(94, 93); py = N(51, 46.4); pb = N(8.6, 11); mx = r+N(72, 73.5); g('uu', e+r, *uq, P(f'M {r+N(46.2, 46)} {py} L {mx} {py} A {mx} {(py+pb)/2} {e-mx} {(py-pb)/2} 90 -96', None, 90, 0, .95), l=5, rr=7, top=xu, bot=(32, 0))
    w = 2*r+N(52.5, 53.6); q = N(17, 17.4); ec = r+N(29, 28.6); ea = ec-r; g('e', w+4, P(f'M {r} 99 L {r} {N(8, 11)+N(30, 27)} A {ec} {N(8, 11)+N(30, 27)} {ea} {N(30, 27)} 180 326', 0, 135, .45*lean), P(f'M {w-r} 99 L {w-r} {N(70, 70)} A {w-r-q} {N(70, 70)} {q} {q} 0 -128', 0, 45), l=11, rr=9, top=w-r, bot=(38, 0))
    # ---- ja, ya, tha, kha, ca, cha, gha, dha, nya
    ja_ = N(20.6, 19.8); jl = r+N(1, 1.5); jb_ = jl+N(26, 27); jx = jb_+N(20, 21)          # as the hand writes it: a level bar from the upright to a point on the left; there the pen turns and swings into a bowl that climbs out to the left. jl: its left end, jb_: its lowest point, jx: its right side
    def swing_(dx, y, X, Ym, a, b, al=N(43, 42), k=.55):          # from the point at the left end of a level bar at y, whose top it shares, round to the right side of the bowl at (X, Ym)
        z = y+h/2; q = z-dx*math.tan(rad(al)); m = min(.92*(q-Ym), math.sqrt(2/3*(1-k)*dx*b*b/a)); return f'M {X-dx} {z} C {X-dx+k*dx} {z-k*(z-q)} {X} {Ym+m} {X} {Ym} '
    def jb(yj): yb_ = N(22.8, 22.4)-.36*(Y(67.5)-yj); ym_ = yb_+N(.44, .47)*(yj-yb_); ye = yj+h/2; jl_ = jl-N(0, .8); return P(swing_(N(18, 19), yj, jx, ym_, jx-jb_, ym_-yb_)+f'A {jb_} {ym_} {jx-jb_} {ym_-yb_} 0 -90 C {jb_-N(.56, .72)*(jb_-jl_)} {yb_} {jl_+N(3.4, 2.2)} {yb_+N(.55, .435)*(ye-yb_)} {jl_} {ye}', 0, 0, N(.3, .1)*lean)
    yj = Y(67.5); w = jx+N(27, 32)+r; jk = jx-N(18, 19)+.6*r+.8; g('ja', w, jb(yj), L_(jk, yj, w-r), S(w-r), l=6, top=w-r)
    for f, y in (('.h', rY), ('.s.h', rY), ('.n.h', rN), ('.o.h', yj)): half('ja'+f, jb(y), L_(jk, y, jx+r+cc+reach))
    cut_ = math.degrees(math.atan2(h-1.2, v*fx)); st_ = lambda y0: y0-h/2+(h-1.2)/2
    def half_(w, y0): a = (w-v)/2; b = min(a-2, y0-h/2-F-1.5); return P(f'M {r} {st_(y0)} L {r} {F+b} A {w/2} {F+b} {a} {b} 180 360 L {w-r} 62', cut_, 0, .8*lean)
    def hh(hw, y0, y):
        a = (hw-v)/2
        if y != rN: a *= .94; b = min(a*1.04, y0-h/2-F-1.5); return P(f'M {r} {st_(y0)} L {r} {F+b} A {r+a} {F+b} {a} {b} 180 270 '+rise(r+a, F, hw-r, y), cut_, 90)
        b = min(a, y-cc-F-.5); return P(f'M {r} {st_(y0)} L {r} {F+b} A {r+a} {F+b} {a} {b} 180 360 '+hand(hw-r, y), cut_, 90)
    w = 2*r+N(64.9, 65.4); q = bend(N(31.5, 36.4), rY, h/2/fx); g('ya', w, q, half_(w, rY), S(w-r), top=w-r); hw = 48+.55*v+.4*D
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('ya'+f, q, hh(hw, rY, y))
    w = N(78, 93); q = loop(rY, N(27, 28.5), N(20.5, 20.8), h/2/fx); g('tha', w, q, half_(w, rY), S(w-r), head=(w-v-N(7, 6), None), top=w-r); hw = 53+.55*v+.4*D
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('tha'+f, q, hh(hw, rY, y), headline=False)
    w = N(104, 114); oa = N(23.4, 21.2); ob = N(22.8, 19.4); oy = N(46, 42.6); ck = w-r-oa; kb_ = N(5.2, 8.4); tk = h/2-.485*v; kx = 9+tk/fx; q = (bend(N(31.5, 37), rN, kx-r*.94+h/2/fx),); kz = kx+min(.0325*v, .115+.0237*v); dk = .15; kl = P(f'M {kz} {rN-h/2+.05+dk} C {kz+N(.2, .6)} 28 {N(17, 20)} {kb_} {N(37, 40)} {kb_} C {N(50, 52)} {kb_} {ck-oa*.66} {kb_+6} {ck-oa*.48} {oy-ob*.955}', math.degrees(math.atan2(2*dk, v*fx)), None, None, 1); o2 = ring(ck, oy, oa, ob, .96)
    g('kha', w, *q, kl, o2, S(w-r), l=5, top=w-r); half('kha.h', *q, kl, o2, L_(ck+oa, oy, ck+oa+r+reach+.8)); G['kha.s.h'] = G['kha.h']
    yc = Y(71); w = 2*r+N(68.4, 66.4); g('ca', w, L_(0, yc, 49), P(f'M 52 {yc} L {(12+w)/2} {yc} A {(12+w)/2} {(yc+F)/2} {(w-r-12-r)/2} {(yc-F)/2} 90 360 L {w-r} 60', 90, 0, .8*lean), S(w-r), l=5, top=w-r); hw = 56+.55*v+.4*D; a = (hw-r-12-r)/2
    cb = lambda x, y: P(f'M {x+a+7} {yc} L {x+a} {yc} A {x+a} {y-cc} {a} {yc-y+cc} 90 180 A {x+a} {y-cc} {a} {y-cc-F} '+(f'180 360 '+hand(x+2*a, y) if y == rN else '180 270 '+rise(x+a, F, x+2*a, y)), 90, 90, .35*lean)
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('ca'+f, L_(0, yc, 46), cb(12+r, y))
    # cca: one level stroke for both, two equal cups
    a = (30+.3*D-r); u1 = 12+r; u2 = u1+2*a; w = u2+2*a+r; cup = lambda x, e: P(f'M {x+a+6} {yc} L {x+a} {yc} A {x+a} {(yc+F)/2} {a} {(yc-F)/2} 90 {e}', 90, 'sq', .7*lean)
    g('ca_ca', w, L_(0, yc, u2+a+5), P(f'M {u1+a+6} {yc} L {u1+a} {yc} A {u1+a} {(yc+F)/2} {a} {(yc-F)/2} 90 360 A {u2+a} {(yc+F)/2} {a} {(yc-F)/2} 180 152', 90, None, (.7*lean, 8, 8)), P(f'M {u2+a+6} {yc} L {u2+a} {yc} A {u2+a} {(yc+F)/2} {a} {(yc-F)/2} 90 360 L {w-r} 60', 90, 0, (.7*lean, 8, 8)), S(w-r), l=5, top=w-r)
    head_ = lambda y: P(f'M {r+1.5} 99 C {r-.5} 86 {r+1} {y} {r+21} {y} L {r+31} {y}', 0, 90, .1*lean); yg = Y(64)
    def lowb(w, kl=BOWL_L, kr=BOWL_R, ku=BOWL_U):
        q, m, x0, k, k2, k3 = w-r, w/2-1, N(30, 34.5), N(*kl), N(*kr), N(*ku); return P(f'M 36.2 {yg} L {x0} {yg} C {x0-k3*(x0-r)} {yg} {r} {40+k3*(yg-40)} {r} 40 C {r} {40-k*(40-F)} {m-k*(m-r)} {F} {m} {F} C {m+k2*(q-m)} {F} {q} {42-k2*(42-F)} {q} 42 L {q} 60', 90, 0, N(*BOWL_T)*lean)
    def lowh(hw, y):
        x = hw-r; z = y-cc; m = (x+r)/2; x0 = N(28, 31); k, k2, k3 = N(*HALF_L), N(*HALF_R), N(*HALF_U)
        return P(f'M 36.2 {yg} L {x0} {yg} C {x0-k3*(x0-r)} {yg} {r} {z+k3*(yg-z)} {r} {z} C {r} {z-k*(z-F)} {m-k*(m-r)} {F} {m} {F} '+(f'C {m+k2*(x-m)} {F} {x} {z-k2*(z-F)} {x} {z} '+hand(x, y) if y == rN else rise(m, F, x, y)), 90, 90, .3*lean)
    w = 2*r+N(59.2, 59.4); g('gha', w, head_(yg), lowb(w), S(w-r), top=w-r); hw = 47+.55*v+.4*D
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('gha'+f, head_(yg), lowh(hw, y))
    w = 2*r+N(61, 69.5); q = P(f'A {r+N(17.6, 19)} {(hi+yg)/2} {N(17.6, 19)} {(hi-yg)/2} {N(30, 42)} 270 L {r+N(28.5, 30)} {yg}', 45, 90, N(1, .45)*lean); g('dha', w, q, lowb(w), S(w-r), head=(w-v-N(10.4, 5.4), None), top=w-r)
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('dha'+f, q, lowh(hw, y), headline=False)
    w = 2*r+N(83.4, 86.6); qa = N(19.2, 19.4); qb = N(19.4, 18.4); xr = w-r-qa; yq_ = N(51.6, 47.8); cb_ = N(8.6, 11.4); rk = N(.95, .94); rv = rh*rk; g('cha', w, P(f'M {r+1.5} 99 C {r-.5} 86 {r+1} {yg} {r+21} {yg} L {r+N(31, 26)} {yg}', 0, 90, .1*lean), P(f'M {max(31, r+N(31, 26)-2)} {yg-gb} L 30 {yg-gb} C {N(14, 18)} {yg-gb} {rv} {N(47, 45)} {rv} {N(33, 32.5)} C {rv} {N(17, 18)} 22 {cb_-gb} {w/2-2} {cb_-gb} C {w-rv-15} {cb_-gb} {w-rv} {yq_-N(20, 18)} {w-rv} {yq_} A {xr} {yq_} {qa+r-rv} {qb+gb} 0 360', 90, None, .85*lean, (thn*rk, thn)), s_(xr, yq_+qb-min(2.3, .4*h)), rr=6, top=xr, bot=(w/2, cb_-h/2))
    w = 2*r+N(80, 84); nx = r+N(28, 27.4); q = P(f'A {nx} {Y(47)} {nx-r} {Y(47)-F} 146 -146', 135, 45, .72*lean); g('nya', w, q, L_(2*nx-r, Y(47), w-r), S(w-r), l=6, top=w-r); half('nya.h', q, L_(2*nx-r-min(3, .7*r), Y(47), 2*nx+reach-2)); half('nya.s.h', q, L_(2*nx-r-min(3, .7*r), Y(47), 2*nx+reach-2))
    # ---- lla: two rounds side by side; the short upright stands on the right one (in the middle it would read as ka), and the signs below hang from there
    a = N(26.2, 26.6); g('lla', 4*a+v, ring(a+r, (U+F)/2, a, (U-F)/2), ring(3*a+r, (U+F)/2, a, (U-F)/2), s_(3*a+r, U-min(2, .4*h)), rr=8.5, top=3*a+r, bot=(3*a+r, F-h/2))
    # ---- ksha, tra, jnya, shra
    w = 2*r+N(72.7, 77); qk = N(20.2, 18.6); ck = r+N(23.4, 22); fk = N(11, 12.2); qy = (hi-Y(59))/2; yc_ = hi-qy; y2 = yc_-qy; bw = ck-r; hks = hook(ck, ck+N(17, 18.6), fk, N(16, 14), ck+N(28, 30), -5); kb = lambda a, k: P(f'M {a} {y2} L {ck} {y2} A {ck} {(y2+fk)/2} {bw} {(y2-fk)/2} 90 270 '+hks[0], 90, 0, .4*lean); q = (ring(ck, yc_+.025*h, qk, qy, .96), hks[2])
    g('ka_ssa', w, *q, kb(w-r, 1), S(w-r), l=6, head=(ck+qk+r+7, None), top=w-r)
    for f in ('.h', '.s.h'): half('ka_ssa'+f, *q, kb(ck+qk+r+reach+10-.5*D, 0), end=0, headline=False)
    w = 2*r+N(62.6, 66); ya = Y(47)+.17*D; at_ = N(66.6, 61.6); ys = lambda x, x1: 8+(x-9)*(ya-8)/(x1-9); fall = lambda xs, ya, x1, y1: P(f'M {xs} {ya} C {xs-.32*(xs-x1)} {ya-.335*(ya-y1)} {x1+.32*(xs-x1)} {y1+.31*(ya-y1)} {x1} {y1}', None, 135, None, .96)
    arch = lambda x1: P(f'A {(r+x1)/2} {at_-N(25, 23)} {(x1-r)/2} {N(25, 23)} 168 0 L {x1} {at_-N(25, 23)-8}', 0, None, .7*lean); arch0 = lambda x1, z: P(f'A {25+.2*D} {at_-16} {17.5+.1*D} 16 158 0 L {42.5+.3*D} {z}', 'sq', 0, .3*lean)
    under = rN-h/2; joined = P(f'A {w/2} {at_-N(25, 23)} {(w-2*r)/2} {N(25, 23)} {180-math.degrees(math.asin(max(-.3, min(.6, (under-at_+N(25, 23))/N(25, 23)))))} 0 L {w-r} {at_-N(25, 23)-8}', 0, None, .7*lean)          # after sa: the bar of sa turns up into the arch, so the foot of the arch is cut level with the underside of that bar
    for n in ('ta_ra', 'ta_ra.j'): g(n, w, joined if n[-1] == 'j' else arch(w-r), fall(w-r, ya, r+N(6, 3), N(3, 5)), S(w-r), l=7, top=w-r)
    y = Y(N(41, 37.5))
    for f in ('.h', '.s.h'): half('ta_ra'+f, arch0(w-r, y), P(f'M {42.5+.3*D+r+reach} {y} L {47+.3*D} {y} C {40+.3*D} {y} 33 {y-.224*(y-8)} 27 {y-.431*(y-8)} C 21 {y-.639*(y-8)} 15 {y-.83*(y-8)} 9 8', 90, 'sq', .1*lean, .96), end=0)
    w = 2*r+N(74.6, 78); yj = Y(70); b = N(22.5, 21); q3 = N(21.4, 20); cj = r+N(29, 27); qy = (yj-b)/2; cg = curl(cj-1, b, N(20, 19), N(18, 15), N(46, 49), N(-2.6, -2.6), N(-147, -146), .5); g('ja_nya', w, L_(cj+q3-N(19, 20)+.5*r, yj, w-r), P(swing_(N(19, 20), yj, cj+q3, b+qy, q3, qy)+f'A {cj} {b+qy} {q3} {qy} 0 -90 '+cg[0], 0, 'sq', .5*lean), cg[1], S(w-r), l=5, top=w-r)
    w = N(89, 104); y5 = Y(54); g('sha_ra', w, loop(y5, N(32, 34), N(22.5, 23)), L_(26, y5, w-r), fall(w-r, Y(47), N(27, 26), N(3, 5)), S(w-r), l=5, head=(w-v-9, None), top=w-r)
    # ---- ri and long ri: tra, and a small hanging bowl on the right
    w = 2*r+N(62, 66); x = w-r; jn = max(8.5, r+ic*.8); yk = N(57, 53.4); cr2 = x+29+.7*D; xk = cr2+jn+2.5; q2 = 15.5+.2*D; q = (arch(x), fall(x, ya, r+N(5, 3), N(3, 5)), S(x)); xu = r+N(105, 111); cu = r+N(104, 111); qu = N(18.4, 17.6); yu = N(35, 32); g('ri', cu+qu*.72+r, *q, L_(x, yk, xu), s_(xu, yu-r*math.tan(rad(AL)), yk+N(15, 14)), P(hang(xu, yu, AL, cu, qu, N(-2, 0))[0]+'318', 90, 135, .3*lean), l=7, rr=8, top=x)
    a = 12.5+.35*D; b = (yk-F)/4+.5; k = .86; cr2 += .55*D; xk += .55*D; g('rri', cr2+q2+r+1, *q, L_(x, yk, cr2+1, k), P(f'M {xk} {yk+17} L {xk} {yk+jn} A {xk-jn} {yk+jn} {jn} {jn} 0 -90 L {cr2} {yk} A {cr2} {yk-b} {a} {b} 90 270 L {cr2+11} {yk-2*b}', 0, 90, .3*lean, k), P(f'M {cr2+11} {yk-2*b} L {cr2} {yk-2*b} A {cr2} {yk-3*b-1.5} {a+1.5} {b+1.5} 90 315', 90, 135, .3*lean, k), l=7, rr=6, top=x)
    def li(two, z=1, dy=0, k=1, o=0):
        """la without its upright; its second arch swings back and ends in the round of ri"""
        m, a = 40, 17.4; u = U; c = Y(58); e = m+2*a; q = [P(f'M {m} {c-16} L {m} {c} A {m-a} {c} {a} {u-c} 0 180 C {m-2*a} {c-16} {m-2*a+6} {c-30} {m-2*a+20} {c-41}', 0, 45, .6*lean, k)]; end = f'M {m} {c-10} L {m} {c} A {m+a} {c} {a} {u-c} 180 0 C {e} {c-9.4} {e-6} {c-13.6} {e-6} {c-23} '
        return (q+[P(end+f'C {e-6} {c-32-.6*o} {e+1} {c-39-o} {e+8+.5*o} {c-39-o} C {e+13+.7*o} {c-39-o} {e+17+o} {c-37-.6*o} {e+20+1.4*o} {c-33.4}', 0, 'sq', .4*lean, k)] if not two else q+[P(end+f'C {e-6} {c-30} {e-1} {c-35} {e+3} {c-35} L {e+14} {c-35}', 0, 90, .4*lean, k), P(f'M {e+14} {c-35} L {e+3} {c-35} A {e+3} {c-49-.7*o} {13+o} {14+.7*o} 90 312', 90, 'sq', .4*lean, k)]), m+a, e+20
    for n, two in ('li', 0), ('lli', 1): q, tp, w = li(two, o=.12*D); g(n, w, *q, s_(tp, U-min(2, .4*h)), rr=8, top=tp, bot=(tp, bot))
    # ---- joined letters
    y2 = N(45.6, 41.8); xd = r+N(34, 31); w = 2*r+N(61.2, 60); dy = N(10.4, 12); tc = N(25, 24)+r; ua = N(15.6, 14.4); g('da_ya', w, *hung(xd, r+N(16, 15), ua, y2, f'270 L {tc} {y2}', 90), P(f'M {tc} {y2} L {r+18} {y2} C {r+7} {y2} {r} {y2-7} {r} {(y2+dy)/2} C {r} {dy+7} {r+9} {dy} {r+N(25, 23)} {dy} C {w-r-14} {dy} {w-r} {dy+9} {w-r} {dy+24} L {w-r} 60', 90, 0, .7*lean), S(w-r), top=w-r)
    # dva, ddha: the bowl of da ends in a short return, the ring of va hangs under it, the leg of da runs on from the ring
    ym = N(30.6, 25.6); vb = N(-13.6, -17); vx = r+N(47.4, 45.6); vc = (r+vx)/2; va_ = (vx-r)/2; g('da_va', vx+r, danda(r+N(43.8, 41), yst, TT[0]), P(hang(r+N(43.8, 41), yst, TT[0], vc, va_, ym)[0]+f'270 A {vc} {(ym+vb)/2} {va_} {(ym-vb)/2} 90 -270', 90, None, .3*lean, 1), s_(vx, N(-22, -25.8), N(42.5, 39.5)), rr=4, top=r+N(43.8, 41), bot=(vx, N(-22, -25.8)))
    dx = N(39.4, 41.6); xd = dx+r+N(45.4, 41); xc = dx+r+N(24.6, 21.8); dw = N(33, 28.6); d0 = N(-5.6, -7.6); dc = r+N(18.4, 17); dt = N(28, 27)+r; hkd = hook(xc, dx+hx_, db, hb_, dx+te, 0); g('da_dha', dx+N(66, 74), danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-dx-r, db)[0]+'270 '+hkd[0], 90, 0), hkd[2], P(f'A {dc} {(N(69, 62)+dw)/2} {dc-r} {(N(69, 62)-dw)/2} {N(46, 48)} 270 L {dt} {dw}', 45, 90, .5*lean), P(f'M {dt} {dw} L {r+N(20.6, 19.4)} {dw} A {r+N(20.6, 19.4)} {(dw+d0)/2} {N(20.6, 19.4)} {(dw-d0)/2} 90 270 C {r+N(36, 34)} {d0} {xc-N(6, 5)} {N(4, 2)} {xc} {db}', 90, None, .5*lean), rr=2, top=xd, bot=(dx+te-8, -2))
    y2 = N(42, 37.8); xd = r+N(38.8, 35); F2 = N(7.2, 6.6); t0, t1 = r+N(33, 33.5), r+N(51, 55); lc = r+N(20.4, 19.4); hk2 = hook(lc, t1-N(10.8, 11.4), F2, N(15.6, 13.6), t1, -9); g('da_da', t1+N(4, 6), *hung(xd, r+N(17, 16), N(17, 16), y2, f'270 L {r+N(26, 25)} {y2}', 90), P(f'M {r+N(26, 25)} {y2} L {lc} {y2} A {lc} {(y2+F2)/2} {lc-r} {(y2-F2)/2} 90 270 '+hk2[0], 90, 0, .5*lean), hk2[2], l=8, rr=2, top=xd, bot=(28, 2))
    y2 = N(38, 33.6); xd = r+N(38, 35.6); mb, ml = N(13.4, 7), N(-17, -23.6); ka_ = N(17.4, 19.8); mk = r+N(40.2, 41.4); a = max(8, r+2.5); w = 2*r+N(74.8, 81); g('da_ma', w, *hung(xd, r+N(17.4, 16.4), N(17.4, 16.4), y2, f'270 L {mk-a} {y2} A {mk-a} {y2-a} {a} {a} 90 0 L {mk} {mb}', 0), ('box', mk+r-2*rh, (mb+ml)/2, mk+r, mb+.3), plug(mk, mb, ka_, (mb-ml)/2, mk+r-2*rh), knob(mk-ka_, (mb+ml)/2, ka_, (mb-ml)/2), *barl(mk-ka_, mk, mb, w-r), S(w-r, N(-22, -26)), top=w-r)
    # ha with a letter in its arms: the upright, the first round and the sweeping tail stay
    y1 = Y(42.5); xn = r+N(42.6, 36); dx = N(58.6, 62); wm = 2*r+N(74.6, 84.4); arm_ = lambda x1: hung(xn, hc, ha_, y1, f'270 L {x1} {y1}', None); wn = 2*r+N(73, 80)          # ha hands its waist to the loop of ma or na
    g('ha_ma', dx+wm, *arm_(dx+r-1.2), q0(), *drop_(dx+c1, (yb+lb)/2, yb), plug(dx+c1, yb, la_, (yb-lb)/2), knob(dx+c1-la_, (yb+lb)/2, la_, (yb-lb)/2), *barl(dx+c1-la_, dx+c1, yb, dx+wm-r), S(dx+wm-r), top=dx+wm-r)
    g('ha_na', dx+wn, *arm_(dx+r-1.2), q0(), open_(dx+r+na_, (yn+nb)/2, na_, (yn-nb)/2), *barl(dx+r+na_, dx+r+2*na_-2, yn, dx+wn-r), S(dx+wn-r), top=dx+wn-r)
    q0r = P(f'M {r+N(28.4, 32)} {y1} L {r+N(26, 29.8)} {y1} C {r+N(11, 13)} {y1} {r} {y1-9} {r} {(y1+hb)/2} C {r} {hb+9} {r+12} {hb-N(0, 3.4)} {r+27} {hb-N(0, 3.4)} C {r+N(36, 35)} {hb-N(0, 3.4)} {r+N(43, 43)} {hb+N(2.4, -2.4)} {r+N(49, 49)} {hb+N(7.6, 1.2)}', 90, 135, .45*lean); ha2, hb_ = N(17, 20.4), N(13.5, 11.6); g('ha_ra', N(62, 72.4), danda(xn, ysd, AL), P(hang(xn, ysd, AL, hc, ha_, y1)[0]+f'270 L {r+30} {y1} A {r+30} {y1-hb_} {ha2} {hb_} 90 0 C {r+30+ha2} {y1-hb_*N(1.62, 1.44)} {r+30+ha2*N(.62, .78)} {y1-hb_*N(1.98, 1.76)} {r+30-ha2*N(.02, -.22)} {y1-hb_*N(2.2, 1.86)}', 90, 90), q0r, rr=6, top=xn, bot=(r+27, hb-h/2))
    hq = lambda b0: P(f'M {r+30.6} {y1} L {r+27} {y1} C {r+11} {y1} {r} {y1-11} {r} {y1-30} C {r} {b0+20} {r+13} {b0+5} {r+N(34, 33)} {b0}', 112, 45, .45*lean)
    yx, yr, kw, yy = r+N(49, 49), r+N(56.4, 62.4), N(12.5, 14), r+N(87.4, 95.4); ky, by_, kx = N(15, 11.6), N(-10.6, -15), N(11.4, 14.2); ka = yr-kw; w = yy+r; g('ha_ya', w, *hung(yx, hc, ha_, y1, f'270 L {ka} {y1} A {ka} {(y1+ky)/2} {kw} {(y1-ky)/2} 90 -90 A {ka} {(ky+by_)/2} {kx} {(ky-by_)/2} 90 270 C {ka+.62*(yy-ka)} {by_} {yy} {by_+8} {yy} {by_+25} L {yy} 40', 0, .5*lean), hq(N(-27, -30)), S(yy, N(-15, -21)), top=yy, bot=(yy, N(-15, -21)-3*min(1, max(0, (v-6)/4))))          # one stroke that turns twice, as the hand writes it
    vx = r+N(61, 65.6); va_ = N(16.8, 18.2); w = vx+r; g('ha_va', w, *hung(r+N(51, 48), hc, ha_, y1, f'270 L {vx-24} {y1} A {vx-24} {y1-24} 24 24 90 0 L {vx} {N(-10, -17.6)}', 0, .4*lean), hq(N(-24, -28)), ring(vx-va_, N(11.6, 6), va_, N(15, 13.8), N(.95, .88)), rr=8, top=r+N(51, 48), bot=(30, -20))
    # nna: one level stroke, one hook, the second hook hangs under the first
    dx = 2*r+2*na_+N(7, 5); w = dx+2*r+N(73, 81.4); g('na_na', w, no, open_(dx+r+na_, (yn+nb)/2, na_, (yn-nb)/2), *barl(r+na_, r+2*na_-2, yn, dx+r), *barl(dx+r+na_, dx+r+2*na_-2, yn, w-r), L_(dx+r-1, yn+(1-thn)*h/2, dx+r+na_+1, thn), S(w-r), l=6, top=w-r)
    # tta over tta: a true stack
    xc = r+N(31.6, 28.6); xt = r+N(41.4, 38); y1, y3 = N(25.6, 21), N(-20.6, -25.4); up_ = hung(xt, xc, xc-r, y1, '331', 135, .6*lean, al=TT[0], ys=yst); g('tta_tta', xc+xc, *up_, L_(xc-9, y1, xc), P(f'A {xc} {(y1+y3)/2} {xc-r} {(y1-y3)/2} 90 331', None, 135, .6*lean), rr=2, top=xt, bot=(xc, y3-h/2))
    g('tta_ttha', 2*xc, *up_, ring(xc, (y1+y3)/2, xc-r-1, (y1-y3)/2), rr=2, top=xt, bot=(xc, y3-h/2))
    # dda over dda, dda over ddha: one line that turns; every turn has the same height
    k = .94; xd = r+N(45, 43); y2, y4, y6 = N(16.6, 14.4), N(-5.6, -10.4), N(-35, -39); a1 = N(12.6, 11.8); x1 = r+N(7, 9)+a1; a2 = N(20, 19); x2 = r+N(53.4, 53)-a2; w = 2*r+N(53.4, 53); one = (danda(xd, ysd, AL), P(ess(xd, ysd, x1, a1, N(11, 10.4), x2, a2, y2, AL, 5, r-.4, 1.05, 38)[0], 90, 'sq', .5*lean, k))          # two letters, each at its own size, the second hangs from the first
    b1, b3 = (y2-y4)/2, (y4-y6)/2; g('dda_dda', w, *one, P(f'M {x2} {y2} L {x1} {y2} A {x1} {y2-b1} {a1} {b1} 90 270 L {x2-3} {y4} A {x2-3} {y4-b3} {a2+3} {b3} 90 -90 C {x2-.62*a2} {y6} {r+9} {y6+5} {r-.4} {y6+N(17, 15)}', None, 45, .4*lean, k), l=8, rr=6, top=xd, bot=(x2, y6-h/2))
    y6 += 1; xq = r+N(41, 42); qx, qy = N(16.4, 16.4), N(15.4, 14.6); lc = r+N(27, 26); g('dda_ddha', max(w, xq+qx+r), *one, P(f'M {x2} {y2} L {lc} {y2} A {lc} {(y2+y6)/2} {lc-r} {(y2-y6)/2} 90 180 A {lc+4} {(y2+y6)/2} {lc+4-r} {(y2-y6)/2} 180 270 L {xq} {y6}', None, None, (.4*lean, 0, .1, 6, 14), k), ring(xq, y6+qy, qx, qy, k), l=8, rr=6, top=xd, bot=(lc, y6-h/2))
    # ra with u and uu
    x = N(43.5, 49); q = (bend(x, rN, 9), legs(rN, N(52, 56.5))); a = 16+.3*D; b = 17+.1*D; c = x+3+a+1; z = Y(63); ra_ = .58+max(0, 9-v)*0.015; g('ra_u', c+a+r, *q, P(f'M {c-1-.5*a-.866*ra_*a} {z+.866*b-.5*ra_*b} '+ln(c-1-.5*a-.866*ra_*a, z+.866*b-.5*ra_*b, c-1-.5*a, z+.866*b)+f'A {c-1} {z} {a} {b} 120 -40', None, 135, (.3*lean, 4, 30), .94), l=5, rr=8, top=x+1)
    b = 11.5+.35*D; z = Y(62); c = x+3+r*.2+b+4-.98*max(0, 10.4-v); e = c+31+.5*D; g('ra_uu', e+r+1, *q, P(f'A {c} {z} {b} {b} -42 -270 C {c+16} {z+b} {e-4} {z-6} {e} {z-31}', 'sq', 'sq', .35*lean, .92), l=5, rr=5, top=x+1)
    # ---- figures
    n0 = lambda n, w, *q: g(n, w, *q, l=9, rr=9, head=0)
    a = 31+.3*D; n0('zero', 2*a+v, ring(a+r, 43, a, 31))
    y = Y(47); a = 23+.2*D; b = (hi-y)/2; n0('one', max(56+.4*D, a*2+v+3), ring(a+r+2, y+b, a, b), P(f'M {a+r+1.9} {y} L {9+max(0, 1.5*(6.75-v))} {y}', None, 45, 0), legs(y, 51+.3*D, 9+max(0, 1.5*(6.75-v)))); n0('two', 57+.4*D, P(f'A 28 {(hi+y)/2} {25+.2*D} {(hi-y)/2} 142 -90 L 9 {y}', 135, 45, .45*lean), legs(y, 52+.3*D))
    a = 21+.3*D; b = 20.5; c = 34+.3*D; z = h/2+2*b-1; n0('four', 2*c, ring(c, h/2+b-1, a, b), P(f'A {c} {z+28} {29+.2*D} 28 142 398', 135, 45, .55*lean))
    b = 28; f = 15.5; n0('five', 71+.5*D, P(f'M {r} 100 L {r} {f+b} A {r+b} {f+b} {b} {b} 180 270 L {50+.3*D+min(3, .75*r)-(-1.2 if v < 5 else 0)} {f}', 0, 90), P(f'M {50+.3*D} 58 L {50+.3*D} {f+10} C {50+.3*D} {f+1} {57+.4*D} 9 {66+.4*D} 1', 0, 45, leg, .97))
    c = 27+.2*D; f = 9+h/2; y = Y(N(58.6, 61)); hk6 = hook(c, 55+.54*D-N(10.8, 11.4), f, N(15.6, 14.4), 56+.54*D, -9); n0('six', 59+.54*D, P(f'A 26 {(hi+y)/2} {18+.2*D} {(hi-y)/2} 38 270 L 38 {y}', 45, 90), P(f'M 38 {y} L {c} {y} A {c} {(y+f)/2} {c-r-1} {(y-f)/2} 90 270 '+hk6[0], 90, 0, .5*lean), hk6[2])
    a = 33+.4*D; q = 14.5+.46*D; z = 47; n0('seven', 2*a+v, P(f'M {rh} 100 L {rh} {h/2+a-1} A {r+a} {h/2+a-1} {a+ga} {a+gb} 180 270 A {r+a} {z} {a+ga} {z-h/2+1+gb} 270 360 A {r+2*a-q} {z} {q+ga} {q+gb} 0 360', 0, None, .7*lean, thn))
    n0('eight', 63+.3*D, P(f'M {48+.1*D} 98 C {25+.2*D} 82 {r} 57 {r} 34 A {r+28+.1*D} 34 {28+.1*D} {35-h/2} 180 306', 135, 135, .45*lean))
    y = Y(50); a = 22+.2*D; b = (hi-y)/2; c = a+r+2; n0('nine', 57+.7*D, ring(c, y+b, a, b), P(f'A {c} {y+b} {a} {b} 200 270 C {c+N(16, 20)} {y} {49+.62*D} {y-N(16, 21)} {47+.6*D} 0', None, 0, .35*lean, NINE[1]))          # the tail starts just inside the ring, so its lower edge leaves the ring without a bump
    # ---- om, the silent a, the ring of an abbreviation
    y = Y(56); c = 32+.2*D; a = 27+.2*D; b = (y-h/2)/2; k = .97; om = [P(f'A 29 {(hi+y)/2} {19.5+.2*D} {(hi-y)/2} 145 -90 L 18 {y}', 135, 90), P(f'M 18 {y} L {c} {y} A {c} {y-b} {a} {b} 90 -139', 90, 45)]; e = c+a+33+.5*D
    om.append(P(f'M {c+a-.5+.12*D-N(0, 2)} {Y(N(31, 38))} C {c+a+4+.1*D+N(0, 2)} {Y(N(44, 48))} {c+a+N(10, 12)} {Y(52)} {c+a+N(17, 19)} {Y(52)} C {c+a+26} {Y(52)} {e} {Y(43)} {e} {Y(31)} C {e} {Y(20)} {c+a+25} {Y(12.5)} {c+a+16} {Y(11.5)}', None, 'sq', .3*lean, .95)); mx = c+a+16+.35*D; my = 87+.2*D
    moon = lambda x, y, a, k: P(f'A {x} {y+a} {a} {a} 194 346', 0, 0, 0, k); g('om', e+r, *om, moon(mx, my, 16+.3*D, .9), ('gem', mx, my+20+gd*.6+.3*D, gd*.9), l=8.5, rr=8.5, head=0)
    y = Y(56); g('avagraha', 60+.5*D, P(f'M {53+.4*D} {hi} L 29 {hi} A 29 {(hi+y)/2} 21 {(hi-y)/2} 90 270 L {34+.4*D} {y} A {34+.4*D} {(y+h/2)/2} {25.5} {(y-h/2)/2} 90 -138', 90, 45, .55*lean), rr=8.5, head=0); a = 13+.3*D; g('abbr', 2*a+v*.9, ring(a+r*.9, Y(48), a, a, N(.9, .74)), l=8.5, rr=8.5, head=0)
    # ---- the signs that stand on the line
    g('aaMatra', v, S(r), l=12, top=r); g('danda', v, S(r, 0, 100), l=25, head=0, top=r); g('ddanda', 2*v+16, S(r, 0, 100), S(r+v+15, 0, 100), l=25, head=0, top=r)
    kv = (.98-.14*hv, .98-.06*hv); ii = (18+.3*D); th = 139-h*kv[1]/2; b = 19+.1*D; g('iiMatra', v, S(r), P(f'M {r} 95 L {r} {th-b} A {r-ii} {th-b} {ii} {b} 0 180 L {r-2*ii} {th-b-4}', None, 0, .35*lean, kv), l=12, top=r)
    ho = 100-min(3, .55*hd); up_ = .03*D-.336*max(0, 10.5-v); FL = -39-.5*D; A = lambda dx: P(f'M {-33+dx} {139.5-up_} C {-16.5+dx} 132 {-3.4+dx} 116 {dx} {ho}', 45, 0, .35*lean, kv); g('oMatra', v, S(r), A(r), l=12, top=r)
    k2 = (.91-.13*hv, .93-.10*hv); B2 = lambda dx: (P(f'M {-22+dx} {144-up_} C {-9+dx} {133-.7*up_} {1.4+dx} 115.5 {2+dx} {ho}', 45, 0, .3*lean, k2), P(f'M {-44+dx} {124} C {-29+dx} 121 {-12+dx} 110 {-1+dx} {ho}', 45, 0, .3*lean, k2)); g('auMatra', v, S(r), *B2(r), l=12, top=r); g('oCandra', v, S(r), moon(r, 108+.17*D, 24+.02*D, .92-.06*max(0, hv)), l=12, top=r); g('visarga', 2*gd, ('gem', gd, 23, gd), ('gem', gd, 68, gd), l=11, rr=10, head=0)
    def iM(L):
        """a stem and one arch that comes down over the upright of the letter it belongs to, whatever the way"""
        L -= r; a = L*.43; b = L-a-1; u = N(143, 145.5)-h*kv[1]/2; c = u-33+h*.2; e = 22; return dict(w=v, q=[S(r), P(f'M {r} 95 L {r} {c} A {r+a} {c} {a} {u-c} 180 90 A {r+a} {c} {b} {u-c} 90 {e}', None, 45, .45*lean, kv)], l=12, r=12, head=(None, None), top=None, bot=None, x0=0)
    # ---- the signs above and below: they stand on x = 0, the middle of the upright they belong to
    m = lambda n, *q: G.__setitem__(n, dict(q=list(q), mark=1)); m('eMatra', A(0)); m('aiMatra', *B2(0)); y0 = 100+2*gd; ge = gd*(1.05-.1*hv); ga = 1.08*gd; m('anusvara', ('gem', 0, 100+N(12.6, 13.4)+ga, ga)); xe = ge+r+4; m('anusvara.e', ('gem', xe, y0+4, ge)); m('anusvara.m', ('gem', xe-3, y0+4, ge)); m('anusvara.a', ('gem', xe-.5*hv, y0+4, ge))
    RP = 17+.22*D, N(20, 21); kr = (kv[0], min(kv[1], hd/h)); hb = 100-h*kr[1]/2; hk = lambda x, a, b, e=42: P(f'M {x+5} {hb} L {x} {hb} A {x} {hb+b} {a} {b} 270 {e}', 90, 45, .5*lean, kr); m('reph', hk(0, *RP)); m('reph.i', hk(10, *RP)); m('reph.k', hk(2, 12.4+.4*D, 15.4+.1*D))
    a = 13.4+.6*D; b = 16.6+.1*D; ft = 100-.5*hd; m('reph.m', P(f'M {-r*.6} {ft} L {-r*.6} 112 A {a-r*.6} 112 {a} {b} 180 42', 0, 45, .3*lean, (.95-.2*hv, .95-.17*hv))); a = 15.6+.6*D-.28*r; x = .08*r; m('reph.ii', P(f'M {x} {ft} L {x} 111.5 A {a+x} 111.5 {a} {18+.1*D} 180 42', 0, 45, .35*lean, kv))          # both stand in the headline. After the long i the hook grows out of the upright itself, so that no step shows beside it
    rt = dict(reph=RP[0], **{'reph.k': 2+12.4+.4*D, 'reph.m': 2*(13.4+.6*D)-r*.6})
    for n, k in ('anusvara.r', 'reph.m'), ('anusvara.k', 'reph.k'), ('anusvara.i', 'reph'): m(n, ('gem', rt[k]*(.94 if k != 'reph.m' else .97)+r*.8+2.2+ge, y0+4, ge))
    gn = ge*NEST[1]; gp = NEST[0]*N(7.2, 5.6); a = gn+gp+r*kv[0]; tn = 100+2*gn+1.7*gp+h*kv[1]/2; yn = 100+gn+.85*gp
    cn, bn = (tn+hb)/2, (tn-hb)/2; x = a-r*.95; m('reph.p', P(f'M {x+1} {hb} L {x} {hb} A {x} {cn} {a} {bn} 270 {NEST[2]}', 90, 45, .5*lean, kr)); m('anusvara.k', ('gem', x+NEST[3]*gp, yn, gn))          # it curls up from the headline
    x = a; m('reph.n', P(f'M {x-a} 97 L {x-a} {cn-2} A {x} {cn-2} {a} {bn+2} 180 {NEST[2]}', 0, 45, .4*lean, kv)); m('anusvara.r', ('gem', x+NEST[3]*gp, yn, gn))          # after a sign that comes from the left it stands on the upright
    tu = min(3, h*kv[1]/2-.2); a = (tu-FL-h*kv[1]/2)/2; m('uMatra', P(f'A -1 {-a+tu} {a} {a} 143 -90 C {-11} {-2*a+tu} {-25.5} {-2*a+tu+4.4} {-36.5} {-2*a+tu+13.8}', 135, 45, .45*lean, kv)); a = (3-FL-h*kv[1]/2)/2; m('uMatra.r', P(f'M 0 6 C {.6*a} 4 {a} {-a*.45} {a} {-a+2} A 0 {-a+3} {a} {a} 0 -90 C {-11} {-2*a+3} {-25} {-2*a+7} {-35} {-2*a+16}'.replace(f'{a} {-a+2} A', f'{a} {-a+3} A'), 90, 45, .45*lean, kv))
    KW = (.97-.16*hv, .95-.2*hv); tk = lambda x: min(3, h*KW[1]/2-.2) if x < 0 else 3; ak = lambda x: (tk(x)-FL-h*KW[1]/2)/2; us = 5.2*hv; uu = lambda x, s=0: P(f'A {x} {-ak(x)+tk(x)} {ak(x)} {ak(x)} -62 -270 C {x+(1.35-.05*s)*ak(x)} {tk(x)} {x+34.5-1.15*s} {-12} {x+39-s} {FL+3}', 'sq', 0, .45*lean, KW); m('uuMatra', uu(-1-1.5*hv, us)); m('uuMatra.r', uu(4+.4*v))
    tr = h*KW[1]/2; ar = (tr-FL-tr)/2; ri = lambda x, d='': P(d+f'A {x} {-ak(x)+tk(x)} {ak(x)} {ak(x)} 90 315', 0 if d else 'sq', 135, .45*lean, KW); m('riMatra', P(f'M 0 {tr} L -1 {tr} A -1 {tr-ar} {ar} {ar} 90 315', 90, 135, .45*lean, KW)); m('riMatra.r', ri(2+.3*v)); Hc_ = N(36, 40); kd_ = (.94-.2*hv, .94-.17*hv); kc_ = (kv[0]*.93, kv[1]*.9); ct_ = -h*kd_[1]/2; ac_ = (Hc_-h*kd_[1])/2; xc_ = -4
    m('uuMatra.d', P(f'A {xc_} {ct_-ac_} {ac_} {ac_} -62 -270 C {xc_+1.4*ac_} {ct_} {xc_+31} {ct_-.33*Hc_} {xc_+35} {-Hc_+3}', 'sq', 0, .45*lean, kd_)); m('riMatra.d', P(f'A {xc_+3} {ct_-ac_} {ac_} {ac_} 90 312', 'sq', 'sq', .45*lean, kd_))
    cu_ = -h*kc_[1]/2; au_ = (Hc_-h*kc_[1])/2; m('uMatra.d', P(f'A 0 {cu_-au_} {au_} {au_} 143 -90 C {-10} {cu_-2*au_} {-20.5} {cu_-2*au_+4.2} {-28.5} {cu_-2*au_+11.4}', 135, 45, .45*lean, kc_)); gs_ = gd*N(.94, .82); m('nukta.d', ('gem', 0, -gs_, gs_)); a = 11.5+.3*D; b = 11+.1*D; k = (.86-.26*hv, .86-.26*hv); m('rriMatra', P(f'A -1 {3-b} {a} {b} 90 270 L 10 {3-2*b}', 'sq', 90, .3*lean, k), P(f'M 10 {3-2*b} L 0 {3-2*b} A 0 {3-3*b-1} {a+1.5} {b+1} 90 315', 90, 135, .3*lean, k))
    for n, two in ('liMatra', 0), ('lliMatra', 1):          # the same letter, small, under the line
        q, tp, w = li(two, k=1, o=1.5+.7*D); z = .62; m(n, *[(p[0], small(p[1], z, -tp*z, -6-U*z), *p[2:5], .74-.14*hv) for p in q])
    m('udatta', ('box', -r*.75, 108, r*.75, 130)); m('anudatta', ('box', -19, -8-h*.8, 19, -8)); m('candra', moon(0, 107, 22+.1*D, .9-.2*hv)); mk_ = .98-.16*hv; ym = 100+N(6, 5.4)+h*mk_/2; am = 23+.2*D; m('candrabindu', moon(0, ym, am, mk_), ('gem', 0, ym+am+gd*N(.5, .3), gd*.94))
    a = 13.5+.35*D; p1 = gd*(.76-.06*hv); sb = lambda x, y: (moon(x+a+r*.5, y, a, .78-.2*hv), ('gem', x+a+r*.5, y+a+3+p1*.7, p1)); m('candrabindu.e', *sb(r+3, 109))
    for n, k in ('candrabindu.r', 'reph'), ('candrabindu.q', 'reph.m'), ('candrabindu.k', 'reph.k'): m(n, *sb(rt[k]+r*.6+2, 109))
    m('anusvara.c', ('gem', 0, 107+22+.35*D+gd*.55, gd*.88)); m('candrabindu.c', *sb(-a-r*.5, 107+17+.2*D)); m('nukta', ('gem', 0, -4.5-gd, gd))
    kh = 1.-.12*hv; dn = 31+.6*D-.35*v*kh; h0 = 1.6+.6*hv+.354*v*kh; m('halant', P(f'M -2 {-h0} L {-2+dn+5-h0} {-5-dn}', 'sq', 'sq', 0, kh)); m('halant.d', P(f'M -2 -17 L {-2+dn} {-17-dn}', 'sq', 'sq', 0, kh))
    UNDER = {'floor': (4.0, 4.0), 'k': (0.97, 0.13, 0.97, 0.22)}
    KU = KW
    def under(n, new, tx, ty, xe, ye, yb):          # n: the letter; its tail starts at tx ty and would end at xe ye; yb: the lower edge of its bowl
        z = G[n]; q = z['q'][:-1] if n not in ('da_ra', *DEEP) else [y for i, y in enumerate(z['q']) if i != 2]; up3 = N(4.4, 3.6)*(n in DEEP); fl = min(FL+N(2, 0), yb-N(42, 47)+up3); lo_ = fl+h*KU[1]/2; tp_ = yb+up3-N(9.6, 9.6)-h*KU[1]/2-(N(6.5, 3) if n == 'da_ra' else 0)
        if n == 'da_ra': q = q[:-1]+[P(f'M {48+.2*D} {yr0} C {42.6+.2*D} {db-3.2} {36+.1*D} {db-10.6} {29} {db-16.6}', None, 'sq', None, .92)]          # with a sign below, the leg of ra is a little shorter
        def meet(o, X, Y_):          # the bowl ends exactly on the tail it runs into
            t = o[1].split() if o[0] == 'pen' else []
            return (o[0], ' '.join(t[:-2]+[repr(tx+(ty-float(t[-1]))*(X-tx)/(ty-Y_)), t[-1]]), *o[2:]) if t and t[-3] == 'L' and abs(float(t[-1])-h/2-yb) < .01 else o
        put = lambda e, *w, more=0, to=None: G.__setitem__(new+e, dict(z, q=[*(q if to is None else [meet(o, *to) for o in q]), *w], top=z['top'], bot=None, w=z['w']+more))
        kq = tuple(p+(q_-p)*hv for p, q_ in zip(kv, KU)); gu, fu, th = N(8.8, 9.6)-up3+(4 if n == 'da_ra' else 0), fl-3.4*hv, math.radians(N(66, 70)); tu_ = yb-gu-h*kq[1]/2; bu = max((tu_-fu-h*kq[1]/2)/2, (v*kq[0]/2+6.4*hv)/(1+.14*hv)); au_ = bu*(1+.14*hv); cy_ = tu_-bu; yt = cy_+bu*math.sin(th); xt = tx+(ty-yt)*(xe-N(0, 4.5)-tx)/(ty-ye); cx_ = xt-au_*math.cos(th)
        uf = N(0, 1.8); put('_u', P(f'M {tx} {ty+.8} L {tx} {ty} C {tx} {ty-.36*(ty-yt)} {xt-.30*(xt-tx)} {yt+.36*(ty-yt)} {xt} {yt}', 'sq', 0, leg, 1), P(f'A {cx_} {cy_} {au_} {bu} {143-6*hv} -90 C {cx_-.5*au_} {cy_-bu} {cx_-1.13*au_} {cy_-.75*bu} {cx_-1.57*au_} {cy_-.34*bu}', 135, 45, .45*lean, kq), more=N(.7, .6), to=(xt, yt))
        xe_ = xe-N(0, 4.5); sl = (xe_-tx)/(ty-ye); yl = fl+N(7.5, 6); xl = xe_+(ye-yl)*sl*1.06; uf = N(0, 1.8); long_ = P(f'M {tx} {ty+.8} L {tx} {ty} C {tx} {ty-(ty-yl)*.26} {tx+(xl-tx)*.46} {ty-(ty-yl)*.56} {xl} {yl}', 'sq', 'sq', leg, 1)
        b2 = (tp_-lo_)/2; a2 = b2*1.04; xj = tx+(ty-tp_)*sl*N(.92, .8); T_ = ty-tp_
        short_ = lambda y1, e: P(f'M {tx} {ty+.8} L {tx} {ty} C {tx} {ty-.34*T_} {xj-.30*(xj-tx)} {tp_+.32*T_} {xj} {y1}', 'sq', e, leg, 1)
        cx2 = xj-a2*N(.62, .52); cy2 = lo_+b2; yl = fl+N(2.4, 2)
        put('_uu', short_(tp_-max(0, 7.4-v)*.26, 'sq'), P(f'A {cx2} {cy2} {a2} {b2} {N(-54, -70)} -270 C {cx2+1.22*a2} {tp_} {cx2+1.80*a2} {tp_-.40*(tp_-yl)} {cx2+2.02*a2} {yl}', 'sq', 0, .45*lean, KU), more=N(.7, .6), to=(xj, tp_))
        cx2 = xj-a2*N(.70, .62); put('_ri', short_(tp_-h*KU[1]/2, 0), P(f'M {xj} {tp_} L {cx2} {tp_} A {cx2} {cy2} {a2} {b2} 90 {N(318, 312)}', 'sq', 135, .45*lean, KU), more=N(.7, .6), to=(xj, tp_))
    w = N(66, 74); db = N(17.8, 17.4); tx = N(45.5, 48); te = N(62.5, 69); under('da', 'da', *hk_[1], te, 0, db-h/2)
    F2 = N(7.2, 6.6); under('da_da', 'da_da', *hk2[1], r+N(51, 55), -9, F2-h/2); dx = N(39.4, 41.6); under('da_ra', 'da_ra', *hkr[1], te, 4, db+4-h/2)
    # ---- ra under a letter: a stroke that falls to the left from the foot of the upright, or a roof under a letter that has none
    lo = lambda x, y=17, k=1.: P(f'M {x} {y} C {x-8*k} {y-7.6*k} {x-17.5*k} {y-18*k} {x-(27+.3*D)*k} {y-(28+.3*D)*k}', None, 'sq', None, .92-.06*hv)
    rf = lambda x, y: (P(f'M {x} {y} C {x+6} {y-5} {x+13} {y-12} {x+21+.4*D} {y-20-.4*D}', None, 'sq', 0, .88-.12*hv), P(f'M {x} {y} C {x-6} {y-5} {x-13} {y-12} {x-21-.4*D} {y-20-.4*D}', None, 'sq', 0, .88-.12*hv))
    brushed(locals()); meet(locals(), written(locals()))
    return G, iM, lo, rf, bot, top, vs
NEST = 1., .9, 50, .35          # the dot inside the hook of reph: air round it, its size, where the hook ends, how far it stands to the right
def small(d, z, dx, dy):
    """the same path, smaller"""
    t = d.split(); o = []; i = 0
    while i < len(t):
        if t[i].isalpha(): op = t[i]; o.append(op); i += 1; continue
        if op == 'A': a = [float(x) for x in t[i:i+6]]; o += [a[0]*z+dx, a[1]*z+dy, a[2]*z, a[3]*z, a[4], a[5]]; i += 6
        else: o += [float(t[i])*z+dx, float(t[i+1])*z+dy]; i += 2
    return ' '.join(map(str, o))
def brushed(e):
    """i and jha come straight from the hand: one form for both, with the waist and the round belly of the written letter"""
    N, g, H, foot_, S, L_, r, rs, X, wy_, half, reach = (e[k] for k in 'N g H foot_ S L_ r rs wx_ wy_ half reach'.split()); up = X(87)+rs-r
    W = 1.16; W_ = lambda x: 6+(x-6)*W; wide = lambda t: re.sub(r'(-?[\d.]+),(-?[\d.]+)', lambda m: f'{W_(float(m[1])):.2f},{m[2]}', t)          # both bowls 16 percent wider than the first drawing: as wide as readers know them
    q = (*foot_(W_(43), 76, 12.5, wide('12,62 v 21,48.2 > 37.5,50.4 > 54,33.5 v 31,17 < 7,27 @140'), 45, l=.3*e['lean']), H(wide('7,27 @-40 50,-12.6/46.6,-9.8 @-41'), 45, 45, .3*e['lean']))
    bar = X(W_(37.5)); g('i', X(W_(54)), *q, l=6, rr=6, top=X(W_(43)), bot=(X(W_(48)), -12)); g('jha', up+rs, *q, L_(bar, wy_(50.4), up), S(up), l=6, top=up); up2 = up+N(3.5, 11); g('jha.wide', up2+rs, *q, L_(bar, wy_(50.4), up2), S(up2), l=6, top=up2)          # jhra: the small leg needs its own room beside the belly
    y = wy_(N(56.5, 60.5)); hi = 100-e['h']/2; cx = X(27.5); D = e['D']; P = e['P']; e['n0']('three', 58+.5*D, P(f'A {cx} {(hi+y)/2} {20+.2*D} {(hi-y)/2} 145 -90 L {X(19)} {y}', 135, 90), H('19,56.5/19,60.5 > 29,56.5/29,60.5 > 52,35.5/53,37 v 30,14.5/30,14.5 < 8.5,26/8.5,26.5 @140', 90, 45, .3*e['lean']), H('8.5,26/8.5,26.5 @-40 51,-11 @-41', 45, 45, .3*e['lean']))
    for f in ('jha.h', 'jha.s.h'): half(f, *q, L_(bar, wy_(50.4), X(W_(54))+r+reach))

import re, math, numpy as np
def written(e):
    """letters and figures whose build follows the way they are written in every established Hindi type: where the hand falls, turns and lifts"""
    N, D, Y, g, n0, P, H, S, L_, r, h, v, rs, hi, lean, leg, hang, hook, danda, ring, knob, barl, rad = (e[k] for k in 'N D Y g n0 P H S L_ r h v rs hi lean leg hang hook danda ring knob barl rad'.split())
    # e: the stem does not curl up, it falls away to the right and drops at its end
    w = 2*r+N(52.5, 53.6); q = N(17, 17.4); g('e', w+4, H('6,94.8 v -6,54/6,58 v 63,-14/64,-14 v', 0, 0, .45*lean), P(f'M {w-r} 99 L {w-r} {N(71, 70)} A {w-r-q} {N(71, 70)} {q} {q} 0 -128', 0, 45), l=11, rr=9, top=w-r, bot=(48, 0))
    # u, uu: a round upper bowl under the headline, as in three, and a wider one below it; the second arm of uu springs out of the lower bowl in an arch
    y2 = Y(59.5); uw = 2*r+N(57.5, 57); ux = r+N(31, 31); ub = N(6, 9.4); low3 = e['low3']; ua = N(18, 18); ut = y2+2*(100-.62*e['hd']-y2)/(1+math.sin(rad(62))); uc = r+N(47, 44.6)-ua; xu = uc+ua*.4; us = (y2+ut)/2
    uq = (P(f'A {uc} {us} {ua} {(ut-y2)/2} 62 -90 L {N(22, 23.5)} {y2}', 0, 90), P(f'M {N(22, 23.5)} {y2} L {ux} {y2} '+low3(ux, uw-r-ux, ub, y2), 90, 0)); g('u', uw, *uq, l=5, rr=7, top=xu, bot=(32, 0))
    ma, mt, mb = N(19, 20.6), N(56.4, 52.6), N(9, 9.6); my, mr = (mt+mb)/2, (mt-mb)/2; sy = my+N(7, 6); sx = ux+(uw-r-ux)*math.sqrt(1-((sy-(y2+ub)/2)/((y2-ub)/2))**2)+.21*v; t0 = 180-math.degrees(math.asin((sy-my)/mr)); mx = sx-ma*math.cos(rad(t0)); f = mx+ma; g('uu', f+r, *uq, P(f'A {mx} {my} {ma} {mr} {t0} {N(-56, -54)}', None, 135, 0, N(1, .92)), l=5, rr=7, top=xu, bot=(32, 0))
    # ri: the sign has its own room beside the upright: the bar rises into a hook, the neck falls out of it to the right, its end cut at 45 degrees, and a round ring opens from there
    x = r+N(62, 66); yb = N(52.5, 50); b = N(16.7, 14.4); kr_ = N(1, .84); hx = x+N(38, 50); xj = hx+N(12, 11); tp = N(32.6, 29.6); lo = N(2.6, 1.6); b2 = (tp-lo)/2; a2 = N(16.6, 20); c2 = xj-N(8.6, 10.6); T = yb+b-tp; hk = hook(hx-N(15, 16), hx, yb, b, xj, tp)
    q = [z for z in e['G']['ri']['q'][:3]]; g('ri', xj+N(5.4, 8)+r, *q, P(f'M {x} {yb} L {hx-N(15, 16)} {yb} '+hk[0], None, 0), P(f'M {hx} {yb+b-1.2} C {hx} {yb+b-.40*T} {xj-.42*(xj-hx)} {tp+.34*T} {xj} {tp-h/2*kr_}', math.degrees(math.atan(1.9/r)), 0, leg, N(1, .92)), P(f'M {xj-N(1, 3)} {tp} L {c2} {tp} A {c2} {tp-b2} {a2} {b2} 90 {N(316, 314)}', 'sq', 135, .3*lean, kr_), l=7, rr=8, top=x)
    # rri: the same sign as in ri, with two bowls
    tp = N(41.6, 38.6); lo = N(-9, -11.4); b3 = (tp-lo-1.6)/4; a3 = N(12.8, 15.8); kq = N(.9, .72); c3 = xj-N(6.4, 8.6); T = yb+b-tp; hk = hook(hx-N(15, 16), hx, yb, b, xj, tp); xo = c3+N(13.6, 16)
    g('rri', max(xj, c3+a3*.86+2)+N(6.4, 8.6)+r, *q, P(f'M {x} {yb} L {hx-N(15, 16)} {yb} '+hk[0], None, 0), P(f'M {hx} {yb+b-1.2} C {hx} {yb+b-.40*T} {xj-.42*(xj-hx)} {tp+.34*T} {xj} {tp-h/2*kq}', math.degrees(math.atan(1.9/r)), 0, leg, N(1, .92)), P(f'M {xj-N(1, 3)} {tp} L {c3} {tp} A {c3} {tp-b3} {a3} {b3} 90 270 L {xo} {tp-2*b3}', 'sq', 90, .3*lean, kq), P(f'M {xo} {tp-2*b3} L {c3} {tp-2*b3} A {c3} {lo+b3+.8} {a3+N(2, 1.6)} {b3+.8} 90 {N(318, 316)}', 90, 135, .3*lean, kq), l=7, rr=7, top=x)
    # tta_tta, tta_ttha: the second letter hangs from the first by its own short upright
    AT = TT[0]; ys = lambda yt: yt+v*math.tan(rad(AT))-(h+(v-h)*math.sin(rad(AT))**2)/2/math.cos(rad(AT)); ysa = ys(N(75.8, 71.6)); xt = r+N(42.2, 38.5); xc = r+N(31.8, 28.4); y1, y3 = N(33.4, 31), N(-24.4, -29.6); ysb = ys(N(19.6, 14.6))
    up = e['hung'](xt, xc, xc-r, y1, '331', 135, .6*lean, al=AT, ys=ysa); st = lambda y: ('box', xt-r, y, xt+r, y1+1.4)
    g('tta_tta', xc+xc, *up, st(ysb-r*math.tan(rad(AT))), P(hang(xt, ysb, AT, xc, xc-r, y3)[0]+'332', 90, 135, .6*lean), rr=2, top=xt, bot=(xc, y3-h/2))
    ra = N(27, 26.4); yt = N(14.6, 8); g('tta_ttha', 2*xc, *up, *e['ringed'](xc, ra, xt, yt+N(5.6, 6.4), y3, y1+1.4), rr=2, top=xt, bot=(xc, y3-h/2))
    # dda, nga: a small turn, a level stroke as in ha, a wide belly whose left end rises
    AL, ysd = e['AL'], e['ysd']; xd = r+N(50, 49.4); w = 2*r+N(62, 63); a1 = N(15, 14.4); a2 = N(22, 22); y2, yb = N(42.6, 40), N(5.6, 7.6); x2 = w-r-a2; b2 = (y2-yb)/2; xe, ye = r-.4, yb+N(1.34, 1.24)*b2; k2 = .33*math.hypot(x2-xe, ye-yb); ps = rad(N(48, 42)); ex, ey = xe+k2*math.cos(ps), ye-k2*math.sin(ps); d1 = math.sqrt(max(1, 2/3*(ey-yb)/(b2/a2**2)))
    q = (danda(xd, ysd, AL), P(hang(xd, ysd, AL, r+N(9.6, 11)+a1, a1, y2)[0]+f'270 L {x2} {y2} A {x2} {y2-b2} {a2} {b2} 90 -90 C {x2-d1} {yb} {ex} {ey} {xe} {ye}', 90, 45))
    g('dda', w, *q, l=7, rr=6, top=xd, bot=(x2, yb-h/2-.4)); gd = e['gd']; xg = r+N(78, 86.6); g('nga', xg+gd, *q, ('gem', xg, N(54, 52), gd*.95), l=7, rr=5, top=xd, bot=(x2, yb-h/2-.4))
    # dva, ddha: the bowl of da with its hook and leg, under it the loop of va, which runs up into the leg; dha adds its first stroke at the left, clear of the bowl
    yst, AT = e['yst'], TT[0]; yv, bv, vb = N(30.5, 28.5), N(16.4, 15.6), N(-8.6, -12.4); ra, rb, kv_ = N(22.4, 23.6), (yv-vb)/2, N(1, .94); yv_ = yv-h*(1-kv_)/2; rb = (yv_-vb)/2; rx, ry = r+N(24.6, 23.6), (yv_+vb)/2; W_ = N(72, 86)
    rx_, ry_, ra_ = rx, ry, ra; TAIL = {}; RQ = N(294, 300)          # how far round the ring goes before it leaves for the leg
    def deep(dx, *more, rx=rx, ry=ry):
        xd, xc, xh = dx+r+N(45.4, 45), dx+r+N(24.6, 23.6), dx+N(52, 61.4); hk = hook(xc, xh, yv, bv, dx+N(69.4, 82), N(-6, -8)); Z = yv+bv; xe, ye = dx+N(69.4, 82), N(-6, -8); LL = Z-ye; at = lambda t: ((1-t)**3*xh+3*(1-t)**2*t*xh+3*(1-t)*t*t*(xh+.42*(xe-xh))+t**3*xe, (1-t)**3*Z+3*(1-t)**2*t*(Z-.40*LL)+3*(1-t)*t*t*(ye+.36*LL)+t**3*ye); tx, ty = at(.22); q = rad(RQ); ax, ay = dx+rx+ra*math.cos(q), ry+rb*math.sin(q); iy = (tx-ax)*rb*math.cos(q)/(-ra*math.sin(q))
        TAIL[dx > 0] = (*hk[1], xe, ye, vb-h/2)
        ts_ = N(1, 0)*(at(.23)[0]-at(.21)[0])/(at(.21)[1]-at(.23)[1])          # the way the loop runs into the leg; it ends a little inside the bowl, so no white point stays beside it
        return danda(xd, yst, AT), P(hang(xd, yst, AT, xc, xc-dx-r, yv)[0]+'270 '+hk[0], 90, 0), hk[2], P(f'A {dx+rx} {ry} {ra} {rb} 90 {RQ} C {ax+.62*(tx-ax)} {ay+.62*iy} {tx+ts_*.62*(ty-ay-iy)} {ty-.62*(ty-ay-iy)} {tx} {ty} L {tx-.4*ts_} {ty+.4}', 'sq', None, .3*lean, kv_), *more          # the loop is one stroke: it starts under the bowl, goes round and runs up into the leg, so no white triangle is left between bowl, ring and leg
    g('da_va', W_, *deep(0), rr=2, top=r+N(45.4, 45), bot=(N(58, 66), -9))
    dx = N(27, 34); a, a_ = N(14, 15), N(15, 16); yf = N(9.6, 8.4); q = rad(N(151, 143)); ex, ey = dx+rx+ra*math.cos(q), ry+rb*math.sin(q)
    g('da_dha', dx+W_, *deep(dx, P(f'M {r+N(2.4, 2)} {N(47, 45)} C {r+N(.8, .7)} {N(42, 40)} {r} {N(37, 35)} {r} {yf+a_} A {r+a} {yf+a_} {a} {a_} 180 270 C {r+a+N(8.6, 8)} {yf} {ex-N(4.2, 3)} {ey-N(6.4, 3.3)} {ex+N(0, 3.4)} {ey+N(0, 3.4)}', 0, None, .4*lean, N(1, .92))), rr=2, top=dx+r+N(45.4, 45), bot=(dx+N(58, 66), -9))
    for n in ('da_va', 'da_dha'): e['under'](n, n, *TAIL[n == 'da_dha'])          # with a sign the leg runs on into it, as in du
    # dma: everything stands on the line
    y2 = N(46.6, 44.4); xd = r+N(38, 35.6); mb, ml = N(29, 24.6), N(2.6, 0); ka = N(17.4, 19.8); mk = r+N(40.2, 41.4); a = max(8, r+2.5); w = 2*r+N(74.8, 81); rh = e['rh']; z = N(15, 15)
    g('da_ma', w, *e['hung'](xd, r+z, z, y2, f'270 L {mk-a} {y2} A {mk-a} {y2-a} {a} {a} 90 0 L {mk} {mb}', 0), ('box', mk+r-2*rh, (mb+ml)/2, mk+r, mb+.3), e['plug'](mk, mb, ka, (mb-ml)/2, mk+r-2*rh), knob(mk-ka, (mb+ml)/2, ka, (mb-ml)/2), *barl(mk-ka, mk, mb, w-r), S(w-r), top=w-r)
    # hra: the belly of ha grows round and the leg of ra leaves its inside at 45 degrees, parallel to the cut of the end
    G = e['G']; d0, a0, l0 = G['ha']['q']; pre = a0[1].split('270 L')[0]; y1 = float(a0[1].split('270 L')[1].split()[1]); w = N(71, 89); rx, ry = N(20.6, 24), N(17.6, 17); cx, cy = w-r-rx, y1-ry; q = rad(N(43, 57)); sx, sy = cx+(rx-1)*math.cos(q), cy+(ry-1)*math.sin(q); l = N(20.4, 24); yb = N(-12.6, -15); r3 = N(28, 34)
    g('ha_ra', w, d0, P(pre+f'270 L {cx} {y1} A {cx} {cy} {rx} {ry} 90 {N(-50, -50)}', 90, 135), P(f'M {sx} {sy} L {sx-l} {sy-l}', None, 135, .05, N(.86, .66)), P(f'M {r+r3+2} {y1} L {r+r3} {y1} A {r+r3} {(y1+yb)/2} {r3} {(y1-yb)/2} 90 {N(312, 308)}', None, 135), rr=6, top=G['ha']['top'], bot=(r+N(27, 32), yb-h/2))
    # five: a round belly that rises into a hook, the neck falls out of it. eight: a straight fall into a round. nine: the tail leaves the ring at its left and falls to the right
    c = r+N(22.4, 23); xh = r+N(47, 51); yb = N(40.6, 38.4); b = N(20.6, 17.6); bl = N(29, 27); hk = hook(c, xh, yb, b, xh+N(14, 16), 0); n0('five', xh+N(17, 20), P(f'M {r+N(11.4, 9)} 100 C {r+N(4.4, 3.4)} {N(92, 91)} {r} {N(82, 79)} {r} {yb+bl} A {c} {yb+bl} {c-r} {bl} 180 270 '+hk[0], 0, 0, .3*lean), hk[2])
    n0('eight', 70+.4*D, H('62,97/61,96 @-128 6,30/6,32 v 33,6/34,6 > 62,20/64,20 @44', 135, 135, .45*lean))
    y = Y(51); a = 22+.2*D; b = (hi-y)/2; c = a+r+2; q = rad(222); px, py = c+a*math.cos(q), y+b+b*math.sin(q); u, z = -a*math.sin(q), b*math.cos(q); n = math.hypot(u, z); xe = c+N(23, 24); l = .52*math.hypot(xe-px, py)
    px, py = c+(a+.06*v)*math.cos(q), y+b+(b+.06*h)*math.sin(q); n0('nine', max(xe+r, c+a+r), ring(c, y+b, a, b), P(f'A {c} {y+b} {a+.06*v} {b+.06*h} 172 222 C {px+l*u/n} {py+l*z/n} {xe} {N(19, 20)} {xe} 0', None, 0, .3*lean, (.9, .9)))          # the tail is a little lighter than the ring and lies on its outer edge, so it never shows inside the ring
    # om: the right part has room to swing
    y = Y(56); o = 59+.4*D; q = e['G']['om']['q'][:2]; k = 19+.3*D; gd = e['gd']; a = N(23.4, 26); ot, of = Y(N(61, 60)), Y(N(9, 11)); my_, mr = (ot+of)/2, (ot-of)/2; sy = my_+N(8, 7); c_, a_, b_ = 32+.2*D, 27+.2*D, (y-h/2)/2; sx = c_+a_*math.sqrt(1-((sy-(y-b_))/b_)**2)+.26*v; t0 = 180-math.degrees(math.asin((sy-my_)/mr)); cx = sx-a*math.cos(rad(t0)); mx = o+N(17, 22); my = 88+.2*D
    g('om', cx+a+r, *q, P(f'A {cx} {my_} {a} {mr} {t0} -90 L {cx-N(3, 2)} {of}', None, 'sq', .4*lean, N(1, .92)), e['moon'](mx, my, k, .9), ('gem', mx, my+20+gd*.6+.3*D, gd*.9), l=8.5, rr=8.5, head=0)
    # the long i: its arch is a wide round, not a small hook
    kv = e['kv']; bw, cw = N(42, 45), N(19.5, 25); th = N(143, 146.5)-h*kv[1]/2; b1 = N(35, 34); b2 = N(16.4, 16.3); g('iiMatra', v, S(r), P(f'M {r} 95 L {r} {th-b1} A {r-bw} {th-b1} {bw} {b1} 0 90 A {r-bw} {th-b2} {cw} {b2} 90 {N(222, 222)}', None, 45, .35*lean, kv), l=12, top=r)
    return dict(deep=deep, TAIL=TAIL, ysa=ysa, ra=ra_, rb=rb, rx=rx_, ry=ry_, yv=yv, bv=bv)
