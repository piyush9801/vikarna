"""Letters that join: a first letter without an upright of its own and the letter that follows it, and the short ra of Marathi.
Every one is made of strokes that the single letters already have. The first letter stays whole; the second gives up its headline.
Side by side with ya; at the lower left of da; one under the other for the rest, never deeper than tta over ttha."""
import math
def squeezed(d, k, y0=100.):
    """the same path, its heights drawn together towards y0"""
    t = d.split(); o = []; i = 0; z = lambda y: y0-(y0-y)*k
    while i < len(t):
        if t[i].isalpha(): op = t[i]; o.append(op); i += 1; continue
        if op == 'A': a = [float(x) for x in t[i:i+6]]; o += [a[0], z(a[1]), a[2], a[3]*k, a[4], a[5]]; i += 6
        else: o += [float(t[i]), z(float(t[i+1]))]; i += 2
    return ' '.join(map(str, o))
def meet(e, wr):          # e: the names of write(), wr: those of written()
    N, D, Y, g, half, P, S, L_, s_, r, h, v, rs, fx, F, hi, lean, thn, hang, hung, danda, ring, knob, barl, drop_, ess, rad, ringed = (e[k] for k in 'N D Y g half P S L_ s_ r h v rs fx F hi lean thn hang hung danda ring knob barl drop_ ess rad ringed'.split())
    from akshar import TT, NECK          # how steeply the stroke of tta and da leaves the foot of the upright
    AT, yst, AL, ysd = TT[0], e['yst'], e['AL'], e['ysd']; cut_, st_ = e['cut_'], e['st_']; G = e['G']
    # ---- before ya: one stroke leaves the foot of the upright, goes round and comes back to the point of ya; the cup of ya runs on from there
    AJ = 7.; ysj = e['ys_'](N(75.8, 71.6), AJ)          # before ya the two strokes that meet under the upright continue each other: same place, same slope
    def yy(x, y, al, X, yt=None, y0=None, a0=90):          # from (x, y), rising at al degrees; X: the left edge of ya
        yt = N(74.4, 69.4) if yt is None else yt; y0 = N(45, 42.2) if y0 is None else y0; a = N(14.6, 15); xa = X+N(18.4, 24); w = 2*r+N(50, 55.4); d = xa-x; q = rad(al); k = .42*d; yt = min(max(yt, y+.47*d*math.tan(q)), y+.60*d*math.tan(q)); b = (yt-y0)/2          # as high as the slope carries it: lower, and the stroke would rise and fall back; higher, and it would swing up twice
        a2 = (w-v)/2; b2 = min(a2-1.5, y0-h/2-F-1.5)
        return (P(f'M {x} {y} C {x+k*math.cos(q)} {y+k*math.sin(q)} {xa-k} {yt} {xa} {yt} A {xa} {yt-b} {a} {b} 90 -90 L {X+h/2/fx} {y0}', a0, 45, 0),
                P(f'M {X+r} {st_(y0)} L {X+r} {F+b2} A {X+w/2} {F+b2} {a2} {b2} 180 360 L {X+w-r} 62', cut_, 0, .8*lean), S(X+w-r)), X+w
    def with_ya(n, X, x, y, al, *q, **k): z, w = yy(x, y, al, X, **k); g(n, w, *q, *z, l=G[n.split('_')[0]]['l'], top=w-r)
    air = N(9, 6.6)
    xc = r+N(27.6, 26); xt = r+N(40.4, 38.4); with_ya('tta_ya', 2*r+N(50.6, 48)+air, xt, ysj-r*math.tan(rad(AJ)), AJ, danda(xt, ysj, AJ), P(hang(xt, ysj, AJ, xc, xc-r, N(11.4, 13.2)+e['dh'])[0]+N_(322, 318, D), 90, 135))
    xc = r+N(27, 26); xt = xc+N(9.6, 9.4); al = N(NECK[2], NECK[3]); yt = N(NECK[4], NECK[5]); with_ya('ttha_ya', 2*xc+air, xt, e['ys_'](yt, al)-r*math.tan(rad(al)), al, *ringed(xc, xc-r, xt, yt, N(11.4, 13.2)+e['dh']))
    xd = r+N(45, 44); a1, a2 = N(14.4, 14), N(20.6, 20.6); y2, yb = N(42.6, 40), N(5.6, 7.6); w = 2*r+N(56, 57); x2 = w-r-a2; b2 = (y2-yb)/2; xe, ye = r-.4, yb+N(1.34, 1.24)*b2; k2 = .33*math.hypot(x2-xe, ye-yb); ps = rad(N(48, 42)); ex, ey = xe+k2*math.cos(ps), ye-k2*math.sin(ps); d1 = math.sqrt(max(1, 2/3*(ey-yb)/(b2/a2**2)))
    with_ya('dda_ya', w+air-N(1, 0), xd, ysd-r*math.tan(rad(AL)), AL, danda(xd, ysd, AL), P(hang(xd, ysd, AL, r+N(8.6, 10)+a1, a1, y2)[0]+f'270 L {x2} {y2} A {x2} {y2-b2} {a2} {b2} 90 -90 C {x2-d1} {yb} {ex} {ey} {xe} {ye}', 90, 45))
    yb = N(6, 7.4); xd = r+N(42, 39.6); xq = r+N(41, 42); qx, qy = N(16.4, 18), N(18.4, 17.4); xc = r+N(28.6, 26.8); bx = r+N(41, 34); qh, cyt, ryt = hang(xd, ysj, AJ, xc, xc-r, yb)
    with_ya('ddha_ya', xq+qx+r+air, xd, ysj-r*math.tan(rad(AJ)), AJ, danda(xd, ysj, AJ), P(qh+f'180 A {bx} {cyt} {bx-r} {ryt} 180 270', 90, None), L_(bx-2, yb-e['gb'], xq, thn), e['open_'](xq, yb+qy, qx, qy))
    q = G['cha']['q']; w = G['cha']['w']; qa = N(19.2, 19.4)
    of = min(1., v/11.9); with_ya('cha_ya', w+air, w-r-qa+qa*math.cos(rad(46))+N(2.6, 3.4)*of, N(51.6, 47.8)+N(19.4, 18.4)*math.sin(rad(46))+N(1.4, 1.6)*of, 22, *q, a0=None)          # of: a thin stroke starts close to the middle of the ring, or its end looks out
    # ---- half lla: both rounds, without the upright; it touches whatever follows
    a = N(26.2, 26.6); U = e['U']; m = (U+F)/2; half('lla.h', ring(a+r, m, a, (U-F)/2), ring(3*a+r, m, a, (U-F)/2), L_(4*a+r, m, 4*a+2*r+e['reach']-N(5, 4)))
    # ---- the short ra of Marathi: one wave at the height where ya and ha begin
    yr = Y(57); half('rra.h', P(f'M {r} {yr+N(15, 16)} C {r+N(2.6, 3)} {yr+N(6.4, 7)} {r+N(9, 10)} {yr} {r+N(20, 21)} {yr} L {r+N(33, 36)} {yr}', 'sq', 90, .3*lean), of='ra')
    # ---- one: a small ring; the stroke runs on out of its right side as a neck, turns once and falls into the leg. Both meet at 45 degrees and are cut level there, so the corner closes
    a, b = N(17.4, 19.4), N(17.6, 18); px, py = N(12.4, 18.4), N(31.6, 30); c = max(r+a+N(5, 2), px+N(18, 17)); z = hi-b; t = rad(-36); sx, sy = c+a*math.cos(t), z+b*math.sin(t); u, w_ = a*math.sin(t), -b*math.cos(t); n = math.hypot(u, w_); l = .36*math.dist((sx, sy), (px, py)); k = .707*l; xe = px+N(27, 27.4)
    e['n0']('one', max(c+a, xe)+r, ring(c, z, a, b), P(f'M {sx} {sy} C {sx+l*u/n} {sy+l*w_/n} {px+k/fx} {py+k} {px} {py}', None, 0, 0), P(f'M {px} {py} C {px+10/fx} {py-10} {xe-8.4} {py*.37} {xe} {N(1.8, 2.6)}', 0, 45, 0))
    # ---- da with a letter at its lower left; the leg of da stays free, so a sign can hang from it
    deep, TAIL, ra, rb, rx, ry, yv, bv = (wr[k] for k in 'deep TAIL ra rb rx ry yv bv'.split()); under = e['under']; W_ = N(72, 86)
    def da(n, dx, q): g(n, dx+W_, *q, rr=2, top=dx+r+N(45.4, 45), bot=(dx+N(58, 66), -9)); under(n, n, *TAIL[dx > 0])
    da('da_ba', 0, deep(0, P(f'M {rx-ra*.70} {ry+rb*.70} L {rx+ra*.72} {ry-rb*.69}', None, None, .05, (N(.76, .60), N(.76, .60)))))
    dx = N(33.6, 43.5); a = N(16.6, 18.4); yt, yf = N(44.4, 43.4), N(10, 8.6); b = (yt-yf)/2; q = rad(N(151, 143)); ex, ey = dx+rx+ra*math.cos(q), ry+rb*math.sin(q)          # dgha: a closed bowl at the left. An open one is dha, and reads as ddha
    da('da_gha', dx, deep(dx, P(f'M {dx+r+.1*v} {yt} L {r+a} {yt} A {r+a} {yt-b} {a} {b} 90 270 C {r+a+N(9.6, 9)} {yf} {ex-N(4.2, 3)} {ey-N(6.4, 3.3)} {ex+N(0, 3.4)} {ey+N(0, 3.4)}', 'sq', None, .4*lean, N(1, .88))))
    def leg_at(dx, t): xh, Z, xe, ye = dx+N(52, 61.4), yv+bv, dx+N(69.4, 82), N(-6, -8); L = Z-ye; return tuple((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3 for p0, p1, p2, p3 in ((xh, xh, xh+.42*(xe-xh), xe), (Z, Z-.40*L, ye+.36*L, ye)))
    dx = N(31, 41); a, b = N(10.8, 12.6), N(10.6, 10.4); hx, hy = r+a, N(28, 26.4); t = rad(22); bx, by = dx+N(14.4, 13), N(-13, -17); px, py = hx+a*math.cos(t), hy+b*math.sin(t); u, z = a*math.sin(t), -b*math.cos(t); n = math.hypot(u, z); l = .34*math.dist((px, py), (bx, by)); q = rad(N(-54, -50)); lx, ly = leg_at(dx, N(.48, .58)); kk = N(.96, .86); ta = math.atan2(ly-by-6, lx-bx); sx, sy = bx-N(10.4, 16)*math.cos(q)+N(2, 4)*math.cos(ta), by-N(10.4, 16)*math.sin(q)+N(2, 4)*math.sin(ta); lb = N(1.6, 3)-1.5*max(0, min(1, (6.5-v)/3)); lx, ly = lx-lb*math.cos(ta), ly-lb*math.sin(ta)          # a hair-thin bar reaches further into the leg, or its corner looks out at the other side
    da('da_bha', dx, (*deep(dx)[:3], P(f'A {hx} {hy} {a} {b} 186 22 C {px+l*u/n} {py+l*z/n} {bx-l*math.cos(q)} {by-l*math.sin(q)} {bx} {by}', 0, 45, .3*lean, kk), P(f'M {sx} {sy} L {lx} {ly}', None, None, .1, kk)))
    x = r+N(23, 22); a, b = N(11.4, 14.6), N(11, 11.6); y3 = N(-14.4, -18.4); da('da_ga', 0, (*deep(0)[:3], P(f'M {x} {yv} L {x} {y3+b} A {x-a} {y3+b} {a} {b} 0 -138', None, 45, .3*lean, N(1, .88))))
    # ---- one under the other: the ring of va hangs from the bowl above it, its upright falls out of that bowl
    va = N(20.6, 20.4); vk = N(1, .94); foot = N(-28.4, -32.4); yb = N(-15.6, -20.4)
    # the corner between ring, bowl and upright: a clear opening in the thin weights, shut in the others, never a pinhole; the ring may not rise above the bowl
    X_ = (5.4, 6.7, 7.94, 9.38, 11.9); Z_ = (-.5, -1.6, -2.6, .4, 0.); i_ = max(0, sum(x < v for x in X_[:-1])-1); up_ = Z_[i_]+(Z_[i_+1]-Z_[i_])*min(1, max(0, (v-X_[i_])/(X_[i_+1]-X_[i_])))
    def va_(xc, y1, yu, f=0): return ring(xc, (y1-N(.4, 1.4)+up_+yb)/2, va, (y1-N(.4, 1.4)+up_-yb)/2, vk), ('box', xc+va-r*vk, foot, xc+va+r*vk, yu-f), *([('box', xc+va+r*vk-2.4, foot, xc+va+r*vk, yu)] if f else [])
    on = lambda x, cx, cy, a, b: cy-b*math.sqrt(max(0, 1-((x-cx)/a)**2))
    xt = r+N(42.2, 38.5); xc = r+N(31.8, 28.4); y1 = N(31, 28); up = hung(xt, xc, xc-r, y1, '331', 135, .6*lean, al=AT, ys=wr['ysa']); _, cy, ry_ = hang(xt, wr['ysa'], AT, xc, xc-r, y1); xr = xc-N(5.4, 7.6)
    g('tta_va', max(2*xc, xr+va+r), *up, *va_(xr, y1, on(xr+va, xc, cy, xc-r, ry_)), rr=2, top=xt, bot=(xr+va, foot-N(0, 1.7)))
    xc = r+N(23.6, 24.4); t0, y1, yt, y3 = N(70.2, 65.2), N(29.4, 26), N(13.6, 5.4), N(-25.6, -30.4)
    xt = xc+N(8.4, 8.8); up = ringed(xc, xc-r, xt, N(NECK[4], NECK[5]), y1); g('ttha_ttha', 2*xc, *up, *ringed(xc, xc-r, xt, yt+N(5.6, 6.4), y3, on(xt, xc, (t0+y1)/2, xc-r, (t0-y1)/2)+.1*h), top=xt, bot=(xc, y3-h/2))
    def dd(kk=1):          # dda and nga, raised to make room below
        xd = r+N(46, 45.4); a1, a2 = N(13, 12.4), N(17, 17); y2, y0 = N(49, 43.4), N(26, 20); w = 2*r+N(56.4, 57.6); x2 = w-r-a2; b2 = (y2-y0)/2; xe, ye = r-.4, y0+N(1.30, 1.24)*b2; k2 = .33*math.hypot(x2-xe, ye-y0); ps = rad(N(40, 38)); ex, ey = xe+k2*math.cos(ps), ye-k2*math.sin(ps); d1 = math.sqrt(max(1, 2/3*(ey-y0)/(b2/a2**2)))
        return (danda(xd, ysd, AL), P(hang(xd, ysd, AL, r+N(8, 9.4)+a1, a1, y2)[0]+f'270 L {x2} {y2} A {x2} {y2-b2} {a2} {b2} 90 -90 C {x2-d1} {y0} {ex} {ey} {xe} {ye}', 90, 45, None, kk)), xd, w, x2, y0, a2, b2
    q, xd, w, x2, y0, a2, b2 = dd(vk); xu = x2+a2; xr = xu-va; g('dda_va', w, *q, *va_(xr, y0, y0+b2, .5*b2), l=7, rr=6, top=xd, bot=(xr+va, foot-N(0, 1.7)))
    gd = e['gd']; xg = r+N(73, 82); gem = ('gem', xg, N(58, 56), gd*.95); xu = x2+a2-r*(1-vk); x = xu-N(28.4, 38); a, b = N(11, 13), N(10.4, 11)
    g('nga_ga', xg+gd, *q, ('box', xu-r, foot, xu+r, y0+.5*b2), ('box', xu+r-2.4, foot, xu+r, y0+b2), P(f'M {x} {y0+N(.2, 1.6)} L {x} {yb+b} A {x-a} {yb+b} {a} {b} 0 -138', None, 45, .3*lean, N(1, .84)), gem, l=7, rr=5, top=xd, bot=(xu, foot))
    xm = x2-N(5, 6); a, b = N(15.6, 17.4), N(14.6, 13.4); cy = N(-1, -5); kk = N(.94, .78); ax = N(14, 16)
    g('nga_ka', max(xg+gd, xm+2*ax+r*kk), *q, ('box', xm-r, foot, xm+r, y0+1), ring(xm-a, cy, a, b, kk), P(f'M {xm} {cy-8} L {xm} {cy} A {xm+ax} {cy} {ax} {b} 180 -70', None, 90, .5*lean, kk), gem, l=7, rr=5, top=xd, bot=(xm, foot))
    # chha over va: chha keeps its strokes, its heights come together
    kq = N(.80, .81); z = lambda y: 100-(100-y)*kq; Q = G['cha']; w = Q['w']; q = [('pen', squeezed(o[1], kq), *o[2:]) if o[0] == 'pen' else (o[0], o[1], z(N(71, 66.2))-min(2.3, .4*h), *o[3:]) for o in Q['q']]; y1 = z(N(8.6, 11.4)); xr = w/2-N(4, 3)
    g('cha_va', w, *q, *va_(xr, y1, y1+N(5, 6)), l=Q['l'], rr=6, top=Q['top'], bot=(xr+va, foot-N(0, 1.7)))
    # ha with la in its arms
    y1 = Y(42.5); yy = r+N(83, 94); m = r+N(54, 59); c = N(17, 18); top_, b = N(23, 20), N(11, 10); al, ar = N(14.6, 15.6), (yy-m)/2; kk = N(.94, .82); cy = top_-b; hc, ha_ = e['hc'], e['ha_']
    g('ha_la', yy+r, *hung(r+N(49, 49), hc, ha_, y1, f'270 L {yy-c} {y1} A {yy-c} {y1-c} {c} {c} 90 0 L {yy} {N(-14, -18)}', 0, .4*lean), P(f'M {r+30.6} {y1} L {r+27} {y1} C {r+11} {y1} {r} {y1-11} {r} {y1-30} C {r} {N(-25, -28)+20} {r+13} {N(-25, -28)+5} {r+N(34, 33)} {N(-25, -28)}', 112, 45, .45*lean), P(f'M {m} {cy-6} L {m} {cy} A {m-al} {cy} {al} {b} 0 180 C {m-2*al} {cy-N(9, 9)} {m-2*al+N(6, 7)} {cy-N(17, 17)} {m-2*al+N(15, 17)} {cy-N(24, 24)}', 0, 45, .5*lean, kk), P(f'M {m} {cy-6} L {m} {cy} A {m+ar} {cy} {ar} {b} 180 0', 0, None, .5*lean, kk), rr=8, top=r+N(49, 49), bot=(yy, N(-14, -18)))
def N_(a, b, D): return str(a+(b-a)*D/11.45)
