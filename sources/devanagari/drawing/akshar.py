"""Vikarna for Hindi: every letter as the path of a hand, in hundredths of the height. The line is 0, the top of the headline 100.
One circle makes the round letters; the pen (kalam.py) is thick where a stroke falls and thin where it rises, as in the English.

The paths below define Vikarna’s Devanagari letterforms. The design team used Poppins as a visual reference.
Poppins reference credit: Copyright 2020 The Poppins Project Authors (https://github.com/itfoundry/Poppins),
under the SIL Open Font License 1.1."""
import math
R2 = 2**.5
NINE = [.1, .97]          # how far inside the ring the tail of the nine starts, and how much lighter it is than the ring
TT = [9, 76.8, 15]          # tta: how steeply the stroke falls from the foot of the upright, where its top edge sits in the light weights, how much of the upright shows under the headline
DD = [5, 8, 77.6, 14, 13, 11.5, 21.7, 38]          # dda: fall of the arm, fall of the middle stroke, top edge in the light weights, how much upright shows, height and width of the small turn, width of the big round, how steeply the tail ends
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
    rad = math.radians; th = lambda al: h+(v-h)*math.sin(rad(al))**2; ys_ = lambda yt, al: yt+v*math.tan(rad(al))-th(al)/2/math.cos(rad(al))          # where the stroke starts at the right edge of the upright, so that its top edge meets the left edge of the upright at yt
    danda = lambda x, ys, al=0: s_(x, ys-r*math.tan(rad(al)))
    ln = lambda x0, y0, x1, y1: f'C {x0+(x1-x0)/3} {y0+(y1-y0)/3} {x0+(x1-x0)*2/3} {y0+(y1-y0)*2/3} {x1} {y1} '          # a straight piece that slants: written as a curve, so the pen fits its true edges where it runs into a round
    def hang(xs, ys, al, cx_, rx_, yb):          # from the foot of the upright the stroke falls to the left at al degrees and swings into a bowl rx_ wide that stands on yb
        t = math.tan(rad(al)); lo_, hi_ = 4., 70.
        for _ in range(50):
            ry_ = (lo_+hi_)/2; be = math.atan(rx_/ry_*t); lo_, hi_ = (lo_, ry_) if yb+ry_*(1+math.cos(be))+(xs+r-cx_+rx_*math.sin(be))*t > ys else (ry_, hi_)
        be = math.atan(rx_/ry_*t); return f'M {xs+r} {ys} '+ln(xs+r, ys, cx_-rx_*math.sin(be), yb+ry_*(1+math.cos(be)))+f'A {cx_} {yb+ry_} {rx_} {ry_} {90+math.degrees(be)} ', yb+ry_, ry_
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
    def over(x, c, a, b, row, y0, st=None): e = 36; q = math.radians(e); X, Z = x+a+a*math.cos(q), c+b*math.sin(q); d = max(.12, (Z-row)/(b*math.cos(q))); return P(f'M {x} {y0} L {x} {c} A {x+a} {c} {a} {b} 180 90 '+glide(x+a, c+b, a, b, X+a*math.sin(q)*d, Z-b*math.cos(q)*d), st, 45, .45*lean)       # an arch that leans over and falls to the next letter
    # ---- one circle
    circle = ring(cx, cy, rx, ry); xs = 2*R-r; K = dict(top=xs); sl_ = P(f'M {cx-rx*.728} {cy+ry*.686} L {cx+rx*(.749+.05*hv)} {cy-ry*(.666+.016*hv)}', None, None, .05, N(.84, .69))
    g('va', 2*R, circle, S(xs), **K); half('va.h', circle, L_(2*R-r*1.2, cy, 2*R+short)); bare('va.o.h', 2*R, circle)
    g('ba', 2*R, circle, sl_, S(xs), **K); half('ba.h', circle, sl_, L_(2*R-r*1.2, cy, 2*R+short)); bare('ba.o.h', 2*R, circle, sl_)
    ax = N(25.8, 26.2); arm = lambda x: P(f'M {x} 38 L {x} {cy} A {x+ax} {cy} {ax} {ry} 180 -78', None, 'sq', .62*lean); ao = max(17.5, r+6)+.2*D; an = U-Y(58)
    FORM = (('.h', U, Y(49)), ('.s.h', Y(66), Y(N(45.5, 48))), ('.n.h', U, Y(64)), ('.j.h', U, Y(66.5)))          # the arm before most letters, before an open loop, before dda and ha, before ja
    g('ka', xs+2*ax+r, circle, S(xs), arm(xs), rr=8, **K)
    for f, u, row in FORM: half('ka'+f, circle, S(xs), over(xs, u-an, ao, an, row, 38))
    dh = h*(1-vs/v)/2; PB = N(31.4, 30.6)+dh; ucup = lambda x0, x1, y1=99: P(f'M {x0} 99 L {x0} {PB+(x1-x0)/2} A {(x0+x1)/2} {PB+(x1-x0)/2} {(x1-x0)/2} {(x1-x0)/2} 180 360 L {x1} {y1}', 0, 0)
    def hcup(hw, y, full=0):
        if not full: x1 = hw-r; a = (x1-r)/2*.92; b = a*1.04; return P(f'M {r} 99 L {r} {PB+b} A {r+a} {PB+b} {a} {b} 180 270 '+rise(r+a, PB, x1, y), 0, 90)
        y = max(y, PB+cc+N(11, 11)); x1 = hw-r; a = (x1-r)/2; b = min(a, y-cc-PB-.3); return P(f'M {r} 99 L {r} {PB+b} A {r+a} {PB+b} {a} {b} 180 360 '+hand(x1, y), 0, 90)
    w = 2*r+N(51.7, 53); g('pa', w, ucup(r, w-r, 62), S(w-r), l=11, top=w-r); hw = 44+.55*v+.4*D
    yp = Y(46+.24*D)          # the arms of pa and ssa end at about the same place under the bar in every weight
    for f, y in (('.h', Y(46+.1*D)), ('.s.h', Y(46+.1*D)), ('.n.h', rN)): half('pa'+f, hcup(hw, y, f == '.n.h'))
    g('ssa', w+1, ucup(r, w+1-r, 62), P(f'M {r+min(1, .12*r)} {N(84, 74)} L {w-r} {N(49, 41.6)+2*dh}', None, None, .05, N(.84, .69)), S(w+1-r), l=11, top=w+1-r); hw += 2
    for f, y in (('.h', yp), ('.s.h', yp), ('.n.h', rN)): bx, by = (hw-r+cc*.134, max(y, PB+cc+N(11, 10))-.5*cc) if f == '.n.h' else on_(r+(hw-2*r)*.46, PB, hw-r, y, N(.76, .56)); half('ssa'+f, P(f'M {r+min(1, .12*r)} {N(84, 74)} L {bx} {by}', None, None, .05, N(.84, .69)), hcup(hw, y, f == '.n.h'))
    g('pha', w-r+2*ax+r, ucup(r, w-r, 62), S(w-r), arm(w-r), l=11, rr=8, top=w-r)
    for f, u, row in FORM: half('pha'+f, ucup(r, w-r, 62), S(w-r), over(w-r, u-an, ao, an, row, 38))
    c2 = 2*r+N(40.7, 43); w = 2*r+N(78, 85); g('nna', w, ucup(r, c2-r), S(w-r), l=11, top=w-r); bare('nna.h', c2, ucup(r, c2-r))
    # ---- ra, sa, sha, kha
    x = N(43.5, 49); g('ra', N(57, 64), bend(x, rN, 9), legs(rN, N(52, 56.5)), l=5, rr=8, top=x+1)
    w = N(89.5, 98); q = (bend(x, rN, 9), legs(rN, N(52, 56))); g('sa', w, *q, L_(24, rN, w-r), S(w-r), l=5, top=w-r)
    for f, y in (('.h', rN), ('.n.h', rN), ('.s.h', rY), ('.y.h', rY)): half('sa'+f, bend(x, y, 9), legs(y, N(52, 56)), L_(24, y, x+2.8+r+reach+3))
    thn = 1-.07*min(1.15, D/11.45)          # in the thick weights the small rings are drawn with a slightly thinner pen, so that their holes stay open. Their outer edge stays where it was: only the inside opens
    open_ = lambda x, y, a, b: ring(x, y, a+(1-thn)*r, b+(1-thn)*h/2, thn); rh = r*thn; barl = lambda x0, x1, y, x2: (L_(x0, y+(1-thn)*h/2, x1, thn), L_(x1, y, x2));  ga, gb = (1-thn)*r, (1-thn)*h/2; drop_ = lambda x, y0, y1, *t: (s_(x, y1, *t), ('box', x+r-2*rh, y0, x+r, y1+.3))          # drop_: the upright that runs down into such a ring: full above the bar, below it as thin as the ring
    loop = lambda y, c, a, x1=9: P(f'A {c} {(hi+y)/2} {a} {(hi-y)/2} 196 -90 L {x1} {y}', 0, 45, .42*lean)
    w = N(87.5, 101); q = (loop(rN, N(32, 34), N(22.5, 23)), legs(rN, N(51.5, 56))); g('sha', w, *q, S(w-r), l=5, head=(w-v-7, None), top=w-r); bare('sha.h', N(54.5, 57)+r, *q, headline=False)
    # ---- ta, la, ha
    w = 70+.7*D; yt = Y(67.5); TB = N(3, 5); by = (yt+F)/2+1.0
    g('ta', w, P(f'M {w-r} {yt} L 37 {yt} A 37 {(yt+TB)/2} {37-r} {(yt-TB)/2} 90 260', 90, 45, .62*lean), S(w-r), top=w-r)
    for f, y, row in (('.h', yt, Y(49)), ('.s.h', Y(62), Y(N(45.5, 48))), ('.n.h', yt, Y(64)), ('.j.h', yt, Y(66.5))):
        c = min(20., max(r+7.5, (y-row)*.9))+9*min(1, D/8); e = math.radians(36); X, Z = 38.5+c*math.cos(e), y-c+c*math.sin(e); d = max(1.5, (Z-row)/math.cos(e)); half('ta'+f, P(f'A 38.5 {(y+TB)/2} {38.5-r} {(y-TB)/2} 258 90 '+glide(38.5, y, c, c, X+d*math.sin(e), Z-d*math.cos(e)), 45, 45, .55*lean))
    m = 48+.6*D; w = 97+1.3*D; yl = Y(53); l1 = lambda u: P(f'M {m} {yl-18+u-U} L {m} {yl+u-U} A {(m+r)/2} {yl+u-U} {(m-r)/2} {U-yl} 0 180 C {r} {Y(40)+u-U} 12 {24+(u-U)*.4} 30.5 13', 0, 45, .6*lean)
    g('la', w, l1(U), P(f'M {m} {yl-10} L {m} {yl} A {(m+w-r)/2} {yl} {(w-r-m)/2} {U-yl} 180 0 L {w-r} 40', 0, 0), S(w-r), top=w-r)
    for f, u, row in FORM: half('la'+f, l1(u), over(m, u-U+yl, ao, U-yl, row, yl-15+u-U, 0))
    y2 = Y(42.5); w = N(62, 69); xn = r+N(42.6, 36); hb = N(-8.6, -5.6); hc = r+N(18.6, 17.5); ha_ = N(15.2, 13.6); q0 = q = lambda k=1, y2=y2: P(f'M {r+N(28.4, 31)} {y2} L {r+N(26, 28.8)} {y2} C {r+N(11, 12.6)} {y2} {r} {y2-9} {r} {(y2+hb)/2} C {r} {hb+9} {r+12} {hb} {r+27} {hb} C {r+36} {hb} {r+43} {hb+2.4} {r+49} {hb+7.6}', 90, 'sq', .45*lean, k)
    g('ha', w, danda(xn, ysd, AL), P(hang(xn, ysd, AL, hc, ha_, y2)[0]+f'270 L {r+29} {y2} A {r+29} {y2-N(15.6, 14.5)} {w-2*r-29} {N(15.6, 14.5)} 90 {N(-22, -8)}', 90, 'sq'), q(), rr=6, top=xn, bot=(r+27, hb-h/2))
    # ---- tta, ttha, da, ddha: one bowl under a short upright
    xt = r+N(42.2, 38.5); yst = ys_(N(75.8, 71.6), TT[0]); xc = r+N(31.8, 28.4); qh, cyt, ryt = hang(xt, yst, TT[0], xc, xc-r, N(11.4, 13.2)+dh); g('tta', xc+xc, danda(xt, yst, TT[0]), P(qh+'338', 90, 'sq'), rr=2, top=xt, bot=(xc, N(11.4, 13.2)+dh-h/2)); xc = r+N(30.5, 27.4); g('ttha', 2*xc, ring(xc, N(40.8, 39.2)+dh/2, xc-r, N(29.4, 26)-dh/2), s_(xc, N(70.2, 65.2)-min(2, .4*h)), top=xc, bot=(xc, N(11.4, 13.2)+dh-h/2))
    w = N(66, 74); xd = r+N(45.4, 41); xc = r+N(24.6, 21.8); db = N(17.8, 17.4); tx = N(45.5, 48); te = N(62.5, 69); g('da', w, danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-r, db)[0]+f'270 L {tailx(tx, db+14+sp, te, 1.2, db)} {db}', 90, 90), tail(tx, db+14+sp, te, 1.2), rr=2, top=xd, bot=(xc+4, db-h/2-3))
    g('da_ra', w, danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-r, db+4)[0]+f'270 L {tailx(tx+1, db+18+.15*D+sp, te, 5, db+4)} {db+4}', 90, 90), tail(tx+1, db+18+.15*D+sp, te, 5), P(f'M {48+.2*D} {db+3.5} C {42+.2*D} {db-4} {34+.1*D} {db-13} {26} {db-20}', None, 'sq', None, .92), rr=2, top=xd, bot=(26, -9))
    yb_ = N(6, 7.4); xq = r+N(45.2, 46.4); qx = N(17, 18.4); qy = N(19, 17.6); xc = r+N(31, 28.5); bx = r+N(36, 34); qh, cyt, ryt = hang(xd, yst, TT[0], xc, xc-r, yb_); g('ddha', xq+qx+r, danda(xd, yst, TT[0]), P(qh+f'180 A {bx} {cyt} {bx-r} {ryt} 180 270', 90, None), L_(bx-2, yb_-gb, xq, thn), open_(xq, yb_+qy, qx, qy), rr=5, top=xd, bot=(bx, yb_-h/2))
    # ---- ma, ga, na, bha: the level stroke with a hook
    itp = lambda x, X, Y_: Y_[0] if x <= X[0] else Y_[-1] if x >= X[-1] else next(Y_[i]+(Y_[i+1]-Y_[i])*(x-X[i])/(X[i+1]-X[i]) for i in range(len(X)-1) if x <= X[i+1]); loopk_, loops_ = itp(v, *((4.2, 5.4, 6.75, 7.8, 10.5, 12.5), (1.0, 0.95, 0.81, 0.77, 0.66, 0.5523))), itp(v, (4.2, 5.4, 6.75, 7.8, 10.5, 12.5), (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)); knob = lambda x, y, a, b: (lambda A, B, s, k: P(f'M {x+A} {y} C {x+A} {y+k*B} {x+k*A} {y+B} {x} {y+B} A {x} {y} {A} {B} 90 360', None, None, None, thn))(a+(1-thn)*r, b+(1-thn)*h/2, loops_, loops_+(1-loops_)*loopk_)
    yb = Y(61); lb = N(18.8, 17.8)+dh; la_ = N(19.4, 21.4); c1 = r+2*la_; kr = knob(c1-la_, (yb+lb)/2, la_, (yb-lb)/2); itp = lambda x, X, Y_: Y_[0] if x <= X[0] else Y_[-1] if x >= X[-1] else next(Y_[i]+(Y_[i+1]-Y_[i])*(x-X[i])/(X[i+1]-X[i]) for i in range(len(X)-1) if x <= X[i+1]); plug = lambda x, y, X, Z: (lambda e: ('box', x-r-e, y-h/2-e, x, y))(itp(v, X, Z)); pm = plug(c1, yb, (4.2, 5.3, 6.7, 8.5), (-.5, -.5, -.5, -.5)); knot = (pm, *drop_(c1, (yb+lb)/2, yb), kr)          # the loop of ma and bha: down, round to the left and back into the level stroke
    w = 2*r+N(74.6, 86); g('ma', w, *knot, *barl(c1-la_, c1, yb, w-r), S(w-r), l=6, top=w-r)
    for f, y, e in (('.h', yb, 13), ('.s.h', yb, 24), ('.o.h', yb, 13)): half('ma'+f, *knot, *barl(c1-la_, c1, yb, c1+r+e+.4*v))
    low = {}          # before sa and ya the bar of ma and bha lies on the row of theirs: one level stroke runs through both
    for f, y in (('.n.h', rN), ('.y.h', rY)): lb_ = lb-.4*(yb-y); low[f] = (plug(c1, y, (4.2, 5.3, 6.7, 8.5), (-.5, -.5, -.5, -.5)), *drop_(c1, (y+lb_)/2, y), knob(c1-la_, (y+lb_)/2, la_, (y-lb_)/2)), *barl(c1-la_, c1, y, c1+r+13+.4*v); half('ma'+f, *low[f][0], *low[f][1:])
    w = 2*r+N(70.8, 78); ga_ = N(17.6, 20.2); gy = N(35.6, 32.6); gk = lambda x, y: P(f'M {x} 99 L {x} {y+ga_} A {x-ga_} {y+ga_} {ga_} {ga_} 0 -158', 0, 'sq', .3*lean); g('ga', w, gk(r+2*ga_, gy), S(w-r), l=6, top=w-r); bare('ga.h', 2*r+2*ga_, gk(r+2*ga_, gy))
    w = 2*r+N(73, 73.5); yn = Y(67.5); nb = N(20.8, 18.8); na_ = N(21.6, 21.8); w = 2*r+N(73, 81.4); no = open_(r+na_, (yn+nb)/2, na_, (yn-nb)/2); g('na', w, no, *barl(r+na_, r+2*na_-2, yn, w-r), S(w-r), l=6, top=w-r)
    for f, y in (('.h', rN), ('.s.h', rY)): half('na'+f, no, *barl(r+na_, r+2*na_-2, yn, 2*r+2*na_+6+.4*v))
    fc = min(20., max(r+7.5, (yn-Y(49))*.9)); fe = math.radians(36); fx_ = r+N(2.0, 2.25)*na_; fX, fZ = fx_+fc*math.cos(fe), yn-fc+fc*math.sin(fe); fd = max(1.5, (fZ-Y(49))/math.cos(fe)); fall = P(f'M {r+N(1, 1.85)*na_} {yn} L {fx_} {yn} '+glide(fx_, yn, fc, fc, fX+fd*math.sin(fe), fZ-fd*math.cos(fe)), 90, 45, .55*lean)          # before sa, ya and kha the bar of half na falls into the next letter, with the arm of ta
    for f in ('.n.h', '.y.h'): half('na'+f, no, L_(r+na_, yn+(1-thn)*h/2, r+N(1.05, 1.9)*na_, thn), fall)
    half('na.o.h', kr, *barl(c1-la_, c1, yb, c1+r+6+.4*v))          # half na before ma: the loop of ma, so that one bar runs through both
    ha = N(17.6, 18.2); w = 2*r+N(72, 84.4); q = (P(f'A {c1-ha} {hi-15.7} {ha} 15.7 190 0 L {c1} 60', 'sq', None), pm, *drop_(c1, (yb+lb)/2, yb, hi-17), kr); g('bha', w, *q, *barl(c1-la_, c1, yb, w-r), S(w-r), l=5, head=(c1+r+7, None), top=w-r)
    for f, e in (('.h', 13), ('.s.h', 24)): half('bha'+f, *q, *barl(c1-la_, c1, yb, c1+r+e+.4*v), headline=f == '.h')
    for f, y in (('.n.h', rN), ('.y.h', rY)): half('bha'+f, q[0], low[f][0][0], *drop_(c1, (y+lb)/2, y, hi-17), low[f][0][3], *low[f][1:], headline=f not in ('.y.h', '.n.h'))
    # ---- a, dda, nga, i, jha, u, uu, e
    y2 = rN+h/2-.8-.13*D; w = 2*r+N(80.4, 82.6); x1 = r+N(25.4, 24); a1 = N(22.6, 22); x2 = r+N(27.6, 27.4); a2 = N(22.8, 21.6); ab = N(11, 13.4); by_ = y2+.8+.13*D-h/2; b2 = (y2-ab)/2; low3 = lambda x2, a2, ab, y2: f'A {x2} {(y2+ab)/2} {a2} {(y2-ab)/2} 90 -90 C {x2-min(.5, math.sqrt(2.667/max(4, (y2-ab)/2)))*a2} {ab} {r+4.5} {ab+4} {r+1} {ab+N(15, 13)}'; g('a', w, P(f'A {x1} {(hi+y2)/2} {a1} {(hi-y2)/2} 172 -90 L {N(22.5, 23.5)} {y2}', 'sq', 90), P(f'M {N(22.5, 23.5)} {y2} L {x2} {y2} '+low3(x2, a2, ab, y2), 90, 'sq'), P(f'M {x2+a2*math.sqrt(max(0, 1-((by_-(y2+ab)/2)/b2)**2))} {by_} L {w-r} {by_}', None, 90, 0), S(w-r), l=5, head=(w-v-N(15, 7.5), None), top=w-r)
    xd = r+N(46.2, 45); w = 2*r+N(54.6, 54); a2 = N(21, 20); a1 = N(13.6, 12.6); qd, ym, b2 = ess(xd, ysd, r+N(7, 10)+a1, a1, N(14.2, 13.2), w-r-a2, a2, N(3.6, 6), AL, DD[1]+5*max(0, D-4)/7.45, r-.4, N(.98, .94), N(DD[7], 34)); dda = (danda(xd, ysd, AL), P(qd, 90, 'sq')); g('dda', w, *dda, l=8, rr=6, top=xd, bot=(w-r-a2, 0)); xg = r+N(70.5, 78); g('nga', xg+gd, *dda, ('gem', xg, N(53, 50), gd*.95), l=8, rr=5, top=xd, bot=(w-r-a2, 0))
    y2 = Y(42.5); b = N(11.4, 10.8); cr = r+N(29, 25); qx = N(19, 18); qy = (y2-b)/2; up = hung(r+N(40.4, 35), r+N(15.6, 15), N(15.6, 15), y2, f'270 L {cr} {y2} A {cr} {b+qy} {qx} {qy} 90 -90 L 15 {b}', 45, .2*lean); dr = drop(b, 15, N(45, 50), N(-12.5, -10.5))
    g('i', cr+qx+r, *up, dr, l=4, rr=6, top=r+N(40.4, 35), bot=(N(45, 50), -12)); w = 2*r+N(78.2, 77); g('jha', w, *up, dr, L_(cr-2, y2, w-r), S(w-r), l=4, top=w-r); half('jha.h', *up, dr, L_(cr-2, y2, cr+qx+r+reach)); half('jha.s.h', *up, dr, L_(cr-2, y2, cr+qx+r+reach))
    y2 = Y(59.5); uw = 2*r+N(54.9, 53.4); xu = r+N(49, 48); ux = r+N(31, 30.5); ub = N(6, 9.4); uq = (P(f'M {xu} 99 L {xu} {y2+15} A {xu-15} {y2+15} 15 15 0 -90 L {N(24.5, 26)} {y2}', 0, 90), P(f'M {N(24.5, 26)} {y2} L {ux} {y2} '+low3(ux, uw-r-ux, ub, y2), 90, 'sq')); g('u', uw, *uq, l=5, rr=7, top=xu, bot=(32, 0))
    e = r+N(94, 93); py = N(51, 46.4); pb = N(8.6, 11); mx = r+N(72, 73.5); g('uu', e+r, *uq, P(f'M {r+N(44, 43)} {py} L {mx} {py} A {mx} {(py+pb)/2} {e-mx} {(py-pb)/2} 90 -96', None, 'sq', 0, .95), l=5, rr=7, top=xu, bot=(32, 0))
    w = 2*r+N(52.5, 53.6); q = N(17, 17.4); ec = r+N(29, 28.6); ea = ec-r; g('e', w+4, P(f'M {r} 99 L {r} {N(8, 11)+N(30, 27)} A {ec} {N(8, 11)+N(30, 27)} {ea} {N(30, 27)} 180 336', 0, 'sq', .45*lean), P(f'M {w-r} 99 L {w-r} {N(70, 70)} A {w-r-q} {N(70, 70)} {q} {q} 0 -112', 0, 'sq'), l=11, rr=9, top=w-r, bot=(38, 0))
    # ---- ja, ya, tha, kha, ca, cha, gha, dha, nya
    ja_ = N(20.6, 19.8); jx = r+2*ja_
    def jb(yj): y0 = min(N(22.8, 22.4)+ja_, yj-cc); b = y0-N(22.8, 22.4); return P(f'M {jx+cc+8} {yj} L {jx+cc} {yj} A {jx+cc} {yj-cc} {cc} {cc} 90 180 L {jx} {y0} A {r+ja_} {y0} {ja_} {b} 0 -180 L {r} {min(yj, y0+N(11, 9))}', 90, 20)
    w = 2*r+N(77.8, 78.4); yj = Y(67.5); g('ja', w, jb(yj), L_(jx+cc, yj, w-r), S(w-r), l=6, top=w-r)
    for f, y in (('.h', rY), ('.s.h', rY), ('.n.h', rN), ('.o.h', yj)): half('ja'+f, jb(y), L_(jx+cc, y, jx+r+cc+reach))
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
    w = N(104, 114); oa = N(23.4, 21.2); ob = N(22.8, 19.4); oy = N(46, 42.6); ck = w-r-oa; kb_ = N(5.2, 8.4); tk = h/2-.485*v; kx = 9+tk/fx; q = (bend(N(31.5, 37), rN, kx-r*.94+h/2/fx),); kz = kx+min(.0325*v, .115+.0237*v); kl = P(f'M {kz} {rN-h/2+.05} C {kz+N(.2, .6)} 28 {N(17, 20)} {kb_} {N(37, 40)} {kb_} C {N(50, 52)} {kb_} {ck-oa*.62} {kb_+7} {ck-oa*.44} {oy-ob*.86}', 0, None, None, 1); o2 = ring(ck, oy, oa, ob, .96)
    g('kha', w, *q, kl, o2, S(w-r), l=5, top=w-r); half('kha.h', *q, kl, o2, L_(ck+oa, oy, ck+oa+r+reach)); G['kha.s.h'] = G['kha.h']
    yc = Y(71); w = 2*r+N(68.4, 66.4); g('ca', w, L_(0, yc, 49), P(f'M 52 {yc} L {(12+w)/2} {yc} A {(12+w)/2} {(yc+F)/2} {(w-r-12-r)/2} {(yc-F)/2} 90 360 L {w-r} 60', 90, 0, .8*lean), S(w-r), l=5, top=w-r); hw = 56+.55*v+.4*D; a = (hw-r-12-r)/2
    cb = lambda x, y: P(f'M {x+a+7} {yc} L {x+a} {yc} A {x+a} {y-cc} {a} {yc-y+cc} 90 180 A {x+a} {y-cc} {a} {y-cc-F} '+(f'180 360 '+hand(x+2*a, y) if y == rN else '180 270 '+rise(x+a, F, x+2*a, y)), 90, 90)
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('ca'+f, L_(0, yc, 46), cb(12+r, y))
    # cca: one level stroke for both, two equal cups
    a = (30+.3*D-r); u1 = 12+r; u2 = u1+2*a; w = u2+2*a+r; cup = lambda x, e: P(f'M {x+a+6} {yc} L {x+a} {yc} A {x+a} {(yc+F)/2} {a} {(yc-F)/2} 90 {e}', 90, 'sq', .7*lean)
    g('ca_ca', w, L_(0, yc, u2+a+5), P(f'M {u1+a+6} {yc} L {u1+a} {yc} A {u1+a} {(yc+F)/2} {a} {(yc-F)/2} 90 360 A {u2+a} {(yc+F)/2} {a} {(yc-F)/2} 180 124', 90, None, (.7*lean, 8, 8)), P(f'M {u2+a+6} {yc} L {u2+a} {yc} A {u2+a} {(yc+F)/2} {a} {(yc-F)/2} 90 360 L {w-r} 60', 90, 0, (.7*lean, 8, 8)), S(w-r), l=5, top=w-r)
    head_ = lambda y: P(f'M {r+1.5} 99 C {r-.5} 86 {r+1} {y} {r+21} {y} L {r+31} {y}', 0, 90, .1*lean); yg = Y(64)
    lowb = lambda w: P(f'M 36.2 {yg} L {N(30, 34.5)} {yg} C {N(13, 20)} {yg} {r} {N(52, 49.6)} {r} 40 C {r} 25 {r+13} {F} {w/2-1} {F} C {w-r-13} {F} {w-r} 27 {w-r} 42 L {w-r} 60', 90, 0, .75*lean)
    def lowh(hw, y): x = hw-r; z = y-cc; return P(f'M 36.2 {yg} L {N(28, 31)} {yg} C {N(13, 18.5)} {yg} {r} {z+N(12, 9.5)} {r} {z} C {r} {F+.42*(z-F)} {r+.2*(x-r)} {F} {(x+r)/2} {F} '+(f'C {x-.2*(x-r)} {F} {x} {F+.42*(z-F)} {x} {z} '+hand(x, y) if y == rN else rise((x+r)/2, F, x, y)), 90, 90)
    w = 2*r+N(59.2, 59.4); g('gha', w, head_(yg), lowb(w), S(w-r), top=w-r); hw = 47+.55*v+.4*D
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('gha'+f, head_(yg), lowh(hw, y))
    w = 2*r+N(61, 69.5); q = P(f'A {r+N(17.6, 19)} {(hi+yg)/2} {N(17.6, 19)} {(hi-yg)/2} {N(12, 34)} 270 L {r+N(28.5, 30)} {yg}', 'sq', 90, N(1, .45)*lean); g('dha', w, q, lowb(w), S(w-r), head=(w-v-N(10.4, 5.4), None), top=w-r)
    for f, y in (('.h', yq), ('.s.h', yq), ('.n.h', rN)): half('dha'+f, q, lowh(hw, y), headline=False)
    w = 2*r+N(83.4, 86.6); qa = N(19.2, 19.4); qb = N(19.4, 18.4); xr = w-r-qa; yq_ = N(51.6, 47.8); cb_ = N(8.6, 11.4); rk = N(.95, .94); rv = rh*rk; g('cha', w, P(f'M {r+1.5} 99 C {r-.5} 86 {r+1} {yg} {r+21} {yg} L {r+N(31, 26)} {yg}', 0, 90, .1*lean), P(f'M {max(31, r+N(31, 26)-2)} {yg-gb} L 30 {yg-gb} C {N(14, 18)} {yg-gb} {rv} {N(47, 45)} {rv} {N(33, 32.5)} C {rv} {N(17, 18)} 22 {cb_-gb} {w/2-2} {cb_-gb} C {w-rv-15} {cb_-gb} {w-rv} {yq_-N(20, 18)} {w-rv} {yq_} A {xr} {yq_} {qa+r-rv} {qb+gb} 0 360', 90, None, .85*lean, (thn*rk, thn)), s_(xr, yq_+qb-min(2.3, .4*h)), rr=6, top=xr, bot=(w/2, cb_-h/2))
    w = 2*r+N(80, 84); nx = r+N(28, 27.4); q = P(f'A {nx} {Y(47)} {nx-r} {Y(47)-F} 146 -146', 'sq', 'sq', .72*lean); g('nya', w, q, L_(2*nx-r, Y(47), w-r), S(w-r), l=6, top=w-r); half('nya.h', q, L_(2*nx-r-min(3, .7*r), Y(47), 2*nx+reach-2)); half('nya.s.h', q, L_(2*nx-r-min(3, .7*r), Y(47), 2*nx+reach-2))
    # ---- lla: two rounds that meet under one upright
    a = N(26.2, 26.6); g('lla', 4*a+v, ring(a+r, (U+F)/2, a, (U-F)/2), ring(3*a+r, (U+F)/2, a, (U-F)/2), s_(2*a+r, Y(43)), rr=8.5, top=2*a+r, bot=(2*a+r, bot))
    # ---- ksha, tra, jnya, shra
    w = 2*r+N(72.7, 77); qk = N(20.2, 18.6); ck = r+N(23.4, 22); fk = N(11, 12.2); qy = (hi-Y(59))/2; yc_ = hi-qy; y2 = yc_-qy; bw = ck-r; kb = lambda a, k: P(f'M {a} {y2} L {ck} {y2} A {ck} {(y2+fk)/2} {bw} {(y2-fk)/2} 90 270 L {tailx(ck+9, fk+15+sp, ck+27, -3, fk)} {fk}', 90, 90, .4*lean); q = (ring(ck, yc_+.025*h, qk, qy, .96), tail(ck+9, fk+15+sp, ck+27, -3))
    g('ka_ssa', w, *q, kb(w-r, 1), S(w-r), l=6, head=(ck+qk+r+7, None), top=w-r)
    for f in ('.h', '.s.h'): half('ka_ssa'+f, *q, kb(ck+qk+r+reach+10-.5*D, 0), end=0, headline=False)
    w = 2*r+N(62.6, 66); ya = Y(47)+.17*D; at_ = N(66.6, 61.6); ys = lambda x, x1: 8+(x-9)*(ya-8)/(x1-9); fall = lambda xs, ya, x1, y1: P(f'M {xs} {ya} C {xs-.32*(xs-x1)} {ya-.335*(ya-y1)} {x1+.32*(xs-x1)} {y1+.31*(ya-y1)} {x1} {y1}', None, 'sq', None, .96)
    arch = lambda x1: P(f'A {(r+x1)/2} {at_-N(25, 23)} {(x1-r)/2} {N(25, 23)} 168 0 L {x1} {at_-N(25, 23)-8}', 'sq', None, .7*lean); arch0 = lambda x1, z: P(f'A {25+.2*D} {at_-16} {17.5+.1*D} 16 158 0 L {42.5+.3*D} {z}', 'sq', 0, .3*lean)
    under = rN-h/2; joined = P(f'A {w/2} {at_-N(25, 23)} {(w-2*r)/2} {N(25, 23)} {180-math.degrees(math.asin(max(-.3, min(.6, (under-at_+N(25, 23))/N(25, 23)))))} 0 L {w-r} {at_-N(25, 23)-8}', 0, None, .7*lean)          # after sa: the bar of sa turns up into the arch, so the foot of the arch is cut level with the underside of that bar
    for n in ('ta_ra', 'ta_ra.j'): g(n, w, joined if n[-1] == 'j' else arch(w-r), fall(w-r, ya, r+N(6, 3), N(3, 5)), S(w-r), l=7, top=w-r)
    y = Y(N(41, 37.5))
    for f in ('.h', '.s.h'): half('ta_ra'+f, arch0(w-r, y), P(f'M {42.5+.3*D+r+reach} {y} L {47+.3*D} {y} C {40+.3*D} {y} 33 {y-.224*(y-8)} 27 {y-.431*(y-8)} C 21 {y-.639*(y-8)} 15 {y-.83*(y-8)} 9 8', 90, 'sq', .1*lean, .96), end=0)
    w = 2*r+N(74.6, 78); yj = Y(70); b = N(22.5, 21); q3 = N(21.4, 20); cj = r+N(29, 27); qy = (yj-b)/2; g('ja_nya', w, L_(r+N(18, 16), yj, w-r), P(f'M {cj-4} {yj} L {cj} {yj} A {cj} {b+qy} {q3} {qy} 90 -90 L 14 {b}', 90, 45, .5*lean), drop(b, 14, 46+.3*D), S(w-r), l=5, top=w-r)
    w = N(89, 104); y5 = Y(54); g('sha_ra', w, loop(y5, N(32, 34), N(22.5, 23)), L_(26, y5, w-r), fall(w-r, Y(47), N(27, 26), N(3, 5)), S(w-r), l=5, head=(w-v-9, None), top=w-r)
    # ---- ri and long ri: tra, and a small hanging bowl on the right
    w = 2*r+N(62, 66); x = w-r; jn = max(8.5, r+ic*.8); yk = N(57, 53.4); cr2 = x+29+.7*D; xk = cr2+jn+2.5; q2 = 15.5+.2*D; q = (arch(x), fall(x, ya, r+N(5, 3), N(3, 5)), S(x)); xu = r+N(105, 111); cu = r+N(104, 111); qu = N(18.4, 17.6); yu = N(35, 32); g('ri', cu+qu*.72+r, *q, L_(x, yk, xu), s_(xu, yu-r*math.tan(rad(AL)), yk+N(15, 14)), P(hang(xu, yu, AL, cu, qu, N(-2, 0))[0]+'318', 90, 'sq', .3*lean), l=7, rr=8, top=x)
    a = 12.5+.35*D; b = (yk-F)/4+.5; k = .86; cr2 += .55*D; xk += .55*D; g('rri', cr2+q2+r+1, *q, L_(x, yk, cr2+1, k), P(f'M {xk} {yk+17} L {xk} {yk+jn} A {xk-jn} {yk+jn} {jn} {jn} 0 -90 L {cr2} {yk} A {cr2} {yk-b} {a} {b} 90 270 L {cr2+11} {yk-2*b}', 0, 90, .3*lean, k), P(f'M {cr2+11} {yk-2*b} L {cr2} {yk-2*b} A {cr2} {yk-3*b-1.5} {a+1.5} {b+1.5} 90 312', 90, 'sq', .3*lean, k), l=7, rr=6, top=x)
    def li(two, z=1, dy=0, k=1, o=0):
        """la without its upright; its second arch swings back and ends in the round of ri"""
        m, a = 40, 17.4; u = U; c = Y(58); e = m+2*a; q = [P(f'M {m} {c-16} L {m} {c} A {m-a} {c} {a} {u-c} 0 180 C {m-2*a} {c-16} {m-2*a+6} {c-30} {m-2*a+20} {c-41}', 0, 45, .6*lean, k)]; end = f'M {m} {c-10} L {m} {c} A {m+a} {c} {a} {u-c} 180 0 C {e} {c-5} {e-6} {c-18} {e-6} {c-23} '
        return (q+[P(end+f'C {e-6} {c-32-.6*o} {e+1} {c-39-o} {e+8+.5*o} {c-39-o} C {e+13+.7*o} {c-39-o} {e+17+o} {c-37-.6*o} {e+20+1.4*o} {c-33.4}', 0, 'sq', .4*lean, k)] if not two else q+[P(end+f'C {e-6} {c-30} {e-1} {c-35} {e+3} {c-35} L {e+14} {c-35}', 0, 90, .4*lean, k), P(f'M {e+14} {c-35} L {e+3} {c-35} A {e+3} {c-49-.7*o} {13+o} {14+.7*o} 90 312', 90, 'sq', .4*lean, k)]), m+a, e+20
    for n, two in ('li', 0), ('lli', 1): q, tp, w = li(two, o=.12*D); g(n, w, *q, s_(tp, U-min(2, .4*h)), rr=8, top=tp, bot=(tp, bot))
    # ---- joined letters
    y2 = N(45.6, 41.8); xd = r+N(34, 31); w = 2*r+N(61.2, 60); dy = N(10.4, 12); tc = N(25, 24)+r; ua = N(15.6, 14.4); g('da_ya', w, *hung(xd, r+N(16, 15), ua, y2, f'270 L {tc} {y2}', 90), P(f'M {tc} {y2} L {r+18} {y2} C {r+7} {y2} {r} {y2-7} {r} {(y2+dy)/2} C {r} {dy+7} {r+9} {dy} {r+N(25, 23)} {dy} C {w-r-14} {dy} {w-r} {dy+9} {w-r} {dy+24} L {w-r} 60', 90, 0, .7*lean), S(w-r), top=w-r)
    # dva, ddha: the bowl of da ends in a short return, the ring of va hangs under it, the leg of da runs on from the ring
    ym = N(30.6, 25.6); vb = N(-13.6, -17); vx = r+N(47.4, 45.6); vc = (r+vx)/2; va_ = (vx-r)/2; g('da_va', vx+r, danda(r+N(43.8, 41), yst, TT[0]), P(hang(r+N(43.8, 41), yst, TT[0], vc, va_, ym)[0]+f'270 A {vc} {(ym+vb)/2} {va_} {(ym-vb)/2} 90 -270', 90, None, .3*lean, 1), s_(vx, N(-22, -25.8), N(42.5, 39.5)), rr=4, top=r+N(43.8, 41), bot=(vx, N(-22, -25.8)))
    dx = N(39.4, 41.6); xd = dx+r+N(45.4, 41); xc = dx+r+N(24.6, 21.8); dw = N(33, 28.6); d0 = N(-5.6, -7.6); dc = r+N(18.4, 17); dt = N(28, 27)+r; g('da_dha', dx+N(66, 74), danda(xd, yst, TT[0]), P(hang(xd, yst, TT[0], xc, xc-dx-r, db)[0]+f'270 L {tailx(dx+tx, db+14+sp, dx+te, 1.2, db)} {db}', 90, 90), tail(dx+tx, db+14+sp, dx+te, 1.2), P(f'A {dc} {(N(69, 62)+dw)/2} {dc-r} {(N(69, 62)-dw)/2} {N(48, 56)} 270 L {dt} {dw}', 'sq', 90, .5*lean), P(f'M {dt} {dw} L {r+N(20.6, 19.4)} {dw} A {r+N(20.6, 19.4)} {(dw+d0)/2} {N(20.6, 19.4)} {(dw-d0)/2} 90 270 C {r+N(36, 34)} {d0} {xc-N(6, 5)} {N(4, 2)} {xc} {db}', 90, None, .5*lean), rr=2, top=xd, bot=(dx+te-8, -2))
    y2 = N(42, 37.8); xd = r+N(38.8, 35); F2 = N(7.2, 6.6); t0, t1 = r+N(33, 33.5), r+N(51, 55); lc = r+N(20.4, 19.4); g('da_da', t1+N(4, 6), *hung(xd, r+N(17, 16), N(17, 16), y2, f'270 L {r+N(26, 25)} {y2}', 90), P(f'M {r+N(26, 25)} {y2} L {lc} {y2} A {lc} {(y2+F2)/2} {lc-r} {(y2-F2)/2} 90 270 L {tailx(t0, F2+13+sp, t1, -8, F2)} {F2}', 90, 90, .5*lean), tail(t0, F2+13+sp, t1, -8), l=8, rr=2, top=xd, bot=(28, 2))
    y2 = N(38, 33.6); xd = r+N(38, 35.6); mb, ml = N(13.4, 7), N(-17, -23.6); ka_ = N(17.4, 19.8); mk = r+N(40.2, 41.4); a = max(8, r+2.5); w = 2*r+N(74.8, 81); g('da_ma', w, *hung(xd, r+N(17.4, 16.4), N(17.4, 16.4), y2, f'270 L {mk-a} {y2} A {mk-a} {y2-a} {a} {a} 90 0 L {mk} {mb}', 0), ('box', mk+r-2*rh, (mb+ml)/2, mk+r, mb+.3), plug(mk, mb, (3.3, 4.1, 5.4, 7.), (-.5, -.5, -.5, -.5)), knob(mk-ka_, (mb+ml)/2, ka_, (mb-ml)/2), *barl(mk-ka_, mk, mb, w-r), S(w-r, N(-22, -26)), top=w-r)
    # ha with a letter in its arms: the upright, the first round and the sweeping tail stay
    y1 = Y(42.5); xn = r+N(42.6, 36); dx = N(58.6, 62); wm = 2*r+N(74.6, 84.4); arm_ = lambda x1: hung(xn, hc, ha_, y1, f'270 L {x1} {y1}', None); wn = 2*r+N(73, 80)          # ha hands its waist to the loop of ma or na
    g('ha_ma', dx+wm, *arm_(dx+r-1.2), q0(), *drop_(dx+c1, (yb+lb)/2, yb), plug(dx+c1, yb, (4.2, 5.3, 6.7, 8.5), (-.5, -.5, -.5, -.5)), knob(dx+c1-la_, (yb+lb)/2, la_, (yb-lb)/2), *barl(dx+c1-la_, dx+c1, yb, dx+wm-r), S(dx+wm-r), top=dx+wm-r)
    g('ha_na', dx+wn, *arm_(dx+r-1.2), q0(), open_(dx+r+na_, (yn+nb)/2, na_, (yn-nb)/2), *barl(dx+r+na_, dx+r+2*na_-2, yn, dx+wn-r), S(dx+wn-r), top=dx+wn-r)
    q0r = P(f'M {r+N(28.4, 32)} {y1} L {r+N(26, 29.8)} {y1} C {r+N(11, 13)} {y1} {r} {y1-9} {r} {(y1+hb)/2} C {r} {hb+9} {r+12} {hb-N(0, 1.2)} {r+27} {hb-N(0, 1.2)} C {r+N(36, 33)} {hb-N(0, 1.2)} {r+N(43, 38)} {hb+N(2.4, -1.1)} {r+N(49, 43)} {hb+N(7.6, .5)}', 90, 'sq', .45*lean); ha2, hb_ = N(17, 20.4), N(13.5, 11.6); g('ha_ra', N(62, 72.4), danda(xn, ysd, AL), P(hang(xn, ysd, AL, hc, ha_, y1)[0]+f'270 L {r+30} {y1} A {r+30} {y1-hb_} {ha2} {hb_} 90 0 C {r+30+ha2} {y1-hb_*N(1.62, 1.5)} {r+30+ha2*N(.62, .78)} {y1-hb_*N(1.98, 1.84)} {r+30-ha2*N(.02, -.3)} {y1-hb_*N(2.2, 2.02)}', 90, 'sq'), q0r, rr=6, top=xn, bot=(r+27, hb-h/2))
    hq = lambda b0: P(f'M {r+34} {y1} L {r+27} {y1} C {r+11} {y1} {r} {y1-11} {r} {y1-30} C {r} {b0+20} {r+13} {b0+5} {r+N(34, 33)} {b0}', 90, 60, .45*lean)
    yx, yr, kw, yy = r+N(49, 49), r+N(56.4, 62.4), N(12.5, 14), r+N(87.4, 95.4); ky, by_, kx = N(15, 11.6), N(-10.6, -15), N(11.4, 12.6); ka = yr-kw; w = yy+r; g('ha_ya', w, *hung(yx, hc, ha_, y1, f'270 L {ka} {y1} A {ka} {(y1+ky)/2} {kw} {(y1-ky)/2} 90 -90 A {ka} {(ky+by_)/2} {kx} {(ky-by_)/2} 90 270 C {ka+.62*(yy-ka)} {by_} {yy} {by_+8} {yy} {by_+25} L {yy} 40', 0, .5*lean), hq(N(-27, -30)), S(yy, N(-15, -21)), top=yy)          # one stroke that turns twice, as the hand writes it
    vx = r+N(61, 65.6); va_ = N(16.8, 18.2); w = vx+r; g('ha_va', w, *hung(r+N(51, 48), hc, ha_, y1, f'270 L {vx-24} {y1} A {vx-24} {y1-24} 24 24 90 0 L {vx} {N(-10, -17.6)}', 0, .4*lean), hq(N(-24, -28)), ring(vx-va_, N(11.6, 6), va_, N(15, 13.8), N(.95, .88)), rr=8, top=r+N(51, 48), bot=(30, -20))
    # nna: one level stroke, one hook, the second hook hangs under the first
    dx = 2*r+2*na_+N(7, 5); w = dx+2*r+N(73, 81.4); g('na_na', w, no, open_(dx+r+na_, (yn+nb)/2, na_, (yn-nb)/2), *barl(r+na_, r+2*na_-2, yn, dx+r), *barl(dx+r+na_, dx+r+2*na_-2, yn, w-r), L_(dx+r-1, yn+(1-thn)*h/2, dx+r+na_+1, thn), S(w-r), l=6, top=w-r)
    # tta over tta: a true stack
    xc = r+N(31.6, 28.6); xt = r+N(41.4, 38); y1, y3 = N(25.6, 21), N(-20.6, -25.4); up_ = hung(xt, xc, xc-r, y1, '336', 'sq', .6*lean, al=TT[0], ys=yst); g('tta_tta', xc+xc, *up_, L_(xc-9, y1, xc), P(f'A {xc} {(y1+y3)/2} {xc-r} {(y1-y3)/2} 90 337', None, 'sq', .6*lean), rr=2, top=xt, bot=(xc, y3-h/2))
    g('tta_ttha', 2*xc, *up_, ring(xc, (y1+y3)/2, xc-r-1, (y1-y3)/2), rr=2, top=xt, bot=(xc, y3-h/2))
    # dda over dda, dda over ddha: one line that turns; every turn has the same height
    k = .94; xd = r+N(45, 43); y2, y4, y6 = N(16.6, 14.4), N(-5.6, -10.4), N(-35, -39); a1 = N(12.6, 11.8); x1 = r+N(7, 9)+a1; a2 = N(20, 19); x2 = r+N(53.4, 53)-a2; w = 2*r+N(53.4, 53); one = (danda(xd, ysd, AL), P(ess(xd, ysd, x1, a1, N(11, 10.4), x2, a2, y2, AL, 5, r-.4, 1.05, 38)[0], 90, 'sq', .5*lean, k))          # two letters, each at its own size, the second hangs from the first
    b1, b3 = (y2-y4)/2, (y4-y6)/2; g('dda_dda', w, *one, P(f'M {x2} {y2} L {x1} {y2} A {x1} {y2-b1} {a1} {b1} 90 270 L {x2-3} {y4} A {x2-3} {y4-b3} {a2+3} {b3} 90 -90 C {x2-.62*a2} {y6} {r+9} {y6+5} {r-.4} {y6+N(17, 15)}', None, 'sq', .4*lean, k), l=8, rr=6, top=xd, bot=(x2, y6-h/2))
    y6 += 1; xq = r+N(41, 42); qx, qy = N(16.4, 16.4), N(15.4, 14.6); lc = r+N(27, 26); g('dda_ddha', max(w, xq+qx+r), *one, P(f'M {x2} {y2} L {lc} {y2} A {lc} {(y2+y6)/2} {lc-r} {(y2-y6)/2} 90 180 A {lc+4} {(y2+y6)/2} {lc+4-r} {(y2-y6)/2} 180 270 L {xq} {y6}', None, None, (.4*lean, 0, .1, 6, 14), k), ring(xq, y6+qy, qx, qy, k), l=8, rr=6, top=xd, bot=(lc, y6-h/2))
    # ra with u and uu
    x = N(43.5, 49); q = (bend(x, rN, 9), legs(rN, N(52, 56.5))); a = 16+.3*D; b = 17+.1*D; c = x+3+a+1; z = Y(63); ra_ = .58+max(0, 9-v)*0.015; g('ra_u', c+a+r, *q, P(f'M {c-1-.5*a-.866*ra_*a} {z+.866*b-.5*ra_*b} '+ln(c-1-.5*a-.866*ra_*a, z+.866*b-.5*ra_*b, c-1-.5*a, z+.866*b)+f'A {c-1} {z} {a} {b} 120 -34', None, 'sq', (.3*lean, 4, 30), .94), l=5, rr=8, top=x+1)
    b = 11.5+.35*D; z = Y(62); c = x+3+r*.2+b+4-.98*max(0, 10.4-v); e = c+31+.5*D; g('ra_uu', e+r+1, *q, P(f'A {c} {z} {b} {b} -42 -270 C {c+16} {z+b} {e-4} {z-6} {e} {z-31}', 'sq', 'sq', .35*lean, .92), l=5, rr=5, top=x+1)
    # ---- figures
    n0 = lambda n, w, *q: g(n, w, *q, l=9, rr=9, head=0)
    a = 31+.3*D; n0('zero', 2*a+v, ring(a+r, 43, a, 31))
    y = Y(47); a = 23+.2*D; b = (hi-y)/2; n0('one', max(56+.4*D, a*2+v+3), ring(a+r+2, y+b, a, b), P(f'M {a+r+1.9} {y} L {9+max(0, 1.5*(6.75-v))} {y}', None, 45, 0), legs(y, 51+.3*D, 9+max(0, 1.5*(6.75-v)))); n0('two', 57+.4*D, P(f'A 28 {(hi+y)/2} {25+.2*D} {(hi-y)/2} 146 -90 L 9 {y}', 'sq', 45, .45*lean), legs(y, 52+.3*D))
    y = Y(57)+.12*D; b = 19-.25*D+h/2; c = 28+.2*D; n0('three', 58+.4*D, P(f'A 27 {(hi+y)/2} {19+.2*D} {(hi-y)/2} 150 -90 L 19 {y}', 'sq', 90), P(f'M 19 {y} L {c} {y} A {c} {(y+b)/2} {24+.2*D} {(y-b)/2} 90 -90 L 12 {b}', 90, 45, .3*lean), drop(b, 12, 44+.3*D))
    a = 21+.3*D; b = 20.5; c = 34+.3*D; z = h/2+2*b-1; n0('four', 2*c, ring(c, h/2+b-1, a, b), P(f'A {c} {z+28} {29+.2*D} 28 146 394', 'sq', 'sq', .55*lean))
    b = 28; f = 15.5; n0('five', 71+.5*D, P(f'M {r} 100 L {r} {f+b} A {r+b} {f+b} {b} {b} 180 270 L {50+.3*D+min(3, .75*r)-(-1.2 if v < 5 else 0)} {f}', 0, 90), P(f'M {50+.3*D} 58 L {50+.3*D} {f+10} C {50+.3*D} {f+1} {57+.4*D} 9 {66+.4*D} 1', 0, 45, leg, .97))
    y = Y(55); c = 27+.2*D; f = 9+h/2; n0('six', 59+.54*D, P(f'A 26 {(hi+y)/2} {18+.2*D} {(hi-y)/2} 34 270 L 38 {y}', 'sq', 90), P(f'M 38 {y} L {c} {y} A {c} {(y+f)/2} {c-r-1} {(y-f)/2} 90 270 L {tailx(37+.38*D, f+13+sp+N(0, 2.2), 55+.54*D, -3, f)} {f}', 90, 90, .5*lean), tail(37+.38*D, f+13+sp+N(0, 2.2), 55+.54*D, -3))
    a = 33+.4*D; q = 14.5+.46*D; z = 47; n0('seven', 2*a+v, P(f'M {rh} 100 L {rh} {h/2+a-1} A {r+a} {h/2+a-1} {a+ga} {a+gb} 180 270 A {r+a} {z} {a+ga} {z-h/2+1+gb} 270 360 A {r+2*a-q} {z} {q+ga} {q+gb} 0 360', 0, None, .7*lean, thn))
    n0('eight', 63+.3*D, P(f'M {48+.1*D} 98 C {25+.2*D} 82 {r} 57 {r} 34 A {r+28+.1*D} 34 {28+.1*D} {35-h/2} 180 302', 'sq', 'sq', .45*lean))
    y = Y(50); a = 22+.2*D; b = (hi-y)/2; c = a+r+2; n0('nine', 57+.7*D, ring(c, y+b, a, b), P(f'A {c} {y+b} {a} {b} 200 270 C {c+N(16, 20)} {y} {49+.62*D} {y-N(16, 21)} {47+.6*D} 0', None, 0, .35*lean, NINE[1]))          # the tail starts just inside the ring, so its lower edge leaves the ring without a bump
    # ---- om, the silent a, the ring of an abbreviation
    y = Y(56); c = 32+.2*D; a = 27+.2*D; b = (y-h/2)/2; k = .97; om = [P(f'A 29 {(hi+y)/2} {19.5+.2*D} {(hi-y)/2} 150 -90 L 18 {y}', 'sq', 90), P(f'M 18 {y} L {c} {y} A {c} {y-b} {a} {b} 90 -141', 90, 'sq')]; e = c+a+33+.5*D
    om.append(P(f'M {c+a-.5+.12*D-N(0, 2)} {Y(N(31, 38))} C {c+a+4+.1*D+N(0, 2)} {Y(N(44, 48))} {c+a+N(10, 12)} {Y(52)} {c+a+N(17, 19)} {Y(52)} C {c+a+26} {Y(52)} {e} {Y(43)} {e} {Y(31)} C {e} {Y(20)} {c+a+25} {Y(12.5)} {c+a+16} {Y(11.5)}', None, 'sq', .3*lean, .95)); mx = c+a+16+.35*D; my = 87+.2*D
    moon = lambda x, y, a, k: P(f'A {x} {y+a} {a} {a} 194 346', 0, 0, 0, k); g('om', e+r, *om, moon(mx, my, 16+.3*D, .9), ('gem', mx, my+20+gd*.6+.3*D, gd*.9), l=8.5, rr=8.5, head=0)
    y = Y(56); g('avagraha', 60+.5*D, P(f'M {53+.4*D} {hi} L 29 {hi} A 29 {(hi+y)/2} 21 {(hi-y)/2} 90 270 L {34+.4*D} {y} A {34+.4*D} {(y+h/2)/2} {25.5} {(y-h/2)/2} 90 -140', 90, 'sq', .55*lean), rr=8.5, head=0); a = 13+.3*D; g('abbr', 2*a+v*.9, ring(a+r*.9, Y(48), a, a, N(.9, .74)), l=8.5, rr=8.5, head=0)
    # ---- the signs that stand on the line
    g('aaMatra', v, S(r), l=12, top=r); g('danda', v, S(r, 0, 100), l=25, head=0, top=r); g('ddanda', 2*v+16, S(r, 0, 100), S(r+v+15, 0, 100), l=25, head=0, top=r)
    kv = (.95-.2*hv, .95-.14*hv); ii = (18+.3*D); th = 139-h*kv[1]/2; b = 19+.1*D; g('iiMatra', v, S(r), P(f'M {r} 95 L {r} {th-b} A {r-ii} {th-b} {ii} {b} 0 180 L {r-2*ii} {th-b-4}', None, 0, .35*lean, kv), l=12, top=r)
    ho = 100-min(3, .55*hd); up_ = .115*D-.336*max(0, 10.5-v); FL = -33-.6*D; A = lambda dx: P(f'M {-31+dx} {135.5-up_} C {-15+dx} 128.5 {-3+dx} 114 {dx} {ho}', 45, 0, .35*lean, kv); g('oMatra', v, S(r), A(r), l=12, top=r)
    k2 = (.84-.14*hv, .88-.13*hv); B2 = lambda dx: (P(f'M {-22+dx} {139-up_} C {-9+dx} {129-.7*up_} {1.2+dx} 113 {2+dx} {ho}', 45, 0, .3*lean, k2), P(f'M {-41+dx} {121.5} C {-27+dx} 118.5 {-11+dx} 108.5 {-1+dx} {ho}', 45, 0, .3*lean, k2)); g('auMatra', v, S(r), *B2(r), l=12, top=r); g('oCandra', v, S(r), moon(r, 108+.17*D, 24+.02*D, .92-.06*max(0, hv)), l=12, top=r); g('visarga', 2*gd, ('gem', gd, 23, gd), ('gem', gd, 68, gd), l=11, rr=10, head=0)
    def iM(L):
        """a stem and one arch that comes down over the upright of the letter it belongs to, whatever the way"""
        L -= r; a = L*.43; b = L-a-1; u = 139-h*kv[1]/2; c = u-30+h*.2; e = 22; return dict(w=v, q=[S(r), P(f'M {r} 95 L {r} {c} A {r+a} {c} {a} {u-c} 180 90 A {r+a} {c} {b} {u-c} 90 {e}', None, 45, .45*lean, kv)], l=12, r=12, head=(None, None), top=None, bot=None, x0=0)
    # ---- the signs above and below: they stand on x = 0, the middle of the upright they belong to
    m = lambda n, *q: G.__setitem__(n, dict(q=list(q), mark=1)); m('eMatra', A(0)); m('aiMatra', *B2(0)); y0 = 100+2*gd; ge = gd*(1-.1*hv); m('anusvara', ('gem', 0, y0+1, gd)); xe = ge+r+4; m('anusvara.e', ('gem', xe, y0+4, ge)); m('anusvara.m', ('gem', xe-3, y0+4, ge)); m('anusvara.a', ('gem', xe-.5*hv, y0+4, ge))
    hb = 100-h*kv[1]/2; hk = lambda x, a, b, e=42: P(f'M {x+5} {hb} L {x} {hb} A {x} {hb+b} {a} {b} 270 {e}', 90, 45, .5*lean, kv); m('reph', hk(0, 14.5+.25*D, 15.5)); m('reph.i', hk(10, 14.5+.25*D, 15.5)); m('reph.k', hk(2, 10.8+.4*D, 12.2+.2*D))
    a = 12+.6*D; b = 14+.15*D; ft = 100-.5*hd; m('reph.m', P(f'M {-r*.6} {ft} L {-r*.6} 108 A {a-r*.6} 108 {a} {b} 180 42', 0, 45, .3*lean, (.92-.3*hv, .92-.3*hv))); a = 14+.6*D-.28*r; x = .08*r; m('reph.ii', P(f'M {x} {ft} L {x} 107 A {a+x} 107 {a} {15+.2*D} 180 42', 0, 45, .35*lean, kv))          # both stand in the headline. After the long i the hook grows out of the upright itself, so that no step shows beside it
    rt = dict(reph=14.5+.25*D, **{'reph.k': 2+10.8+.4*D, 'reph.m': 2*(12+.6*D)-r*.6})
    for n, k in ('anusvara.r', 'reph.m'), ('anusvara.k', 'reph.k'), ('anusvara.i', 'reph'): m(n, ('gem', rt[k]*(.94 if k != 'reph.m' else .97)+r*.8+2.2+ge, y0+4, ge))
    gn = ge*NEST[1]; gp = NEST[0]*N(7.2, 4.6); a = gn+gp+r*kv[0]; tn = 100+2*gn+1.7*gp+h*kv[1]/2; yn = 100+gn+.85*gp
    cn, bn = (tn+hb)/2, (tn-hb)/2; x = a-r*.95; m('reph.p', P(f'M {x+1} {hb} L {x} {hb} A {x} {cn} {a} {bn} 270 {NEST[2]}', 90, 45, .5*lean, kv)); m('anusvara.k', ('gem', x+NEST[3]*gp, yn, gn))          # it curls up from the headline
    x = a; m('reph.n', P(f'M {x-a} 97 L {x-a} {cn-2} A {x} {cn-2} {a} {bn+2} 180 {NEST[2]}', 0, 45, .4*lean, kv)); m('anusvara.r', ('gem', x+NEST[3]*gp, yn, gn))          # after a sign that comes from the left it stands on the upright
    tu = min(3, h*kv[1]/2-.2); a = (tu-FL-h*kv[1]/2)/2; m('uMatra', P(f'A -1 {-a+tu} {a} {a} 143 -90 C {-9} {-2*a+tu} {-19} {-2*a+tu+4} {-26} {-2*a+tu+10.5}', 'sq', 45, .45*lean, kv)); a = (3-FL-h*kv[1]/2)/2; m('uMatra.r', P(f'M 0 6 C {.6*a} 4 {a} {-a*.45} {a} {-a+2} A 0 {-a+3} {a} {a} 0 -90 C {-9} {-2*a+3} {-19} {-2*a+7} {-26} {-2*a+13.5}'.replace(f'{a} {-a+2} A', f'{a} {-a+3} A'), 90, 45, .45*lean, kv))
    tk = lambda x: min(3, h*(.93-.2*hv)/2-.2) if x < 0 else 3; ak = lambda x: (tk(x)-FL-h*(.93-.2*hv)/2)/2; uu = lambda x: P(f'A {x} {-ak(x)+tk(x)} {ak(x)} {ak(x)} -62 -270 C {x+1.35*ak(x)} {tk(x)} {x+31} {-10} {x+35} {FL+3.6}', 'sq', 'sq', .45*lean, (.93-.26*hv, .93-.2*hv)); m('uuMatra', uu(-1)); m('uuMatra.r', uu(4+.4*v))
    ri = lambda x, d='': P(d+f'A {x} {-ak(x)+tk(x)} {ak(x)} {ak(x)} 90 312', 0 if d else 'sq', 'sq', .45*lean, (.93-.26*hv, .93-.2*hv)); m('riMatra', ri(-1)); m('riMatra.r', ri(2+.3*v)); Hc_ = N(31.5, 36); kd_ = (.9-.27*hv, .9-.24*hv); kc_ = (kv[0]*.93, kv[1]*.9); ct_ = -h*kd_[1]/2; ac_ = (Hc_-h*kd_[1])/2; xc_ = -4
    m('uuMatra.d', P(f'A {xc_} {ct_-ac_} {ac_} {ac_} -62 -270 C {xc_+1.4*ac_} {ct_} {xc_+27.5} {ct_-.33*Hc_} {xc_+31} {-Hc_+3.4}', 'sq', 'sq', .45*lean, kd_)); m('riMatra.d', P(f'A {xc_+3} {ct_-ac_} {ac_} {ac_} 90 312', 'sq', 'sq', .45*lean, kd_))
    cu_ = -h*kc_[1]/2; au_ = (Hc_-h*kc_[1])/2; m('uMatra.d', P(f'A 0 {cu_-au_} {au_} {au_} 143 -90 C {-8} {cu_-2*au_} {-17} {cu_-2*au_+3.6} {-23.5} {cu_-2*au_+9.6}', 'sq', 45, .45*lean, kc_)); gs_ = gd*N(.94, .82); m('nukta.d', ('gem', 0, -gs_, gs_)); a = 11.5+.3*D; b = 11+.1*D; k = (.86-.26*hv, .86-.26*hv); m('rriMatra', P(f'A -1 {3-b} {a} {b} 90 270 L 10 {3-2*b}', 'sq', 90, .3*lean, k), P(f'M 10 {3-2*b} L 0 {3-2*b} A 0 {3-3*b-1} {a+1.5} {b+1} 90 312', 90, 'sq', .3*lean, k))
    for n, two in ('liMatra', 0), ('lliMatra', 1):          # the same letter, small, under the line
        q, tp, w = li(two, k=1, o=1.5+.4*D); z = .62; m(n, *[(p[0], small(p[1], z, -tp*z, -6-U*z), *p[2:5], .74-.1*hv) for p in q])
    m('udatta', ('box', -r*.75, 108, r*.75, 130)); m('anudatta', ('box', -19, -8-h*.8, 19, -8)); m('candra', moon(0, 107, 22+.1*D, .9-.2*hv)); m('candrabindu', moon(0, 107, 22+.35*D, .9-.2*hv), ('gem', 0, 107+22+.35*D+gd*.55, gd*.88))
    a = 13.5+.35*D; p1 = gd*(.76-.06*hv); sb = lambda x, y: (moon(x+a+r*.5, y, a, .78-.2*hv), ('gem', x+a+r*.5, y+a+3+p1*.7, p1)); m('candrabindu.e', *sb(r+3, 109))
    for n, k in ('candrabindu.r', 'reph'), ('candrabindu.q', 'reph.m'), ('candrabindu.k', 'reph.k'): m(n, *sb(rt[k]+r*.6+2, 109))
    m('anusvara.c', ('gem', 0, 107+22+.35*D+gd*.55, gd*.88)); m('candrabindu.c', *sb(-a-r*.5, 107+17+.2*D)); m('nukta', ('gem', 0, -4.5-gd, gd))
    dn = -FL-5-.35*v*(.86-.2*hv); m('halant', P(f'M -2 -5 L {-2+dn} {-5-dn}', 'sq', 'sq', 0, (.86-.2*hv, .9-.2*hv))); m('halant.d', P(f'M -2 -17 L {-2+dn} {-17-dn}', 'sq', 'sq', 0, (.86-.2*hv, .9-.2*hv)))
    UNDER = {'floor': (4.0, 4.0), 'k': (0.97, 0.13, 0.97, 0.22)}
    KU = (UNDER['k'][0]-UNDER['k'][1]*hv, UNDER['k'][2]-UNDER['k'][3]*hv)
    def under(n, new, tx, ty, xe, ye, yb):          # n: the letter; its tail starts at tx ty and would end at xe ye; yb: the lower edge of its bowl
        z = G[n]; q = z['q'][:-1] if n != 'da_ra' and n != 'da_dha' else [y for i, y in enumerate(z['q']) if i != 2]; fl = min(FL-N(*UNDER['floor']), yb-N(46, 52)); lo_ = fl+h*KU[1]/2; tp_ = yb-N(16.5, 16)-h*KU[1]/2-(N(6.5, 3) if n == 'da_ra' else 0)
        if n == 'da_ra': q = q[:-1]+[P(f'M {48+.2*D} {db+3.5} C {42.6+.2*D} {db-3.2} {36+.1*D} {db-10.6} {29} {db-16.6}', None, 'sq', None, .92)]          # with a sign below, the leg of ra is a little shorter
        def meet(o, X, Y_):          # the bowl ends exactly on the tail it runs into
            t = o[1].split() if o[0] == 'pen' else []
            return (o[0], ' '.join(t[:-2]+[repr(tx+(ty-float(t[-1]))*(X-tx)/(ty-Y_)), t[-1]]), *o[2:]) if t and t[-3] == 'L' and abs(float(t[-1])-h/2-yb) < .01 else o
        put = lambda e, *w, more=0, to=None: G.__setitem__(new+e, dict(z, q=[*(q if to is None else [meet(o, *to) for o in q]), *w], top=z['top'], bot=None, w=z['w']+more))
        gu, fu, th = N(11.0, 11.5)+(4 if n == 'da_ra' else 0), fl, math.radians(N(66, 70)); tu_ = yb-gu-h*kv[1]/2; bu = (tu_-fu-h*kv[1]/2)/2; cy_ = tu_-bu; yt = cy_+bu*math.sin(th); xt = tx+(ty-yt)*(xe-N(0, 4.5)-tx)/(ty-ye); cx_ = xt-bu*math.cos(th)
        uf = N(0, 1.8); put('_u', P(f'M {tx-uf*(xt-tx)/(ty-yt)} {ty+uf} L {xt} {yt}', 45, 0, leg, .97), P(f'A {cx_} {cy_} {bu} {bu} 143 -90 C {cx_-.5*bu} {cy_-bu} {cx_-1.13*bu} {cy_-.75*bu} {cx_-1.57*bu} {cy_-.34*bu}', 'sq', 45, .45*lean, kv), more=N(.7, .6), to=(xt, yt))
        xe_ = xe-N(0, 4.5); sl = (xe_-tx)/(ty-ye); yl = fl+3.6; xl = xe_+(ye-yl)*sl*1.06; uf = N(0, 1.8); long_ = P(f'M {tx-uf*sl} {ty+uf} C {tx+(xl-tx)*.3} {ty-(ty-yl)*.3} {tx+(xl-tx)*.64} {ty-(ty-yl)*.65} {xl} {yl}', 45, 'sq', leg, .97-.1*hv)
        b2 = (tp_-lo_)/2; a2 = b2*1.04; yj = tp_-N(6.3, 5.4); xj = tx+(ty-yj)*sl*1.03; cx2 = xj-a2*N(1.16, 1.25); cy2 = lo_+b2
        branch = lambda xj, yj, bx, by, cx2, e: P(f'M {xj} {yj} C {xj-N(bx*3.2, 4.6)} {yj+N(by*3.2, 1.8)} {cx2+N(.47, .56)*a2} {tp_} {cx2} {tp_} A {cx2} {cy2} {a2} {b2} 90 {e}', 45, 'sq', .5*lean, KU); n_ = math.hypot(xl-tx, ty-yl); put('_uu', long_, branch(xj+(N(.25, .6) if n == 'da_da' else 0), yj, (xl-tx)/n_, (ty-yl)/n_, cx2, 298), to=(xl, yl))
        yf = tp_-N(8.1, 7.2); xf = xe+N(1.6, .6); xj = tx+(ty-yj)*(xf-tx)/(ty-yf); cx2 = xj-a2*N(1.2, 1.42)
        n_ = math.hypot(xf-tx, ty-yf); bx_ = (xf-tx)/(ty-yf); up_ = N(0, 1.8); put('_ri', P(f'M {tx-up_*bx_} {ty+up_} C {tx+(xf-tx)*.3} {ty-(ty-yf)*.3} {tx+(xf-tx)*.64} {ty-(ty-yf)*.65} {xf} {yf}', 45, 45, leg, .97), branch(xj+(N(.12, .3) if n == 'da_ra' else 0), yj, (xf-tx)/n_, (ty-yf)/n_, cx2, N(312, 303)), to=(xf, yf))
    w = N(66, 74); db = N(17.8, 17.4); tx = N(45.5, 48); te = N(62.5, 69); under('da', 'da', tx, db+14+sp, te, 1.2, db-h/2)
    F2 = N(7.2, 6.6); under('da_da', 'da_da', r+N(33, 33.5), F2+13+sp, r+N(51, 55), -8, F2-h/2); dx = N(39.4, 41.6); under('da_dha', 'da_dha', dx+tx, db+14+sp, dx+te, 1.2, db-h/2); under('da_ra', 'da_ra', tx+1, db+18+.15*D+sp, te, 5, db+4-h/2)
    # ---- ra under a letter: a stroke that falls to the left from the foot of the upright, or a roof under a letter that has none
    lo = lambda x, y=17, k=1.: P(f'M {x} {y} C {x-8*k} {y-7.6*k} {x-17.5*k} {y-18*k} {x-(27+.3*D)*k} {y-(28+.3*D)*k}', None, 'sq', None, .92-.06*hv)
    rf = lambda x, y: (P(f'M {x} {y} C {x+6} {y-5} {x+13} {y-12} {x+21+.4*D} {y-20-.4*D}', None, 'sq', 0, .88-.12*hv), P(f'M {x} {y} C {x-6} {y-5} {x-13} {y-12} {x-21-.4*D} {y-20-.4*D}', None, 'sq', 0, .88-.12*hv))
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
