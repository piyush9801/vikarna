"""Wider coverage on the same rules: Vietnamese, the letters of Hausa, Yoruba, Ewe and Wolof, fractions,
figures above and below the line, maths, world currency, and plain shapes."""
from pen import *
from fontTools.agl import UV2AGL


def name_of(u):
    n = UV2AGL.get(u, 'uni%04X' % u); return {0x237: 'uni0237', 0xA0: 'uni00A0', 0xB5: 'uni00B5', 0x3A9: 'uni03A9', 0x2126: 'uni2126', 0x2206: 'uni2206', 0x394: 'uni2206'}.get(u, 'uni%04X' % u if n.startswith('afii') or 0x2190 <= u < 0x2200 or 0x25A0 <= u < 0x2600 else n)


LETTERS = [name_of(u) for u in (0x14A, 0x14B, 0x138, 0x166, 0x167, 0x181, 0x253, 0x186, 0x254, 0x18A, 0x257, 0x190, 0x25B, 0x198, 0x199, 0x19D, 0x272, 0x1B3, 0x1B4)]
NEWER = [name_of(u) for u in (0x259, 0x18F, 0x1DD, 0x18E, 0x197, 0x268, 0x244, 0x289, 0x189, 0x256, 0x196, 0x269, 0x194, 0x263, 0x1B2, 0x28B, 0x28C, 0x245, 0x191, 0x24C, 0x24D)]; LETTERS += NEWER
STACK = [(0x308, 0x300), (0x308, 0x301), (0x308, 0x304), (0x308, 0x30C), (0x307, 0x304), (0x303, 0x301), (0x303, 0x308), (0x303, 0x304), (0x304, 0x300), (0x304, 0x301), (0x304, 0x308), (0x301, 0x307), (0x30C, 0x307), (0x30A, 0x301)]


def more(W, T, G, M, k, S, wave, ar, L):
    mix, box, ring, dot, leg, el, inn, loop, ends, g = k.mix, k.box, k.ring, k.dot, k.leg, k.el, k.inn, k.loop, k.ends, k.g
    X, H, A, DE, o, V, h, hs, VC, hC, hc = k.X, k.H, k.A, k.DE, k.o, k.V, k.h, k.hs, k.VC, k.hC, k.hc
    st, rd, dg, op, sC, rC, pr, pd, vN, hN, hn, ln, lc = k.st, k.rd, k.dg, k.op, k.sC, k.rC, k.pr, k.pd, k.vN, k.hN, k.hn, k.ln, k.lc
    m, M_, nw, Nw, Hw, vh, hh = k.m, k.M_, k.nw, k.Nw, k.Hw, k.vh, k.hh_
    raw = lambda n, D=G: shift(D[n]['p'], -bounds(D[n]['p'])[0]); wid = lambda ps: bounds(ps)[2]-bounds(ps)[0]
    mini = lambda n, f, y=0: shift(scale(raw(n, S), f), 0, y); u = name_of; F, rot = k.F, k.rot_
    hz = mix(17, 48, 70); bar = lambda x0, x1, y, t=hz: box(x0, y-t/2, x1, y+t/2)

    # ---- letters with hooks: one hook, the one j already has, on whichever stem the letter needs
    low = lambda x, v, y=m: shift(flip([k.foot(0, y-DE, v, hh, *k.hj)], v), x, DE)                       # below the line, turning left
    high = lambda x, v, y=m: shift(flop([k.foot(0, A-y, v, hh, *k.hj)], A), x)                        # above, turning right
    g(u(0x14B), st, st-10, box(0, 0, V, X), k.arch(0, nw, sx=k.sa), *low(nw-V, V))
    g(u(0x14A), sC, sC-10, box(0, 0, VC, H), k.arch(0, Hw, VC, hC, H+o, sx=k.sa), *low(Hw-VC, VC, M_-80))
    g(u(0x272), op-20, st-10, *low(0, V), box(0, 0, V, X), k.arch(0, nw, sx=k.sa)); g(u(0x19D), op-20, sC, *low(0, k.mv, M_), *raw('N'))
    nk = k.nk; dn = k.dn          # where the bowl's inside touches the stem, the stem steps back inside the ink, as in b and d
    def step(p, x, y, s):
        q = Path(); P = [c[-1] for c in p.p]
        for i, c in enumerate(p.p):
            q.p.append(c); a, b = P[i], P[(i+1) % len(P)]
            if abs(a[0]-x) < .01 and abs(b[0]-x) < .01 and p.p[(i+1) % len(P)][0] != 'C' and min(a[1], b[1]) < y-44 and max(a[1], b[1]) > y+44: z = 44 if b[1] > a[1] else -44; q.p += [('L', (x, y-z)), ('L', (x+s*nk, y-z)), ('L', (x+s*nk, y+z)), ('L', (x, y+z))]
        q.x, q.y = q.p[-1][-1]; assert len(q.p) == len(p.p)+4, 'step'; return q
    g(u(0x253), st, rd, step(high(0, V, m-60)[0], V, m+dn, -1), box(0, k.s0, V, m-50), *k.bL); g(u(0x257), rd, op-16, step(high(k.bw-V, V, m-130)[0], k.bw-V, m-dn, 1), box(k.bw-V, k.s0, k.bw, m-120), *k.bR)
    g(u(0x253)+'.round', st, rd, graft(high(0, V)[0], k.Oo, 1), k.bo[1]); g(u(0x257)+'.round', rd, op-16, graft(high(k.ow-V, V)[0], k.Oo, 0), k.bo[1])
    g('longs', op, op-34, *shift(flop([k.foot(0, A, vh, hh, *k.hk)], A), 0))
    kw = mix(410, 456, 522, 420, 472, 532); g(u(0x199), st, dg+14, *high(0, vh), box(0, 0, vh, m+40), *k.kay(vh, X, kw, k.u1, k.d1))
    g(u(0x138), st, dg+14, box(0, 0, vh, X), *k.kay(vh, X, kw, k.u1, k.d1))
    rq = mix(112, 120, 136)
    def curl(x, y, v, t, s=1, run=30, rq=rq, up=None, on=0):
        """a quarter circle that leaves a stroke level at the top and arrives upright: right for s = 1, left for -1. on: it first runs on level past the arm it
        leaves, so the arm ends inside the ink and the softened start of the curve (pen.eased) never shows the arm's corner"""
        x += on; run += on; up = None if up is None else up+on; q = 0 if s > 0 else 1; a, b = arc(x, y-rq, rq, rq, q), roomy([arc(x, y-rq, rq-v, rq-t, q)]*(q+1), q, to=.68)[q]
        return Path().b(a).l(x-(run if up is None else up), y, x-run, y-t).b(rev(b)) if s > 0 else Path(x+run, y-t).l(x+run, y).b(a).b(rev(b))
    cv, ct = mix(20, 66, 104, 26, 74, 106), hc*mix(1, 1, .92)
    for n, b in ((0x181, 'B'), (0x18A, 'D')): g(u(n), op-20, {'B': rC-8, 'D': rC}[b], *raw(b), curl(-16, H, cv, ct, -1))
    def aw(n): xs = [t[-1][0] for q in raw(n) for t in q.p if abs(t[-1][1]-H) < 1]; m = max(xs); return m-max(x for x in xs if x < m-1)          # how wide the sloping arm is where it is cut at the top
    Kw = bounds(raw('K'))[2]; Ka = max(x for q in raw('K') for s_ in q.p for x, y in s_[1:] if y > H-1); g(u(0x198), sC, op-20, *raw('K'), curl(Ka, H, cv, ct, run=ct, up=min(ct, aw('K')-1), on=.28*rq)); g(u(0x1B3), dg, op-20, *raw('Y'), curl(k.Yw, H, cv, ct, run=ct, up=min(ct, aw('Y')-1), on=.28*rq))
    g(u(0x1B4), dg, op-20, *raw('y'), curl(k.vw, X, mix(20, 60, 96, 26, 66, 98), hs, run=hs*.5, on=.28*rq))
    g(u(0x186), op-14, rC, *flip(raw('C'), 0)); g(u(0x254), op-14, rd, *flip(raw('c'), 0))
    def eps(top, v, t, xw):
        """the open e: two bowls, one above the other, each three quarters of a round"""
        tot = top+2*o+t; r1 = tot*.239; r2 = tot/2-r1; mb = -o+2*r2-t; cx = r2*xw; mx = cx+mix(56, 56, 46)*top/H
        O, I = el(cx, top+o-r1, r1*xw, r1), inn(cx, top+o-r1, r1*xw-v*.95, r1-t, k.ln*k.op_); a, b = ends(O, I, 0)
        e1 = Path().b(split(O[0], a, 1)).b(O[1]).b(O[2]).l(mx, mb, mx, mb+t).b(rev(I[2])).b(rev(I[1])).b(rev(split(I[0], b, 1)))
        O, I = el(cx, -o+r2, r2*xw, r2), inn(cx, -o+r2, r2*xw-v, r2-t, k.ln*k.op_); a, b = ends(O, I, 3)
        return e1, Path(mx-24, mb).l(mx-24, mb+t).b(O[1]).b(O[2]).b(split(O[3], 0, a)).b(rev(split(I[3], 0, b))).b(rev(I[2])).b(rev(I[1]))
    g(u(0x190), rC-6, op, *eps(H, VC*.97, hc, mix(1.04, 1.08, 1.14))); g(u(0x25B), rd-4, op-4, *eps(X, V*.95, hs*.96, mix(1.12, 1.18, 1.28)))
    Tw = k.Tw; g(u(0x166), op-10, op-10, *raw('T'), bar(Tw/2-Tw*.33, Tw/2+Tw*.33, M_-20)); t_ = raw('t'); tx = k.tl+vh/2; g(u(0x167), op-20, op-20, *t_, bar(tx-mix(120, 120, 128), tx+mix(150, 150, 150), 250), w=(0, k.tl+vh+k.tb_+6))
    g(u(0x13F), sC, op-16, *raw('L'), dot(VC+(k.Lw-VC)*.56, M_, pr)); g(u(0x140), st, op, *raw('l'), dot(vh+mix(70, 60, 40)+pd, 300, pr))
    for n, a, b in ((0x132, 'I', 'J'), (0x133, 'i', 'j')): g(u(n), 0, 0, *G[a]['p'], *shift(G[b]['p'], G[a]['w']-10), w=(0, G[a]['w']+G[b]['w']-10))
    g(u(0x2BB), 0, 0, *G['quoteleft']['p'], w=(0, G['quoteleft']['w'])); g(u(0x2BC), 0, 0, *G['quoteright']['p'], w=(0, G['quoteright']['w'])); g(u(0xB5), st, st-10, *k.U, box(0, DE, V, X)); g(u(0x3C0), op, op, box(0, X-hs, mix(500, 510, 550), X), box(mix(90, 80, 60), 0, mix(90, 80, 60)+V, X), box(mix(410, 430, 490)-V, 0, mix(410, 430, 490), X))
    def ohm(n):
        R, Ry = k.Rc, H*.46; cx, cy = R, H+o-Ry; q, ft = R*mix(.40, .36, .26), R*mix(.98, .98, 1); O, I = el(cx, cy, R, Ry), el(cx, cy, R-VC, Ry-hC)
        a, b, c, d = upright(O[3], cx+q+VC*.9), upright(O[2], cx-q-VC*.9), upright(I[2], cx-q), upright(I[3], cx+q)
        g(n, op, op, Path(cx+q, 0).l(cx+ft, 0, cx+ft, hc, cx+q+VC*.9, hc).b(split(O[3], a, 1)).b(O[0]).b(O[1]).b(split(O[2], 0, b)).l(cx-q-VC*.9, hc, cx-ft, hc, cx-ft, 0, cx-q, 0).b(rev(split(I[2], 0, c))).b(rev(I[1])).b(rev(I[0])).b(rev(split(I[3], d, 1))))
    ohm(u(0x3A9)); ohm('uni2126')

    # ---- figures above and below the line, and the fractions made from them
    FIG = 'zero one two three four five six seven eight nine'.split(); f = .58; up = H-H*f
    sb0 = mix(36, 34, 24); SUP = dict(zip(FIG, (0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079))); sb = mix(36, 34, 24)
    for i, n in enumerate(FIG):
        g(u(SUP[n]), sb, sb, *mini(n, f, up)); g(u(0x2080+i), sb, sb, *mini(n, f, -150)); g(n+'.dnom', sb, sb, *mini(n, f, 0))
    fv, fx = mix(18, 46, 78), 340; fs = lambda x: leg(x+fx, fv, H, x, fv, 0); g('fraction', -100, -100, fs(0))
    rm, by = [q*(1+(fx/H)**2)**.5 for q in (mix(80, 76, 60), mix(26, 26, 20))];                                # the same room on both sides of the bar, measured square to it
    lean_ = lambda ps: bounds([q.map(lambda x, y: (x-fx*y/H, y)) for q in ps])          # stood upright with the bar, so its edges can be read off
    def frac(a, b):
        na, nb = mini(a, f, up), mini(b, f); x = lean_(na)[2]+rm+by*(a == 'seven'); return [*na, fs(x), *shift(nb, x+fv+rm+by*(b == 'four')-lean_(nb)[0])]          # a slope beside the bar looks closer than it is
    for c, a, b in ((0xBC, 'one', 'four'), (0xBD, 'one', 'two'), (0xBE, 'three', 'four'), (0x2153, 'one', 'three'), (0x2154, 'two', 'three')): g(u(c), sb+4, sb+4, *frac(a, b))
    z = raw('zero'); zw = wid(z); zi = mix(66, 58, 44); zs = mix(18, 40, 50); za, zb, zc, zd = zw-vN-zi*.2-zs, vN+zi*.2, H-hN-zi*1.5, hN+zi*1.5; zt = mix(8, 30, 50, 6, 30, 50)+(18 if k.HV else 0); ze = zt*(za-zb)/(zc-zd); g('zero.zero', rd, rd, *z, leg(za+ze, zs, zc+zt, zb-ze, zs, zd-zt))          # the slash runs on into the ring, so its cut ends never show

    # ---- maths
    pL, pc, eq = k.pL, k.pc, mix(84, 84, 90); g(u(0xB1), op+8, op+8, *shift(raw('plus'), 0, 76), box(0, 30, pL, 30+T_(k))); t = T_(k)
    g(u(0xAC), op+8, op+8, box(0, pc-t/2, pL, pc+t/2), box(pL-t*1.05, pc-t/2-mix(130, 130, 150), pL, pc)); g(u(0x2248), op+8, op+8, *shift([wave(pL*.94, t)], 0, pc+eq), *shift([wave(pL*.94, t)], 0, pc-eq), w=(-pL*.03, pL*.97))
    ns = mix(20, 60, 86); g(u(0x2260), op+8, op+8, *raw('equal'), leg(pL/2+130-ns/2, ns, pc+240, pL/2-130-ns/2, ns, pc-240))
    for n, b in ((0x2264, 'less'), (0x2265, 'greater')): g(u(n), op+8, op+8, *shift(raw(b), 0, 70), box(0, pc-mix(236, 240, 262)-t/2, pL, pc-mix(236, 240, 262)+t/2))
    ri = mix(150, 152, 164); iv, ih = mix(20, 62, 96), mix(20, 58, 88); g(u(0x221E), op, op, *ring(ri, pc, ri, iv, ih), *ring(3*ri-iv, pc, ri, iv, ih))
    r = mix(212, 222, 240); O, I = el(2*r-r*1.02, r-o, r*1.02, H+2*o-r), el(2*r-r*1.02, r-o, r*1.02-vN, H+2*o-r-hN*.9); a, b = ends(O, I, 1, 2*r-r*1.02, H-r*.98)
    g(u(0x2202), rd, rd, *ring(r, r-o, r, vN, hN)[1:], graft(Path().b(O[0]).b(split(O[1], 0, a)).b(rev(split(I[1], 0, b))).b(rev(I[0])), el(r, r-o, r), 0))
    dw, de = mix(600, 620, 680), mix(22, 84, 146); y = H-de*H/(dw/2); hl = Path(hC*(dw/2)/H+de, hC).l(dw-hC*(dw/2)/H-de, hC, dw/2, y); hl.hole = True; g(u(0x2206), dg+4, dg+4, Path(0, 0).l(dw, 0, dw/2, H), hl)
    y0, y1 = -110, H+40; pw = mix(590, 610, 660); px = mix(80, 74, 56); g(u(0x220F), op, op, box(0, y1-hC, pw, y1), box(px, y0, px+VC, y1), box(pw-px-VC, y0, pw-px, y1))
    sw, ym = mix(480, 500, 540), (y0+y1)/2; sm, sf = sw*mix(.52, .48, .40), VC*1.25; g(u(0x2211), op, op, Path(0, y0).l(sw, y0, sw, y0+hC, sf, y0+hC, sm+sf, ym, sf, y1-hC, sw, y1-hC, sw, y1, 0, y1, 0, y1-hC, sm, ym, 0, y0+hC))
    rf, re = mix(20, 92, 150), mix(20, 62, 96); rw = mix(560, 580, 620); g(u(0x221A), op-10, op-20, box(0, 330, 100, 330+hs), leg(max(0, 100-rf*.6), rf, 330+hs, 190, rf, 0), leg(rw-re, re, H+60, 190+rf-re, re, 0))
    iq = mix(118, 124, 144); hook = (iq, mix(170, 184, 224), iq-mix(20, 62, 104)); mid = (A+DE)/2; g(u(0x222B), op-20, op-20, *shift(flip([k.foot(0, mid-DE+20, vh, hh, *hook)], vh), 0, DE), *flop([k.foot(0, A-mid+20, vh, hh, *hook)], A))
    re_ = mix(256, 262, 276); g(u(0x2205), op, op, *ring(re_, pc, re_, mix(18, 54, 82), mix(18, 50, 76), s=ln*.5), *rot([box(re_-(re_+46)*R2, pc-hz*.45, re_+(re_+46)*R2, pc+hz*.45)], 45, re_, pc))

    # ---- punctuation and marks of reference
    dv = V*mix(1, .92, .84); dl = mix(150, 156, 176); g(u(0x2020), op, op, box(dl-dv/2, -100, dl+dv/2, A), bar(0, 2*dl, X-30, hs)); g(u(0x2021), op, op, box(dl-dv/2, -100, dl+dv/2, A), bar(0, 2*dl, X-30, hs), bar(0, 2*dl, 130, hs))
    p_ = raw('percent'); x = wid(p_)+mix(30, 26, 22); g(u(0x2030), rd-4, rd-4, *p_, *ring(x+k_rp(mix), -o+k_rp(mix), k_rp(mix), mix(19, 54, 84), mix(18, 50, 78)))
    pm = lambda x: leg(x+92, mix(22, 66, 104), H+20, x, mix(18, 50, 80), H-190); g(u(0x2032), op, op, pm(0)); g(u(0x2033), op, op, pm(0), pm(mix(104, 116, 142)+(26 if k.HV else 0)))
    g(u(0x2016), st, st, box(0, -160, dv, A+60), box(dv+mix(90, 88, 84), -160, 2*dv+mix(90, 88, 84), A+60))
    aw, af = mix(150, 156, 176), mix(20, 74, 116); ab = Path(0, 300).l(aw, -140, aw+af, -140, af, 300, aw+af, A+30, aw, A+30); g(u(0x27E8), op, op-10, ab); g(u(0x27E9), op-10, op, *flip([ab], aw+af))
    nn = raw('N'); oo = mini('o', .60); x = Nw+mix(64, 58, 40); g(u(0x2116), sC, rd-10, *nn, *shift(oo, x, H-(X+o)*.60), box(x, H-(X+o)*.60-mix(70, 74, 78)-hz, x+wid(oo), H-(X+o)*.60-mix(70, 74, 78)))
    # the litre sign is one ribbon: up at 45 degrees, over the top, down as the stem and out along the foot
    lv, lu, lt, lw = mix(20, 62, 88, 26, 72, 94), mix(18, 52, 70, 24, 60, 76), mix(18, 50, 70, 24, 58, 76), mix(172, 200, 274, 180, 212, 284); lr = mix(250, 250, 270); cy = A+o-lw*.72; ys = cy-mix(70, 62, 40)
    O_, I_ = (lambda q: arc(lw/2, cy, lw/2, lw*.72, q)), (lambda q: arc((lv+lw-lu)/2, cy, (lw-lu-lv)/2, lw*.72-lt, q)); turn = lambda r: seg(lw-lr, ys, r, 0, -45); end = turn(lr-lu)[3][0]+mix(92, 94, 108)
    # stem and ribbon are one outline that crosses itself: two pieces laid end to end leave a step of a unit between the drawn weights
    a_, b_, stem = turn(lr-lu)[3], turn(lr)[3], k.foot(0, cy, lv, lt, *k.hk)
    ribbon = Path(lv, cy).b(rev(I_(1))).b(rev(I_(0))).b(turn(lr-lu)).l(a_[0]-end, a_[1]-end, b_[0]-end, b_[1]-end, *b_).b(rev(turn(lr))).b(O_(0)).b(O_(1)); ribbon.p += stem.p[2:]; ribbon.x, ribbon.y = stem.x, stem.y
    g(u(0x2113), op-10, op-10, ribbon)
    g(u(0x212E), rC, rC-6, *k.ee(k.RC*.94, H*.47, mix(20, 96, 150), mix(20, 40, 60), mix(20, 48, 70), 0, rx=k.RC*1.0))
    cc = mini('D', .48); b = bounds(cc); Rc = mix(350, 358, 366); g(u(0x24B9), rd, rd, *ring(Rc, M_, Rc, mix(18, 42, 60), mix(18, 40, 58), s=lc*.4), *shift(cc, Rc-(b[0]+b[2])/2+6, M_-(b[1]+b[3])/2))

    # ---- currency: the letter, and strokes that cross it
    hy = mix(17, 46, 66)*(.88 if k.HV else 1); C, wC = raw('C'), wid(raw('C')); vk = mix(19, 56, 80); nub = lambda x, a, b: box(x-vk/2, a, x+vk/2, b)
    sl = lambda x, s: leg(x+150, s, H+60, x-80, s, -60); s2 = mix(18, 46, 58)*(.9 if k.HV else 1); g(u(0x20A1), rC, op-14, *C, sl(k.Rc*(.65 if k.HV else .70), s2), sl(k.Rc*(.65 if k.HV else .70)+mix(110, 116, 120), s2))
    y2, y3 = M_+mix(58, 58, 62), M_-mix(58, 58, 62); ov = mix(56, 54, 46); g(u(0x20A6), op-20, op-20, *raw('N', L), bar(-ov, Nw+ov, y2, hy), bar(-ov, Nw+ov, y3, hy))
    Rr = raw('R'); g(u(0x20A8), sC, op, *Rr, *shift(raw('s'), wid(Rr)+mix(40, 26, 8))); w_ = scale(raw('W', L if k.HV else S), .84, 1); ww = wid(w_); g(u(0x20A9), op-24, op-24, *w_, bar(-20, ww+20, y2+20, hy), bar(-20, ww+20, y3+20, hy))
    v = mix(20, 66, 100); sW = mix(580, 590, 640); sg = mix(92, 84, 76); he = [box(0, 0, v, H), k.arch(0, sW-v-sg, v, mix(20, 60, 88), H, foot=mix(190, 190, 200), sx=mix(4, 10, 14))]; g(u(0x20AA), st, st, *he, *spin(he, sW, H))
    dd = raw('dcroat'); g(u(0x20AB), rd, op-10, *dd, box(20, -118, k.bw-6, -118+hy)); xv = VC+mix(6, 10, 4); (ke, kf) = ((raw('K')[1].p[1][1][0]-raw('K')[1].p[2][1][0])*mix(1, .97, .92), (raw('K')[2].p[1][1][0]-raw('K')[2].p[0][1][0])*mix(1, .97, .92)); arm = lambda f, s: (lambda x0: Path(x0, M_+s*(x0-xv)*F).l(xv+M_/F, M_+s*M_, xv+M_/F-f, M_+s*M_, x0, M_+s*(x0-xv+f)*F))(VC*(.5 if s > 0 else .36)); lg = arm(kf, -1)
    g(u(0x20AD), op-20, dg-6, box(0, 0, VC, H), arm(ke, 1), lg, bar(-ov, (xv+M_)*.9, M_, hy))          # arm and leg meet at the stem and the bar runs through their meeting point: no speck of white in any weight
    g(u(0x20AE), op-10, op-10, *raw('T'), *[q for y in (M_+40, M_-70) for q in rot([box(Tw/2-150, y-hy/2, Tw/2+150, y+hy/2)], 24, Tw/2, y)])
    P = raw('P', L); yp, Pw = k.yp, k.Pw; g(u(0x20B1), op-20, op-20, *P, bar(-ov, Pw+ov, H-mix(158, 156, 150), hy*.9), bar(-ov, Pw+ov, H-mix(264, 270, 280), hy*.9)); g(u(0x20BD), op-20, op-8, *P, box(-ov, yp, VC*(.7 if k.HV else 1), yp+hc/(k.HV[0] if k.HV else 1)), box(-ov, yp-mix(96, 90, 72)-hy, Pw*.62, yp-mix(96, 90, 72)))
    Gg = raw('G'); g(u(0x20B2), rC, rC, *Gg, nub(k.Rc, H+o-hC*.5, H+90), nub(k.Rc, -90, hC*.5-o)); g(u(0x20B5), rC, op-14, *C, nub(k.Rc, H+o-hC*.5, H+90), nub(k.Rc, -90, hC*.5-o))
    w = mix(440, 456, 500); s_ = flip([k.ess(w, H, mix(20, 76, 118), hc, mix(180, 190, 197), mix(21, 70, 96), mix(358, 372, 384), mix(15, 17, 19))], w);          # the sign carries two bars, so its S is lighter than the letter
    w = wid(s_); g(u(0x20B4), op-20, op-20, *s_, bar(-40, w+40, y2, hy*mix(.9, .9, .82)), bar(-40, w+40, y3, hy*mix(.9, .9, .82)))
    y = H-mix(130, 134, 160); g(u(0x20B8), op-10, op-10, box(0, H-hc, Tw, H), box(0, y-hc, Tw, y), box(Tw/2-VC/2, 0, Tw/2+VC/2, y))
    lx, lr = mix(110, 106, 96), mix(290, 296, 310); O, I = arc(lx+vN+6, lr, lr-vN*.6, lr, 3), arc(lx+vN+6, lr, lr-vN*1.6, lr-hN, 3)
    sb_ = lambda y: Path(lx-106, y).l(lx+vN+130, y+126, lx+vN+130, y+126+hy, lx-106, y+hy); g(u(0x20BA), op-20, op-6, box(lx, hN*.5, lx+vN, H), Path(lx, 0).b(O).b(rev(I)).l(lx, hN), sb_(mix(330, 326, 310)), sb_(mix(450, 452, 460)))
    r = mix(290, 296, 316); cy = mix(320, 320, 316); O, I = el(r, cy, r), el(r, cy, r-vN, r-hN); g(u(0x20BC), st-10, st-10, Path(2*r-vN, 0).l(2*r, 0).b(O[0]).b(O[1]).l(0, 0, vN, 0).b(rev(I[1])).b(rev(I[0])), nub(r, 60, H+10))
    r = mix(296, 300, 316); cy = r-o; O, I = el(r, cy, r), inn(r, cy, r-vN, r-hN, 0); g(u(0x20BE), rd, rd, Path().b(O[0]).b(O[1]).b(O[2]).l(2*r, -o, 2*r, hN-o, r, hN-o).b(rev(I[2])).b(rev(I[1])).b(rev(I[0])), nub(r-mix(58, 58, 66)-(5 if k.HV else 0), cy, H+30), nub(r+mix(58, 58, 66)+(5 if k.HV else 0), cy, H+30))
    B = raw('B'); bx = VC+mix(56, 40, 24); g(u(0x20BF), sC, rC-8, *B, nub(bx, H-hc*.5, H+86), nub(bx+mix(130, 134, 144), H-hc*.5, H+86), nub(bx, -86, hc*.5), nub(bx+mix(130, 134, 144), -86, hc*.5)); g(u(0xE3F), sC, rC-8, *B, nub(bx+70, H-hc*.5, H+90), nub(bx+70, -90, hc*.5))

    # ---- arrows that point both ways, and shapes
    al, ah, ta, tz, ac = ar; aw = al+mix(110, 116, 128); hd = shift([Path(al-ah-tz*.5, ac+ah).l(al-tz*.5, ac, al-ah-tz*.5, ac-ah, al-ah+tz*.5, ac-ah, al+tz*.5, ac, al-ah+tz*.5, ac+ah)], aw-al)
    lr_ = [box(tz*.3, ac-ta/2, aw-tz*.3, ac+ta/2), *hd, *rot(hd, 180, aw/2, ac)]; g(u(0x2194), op+16, op+16, *lr_); g(u(0x2195), op+16, op+16, *rot(lr_, 90, aw/2, ac))
    lt = mix(18, 46, 72); sb = op+20
    def tri(q, a, y, line=False):
        """an equilateral triangle; its outline has one thickness all round"""
        r3 = 3**.5; p = [(-q, -q/r3), (q, -q/r3), (0, 2*q/r3)]; out = [poly(*[c for v in p for c in v])]
        if line: s = max(.12, 1-min(lt, q*.42)*r3/q); i = poly(*[c*s for v in p for c in v]); i.hole = True; out.append(i)
        return shift(rot(out, a), 0, y)
    big, small = mix(280, 284, 290), mix(140, 146, 158)
    for a, fl, ol, fs_, os_ in ((0, 0x25B2, 0x25B3, 0x25B4, 0x25B5), (-90, 0x25B6, 0x25B7, 0x25B8, 0x25B9), (180, 0x25BC, 0x25BD, 0x25BE, 0x25BF), (90, 0x25C0, 0x25C1, 0x25C2, 0x25C3)):
        g(u(fl), sb, sb, *tri(big, a, ac)); g(u(ol), sb, sb, *tri(big, a, ac, True)); g(u(fs_), sb, sb, *tri(small, a, ac)); g(u(os_), sb, sb, *tri(small, a, ac, True))
    def hollow(outer, inner): inner.hole = True; return [outer, inner]
    q, ls = mix(260, 264, 270), min(lt, 60); s = mix(118, 124, 134); g(u(0x25A1), sb, sb, *hollow(box(0, ac-q, 2*q, ac+q), box(lt, ac-q+lt, 2*q-lt, ac+q-lt))); g(u(0x25AA), sb, sb, box(0, ac-s, 2*s, ac+s)); g(u(0x25AB), sb, sb, *hollow(box(0, ac-s, 2*s, ac+s), box(ls, ac-s+ls, 2*s-ls, ac+s-ls)))
    rr = q*2/math.pi**.5; g(u(0x25CB), sb, sb, *hollow(loop(el(rr, ac, rr)), loop(el(rr, ac, rr-lt)))); g(u(0x25E6), sb, sb, *hollow(loop(el(s*1.1, ac, s*1.1)), loop(el(s*1.1, ac, s*1.1-ls))))
    dz = lambda a, b: poly(0, ac-b, a, ac, 0, ac+b, -a, ac); q *= R2; g(u(0x25C7), sb, sb, *hollow(dz(q, q), dz(q-lt*R2, q-lt*R2))); a, b = mix(200, 206, 230), mix(370, 372, 380); e = lt*math.hypot(a, b); g(u(0x25CA), sb-10, sb-10, *hollow(dz(a, b), dz(a-e/b, b-e/a)))

    # ---- found missing by the stress test: letters of Azerbaijani, Ewe, Kabiye and their neighbours
    turned = lambda n, h: spin(raw(n), wid(raw(n)), h)
    for c in (0x259, 0x1DD): g(u(c), rd-4, rd, *turned('e', X))
    g(u(0x18F), rC-6, rC, *turned('E.ss01', H)); g(u(0x18E), op, sC, *flip(raw('E'), wid(raw('E')))); g(u(0x28C), dg, dg, *turned('v', X)); g(u(0x245), dg+5, dg+5, *turned('V', H))
    br = mix(118, 126, 146); g(u(0x197), op-26, op-26, box(0, 0, VC, H), bar(VC/2-br*1.1, VC/2+br*1.1, M_)); ib = bar(V/2-br, V/2+br, X/2)
    g(u(0x268), op-26, op-26, box(0, 0, V, X), ib, dot(V/2, k.di, pr)); g(u(0x268)+'.dotless', op-26, op-26, box(0, 0, V, X), ib)
    ob = mix(64, 62, 52); g(u(0x244), op-26, op-26, *raw('U'), bar(-ob, k.Hw+ob, M_)); g(u(0x289), op-26, op-26, *raw('u'), bar(-ob, k.uw+ob, X/2+20))
    g(u(0x189), op-14, rC, *raw('Eth')); tail_ = lambda x: shift([k.foot(x, A-DE, V, hh, *k.hj)], 0, DE); g(u(0x256), rd, op-16, step(tail_(k.bw-V)[0], k.bw-V, m-dn, 1), *k.bR); g(u(0x256)+'.round', rd, op-16, step(tail_(k.ow-V)[0], k.ow-V, m-dn, 1), *k.bo)
    g(u(0x196), sC, op-10, k.foot(0, H, VC, hC, *[q*mix(1.06, 1.08, 1.12) for q in k.hk])); g(u(0x269), st, op-10, k.foot(0, X, vh, hh, *k.hk))
    def gamma(w, top, f, e, r, y, v, ht):
        """two strokes that cross and close in half a circle"""
        c = w/2; O, I = el(c, y, r), el(c, y, r-v, r-ht)
        return leg(0, f, top, c+r-v, v, y), leg(w-e, e, top, c-r, v, y), Path().b(O[2]).b(O[3]).b(rev(I[3])).b(rev(I[2]))
    r = mix(84, 96, 124); g(u(0x263), dg, dg, *gamma(mix(430, 456, 500), X, k.d8, k.u8, r, DE+r-o, mix(20, 60, 82), mix(20, 54, 74)))
    r = mix(112, 124, 152); g(u(0x194), dg+5, dg+5, *gamma(mix(540, 566, 620), H, k.c8, k.U8, r, r-o, mix(20, 72, 98), mix(20, 60, 84)))
    def vhook(w, v, ht, top, q, s):
        """u without its stem; the right side turns in at the top on a quarter circle"""
        r = w/2; O, I = el(r, r-o, r), inn(r, r-o, r-v, r-ht, s); y = top+o-q
        return Path(0, top).b(O[2]).b(O[3]).l(w, y, w-v, y).b(rev(I[3])).b(rev(I[2])).l(v, top), curl(w-q, top+o, v, ht, run=mix(26, 20, 26), rq=q)
    g(u(0x28B), st-10, st-10, *vhook(k.uw, V, h, X, mix(120, 128, 160)+(30 if k.HV else 0), ln*.6)); g(u(0x1B2), sC-4, sC-4, *vhook(k.Hw, VC, hC, H, mix(150, 160, 196)+(30 if k.HV else 0), lc*.6))
    g(u(0x294), op-6, op-2, k.ques[0], box(-vN/2, 0, vN/2, k.yq-k.rq+hN)); g(u(0x191), op-20, op-14, *low(0, VC, M_), *raw('F'))
    iq = mix(118, 124, 144); hook = (iq, mix(170, 184, 224), iq-mix(20, 62, 104)); mid = (A+DE)/2
    g('florin', op-20, op-24, *shift(flip([k.foot(0, mid-DE+20, vh, hh, *hook)], vh), 0, DE), *flop([k.foot(0, A-mid+20, vh, hh, *hook)], A), box(-mix(84, 84, 76), X-h, vh+mix(110, 108, 92), X))
    for c in (0xA78B, 0xA78C): g(u(c), op+12, op+12, *raw('quotesingle'))
    g(u(0x24C), op-26, dg-6, *raw('R'), bar(-ob, k.VC+ob*mix(1.3, 1.3, .6), H*mix(.30, .285, .21))); g(u(0x24D), op-26, op-16, *raw('r'), bar(-ob*1.2, V+ob*1.6, X*.36))
    # turned quotes, half rings for Arabic and Hebrew names, small letters above the line
    fq = flip(raw('quoteright'), wid(raw('quoteright'))); g(u(0x201B), op+8, op+8, *fq); g(u(0x2BD), op+8, op+8, *fq); g(u(0x201F), op+8, op+8, *fq, *shift(fq, k.gp))
    r = mix(86, 94, 112); O, I = el(0, H-r, r), el(0, H-r, r-mix(18, 48, 70), r-mix(18, 44, 60)); hf = Path().b(O[3]).b(O[0]).b(rev(I[0])).b(rev(I[3])); g(u(0x2BE), op, op+6, hf); g(u(0x2BF), op+6, op, *flip([hf], 0))
    g(u(0x207F), sb0, sb0, *mini('n', f, up)); g(u(0x2B0), sb0, sb0, *mini('h', f, up)); g(u(0x2B7), sb0-6, sb0-6, *mini('w', f, up))
    # small signs above and below the line, eighths, fifths and sixths
    pb = raw('plus', S)[:1]; small = [raw('plus', S), pb, shift(pb, 0, mix(90, 90, 104))+shift(pb, 0, -mix(90, 90, 104)), raw('parenleft', S), raw('parenright', S)]
    for i, ps in enumerate(small): g(u(0x207A+i), sb0, sb0, *shift(scale(ps, f), 0, up)); g(u(0x208A+i), sb0, sb0, *shift(scale(ps, f), 0, -150+(12 if i > 2 else 0)))
    for c, a, b in ((0x2150, 'one', 'seven'), (0x2151, 'one', 'nine'), (0x2155, 'one', 'five'), (0x2156, 'two', 'five'), (0x2157, 'three', 'five'), (0x2158, 'four', 'five'), (0x2159, 'one', 'six'), (0x215A, 'five', 'six'), (0x215B, 'one', 'eight'), (0x215C, 'three', 'eight'), (0x215D, 'five', 'eight'), (0x215E, 'seven', 'eight')): g(u(c), sb0+4, sb0+4, *frac(a, b))
    # signs people paste
    dr = raw('degree'); x = wid(dr)+mix(40, 34, 28); g(u(0x2103), op, op-14, *dr, *shift(raw('C'), x)); g(u(0x2109), op, op-14, *dr, *shift(raw('F'), x+mix(20, 14, 8)))
    s0_, m0 = mini('S', .44, H*.56), mini('M', .44, H*.56); g(u(0x2120), op, op+6, *s0_, *shift(m0, wid(s0_)+mix(34, 32, 30)+(12 if k.HV else 0)))
    cc = mini('P', .48); b = bounds(cc); Rc = mix(350, 358, 366); g(u(0x2117), rd, rd, *ring(Rc, M_, Rc, mix(18, 42, 60), mix(18, 40, 58), s=lc*.4), *shift(cc, Rc-(b[0]+b[2])/2+8, M_-(b[1]+b[3])/2))
    ct = mix(22, 76, 128); ck = rot([poly(0, 0, 560, 0, 560, ct, ct, ct, ct, 250+ct*.3, 0, 250+ct*.3)], 45); g(u(0x2713), op+6, op+6, *shift(ck, 0, 70)); cr = rot([box(-300, -ct/2, 300, ct/2)], 45)+rot([box(-300, -ct/2, 300, ct/2)], -45); g(u(0x2717), op+6, op+6, *shift(cr, 0, ac))
    def star(R, q=1): return poly(*[c for i in range(10) for c in (R*q*(.382 if i % 2 else 1)*math.cos(math.radians(90+36*i)), R*q*(.382 if i % 2 else 1)*math.sin(math.radians(90+36*i)))])
    R_ = 350; g(u(0x2605), op, op, *shift([star(R_)], 0, ac-10)); hs_ = star(R_, 1-mix(16, 40, 60)/(R_*.309)); hs_.hole = True; g(u(0x2606), op, op, *shift([star(R_), hs_], 0, ac-10))

    # ---- Vietnamese and Yoruba marks, joined at 0, 0
    up0 = lambda ps: shift(ps, 0, -bounds(ps)[1]); Ta = mix(20, 58, 94)
    hr, hv_, ht = mix(60, 70, 88), mix(19, 45, 56), mix(19, 40, 45); O, I = el(0, 0, hr), el(0, 0, hr-hv_, hr-ht); a, b = ends(O, I, 1, 0, 0, 1)
    M['uni0309'] = up0([Path(-hv_/2, -hr).b(O[3]).b(O[0]).b(split(O[1], 0, a)).b(rev(split(I[1], 0, b))).b(rev(I[0])).b(rev(I[3])).l(-hv_/2, -hr+ht), box(-hv_/2, -hr-mix(34, 30, 20), hv_/2, -hr+ht)])
    M['uni0323'] = [dot(0, -mix(64, 60, 46)-pd*.94, pr*.94)]; vl = mix(150, 140, 130); M['uni0329'] = [box(-Ta/2*.94, -mix(50, 44, 34)-vl, Ta/2*.94, -mix(50, 44, 34))]
    hr = mix(98, 104, 118); tx, ty = Ta*mix(.94, .94, .66), Ta*mix(.80, .80, .60); a, b = arc(0, hr, hr, hr, 3), arc(0, hr, hr-tx, hr-ty, 3); M['uni031B'], M['horn.u'] = [[Path(-e+t, 0).b(a).b(rev(b)).l(-e-t, ty)] for e, t in ((mix(54, 86, 92), mix(9, 0, 0)), (mix(10, 40, 70), 0))]          # on the o the end leans with the ring, or in Thin it would show through on the inside
    # two marks on one letter: the pair fits the height of the tallest single mark, so no line needs more room
    cu = scale(M['circumflexcomb'], mix(.90, .87, .78), mix(.80, .76, .70)); cb = bounds(cu); br = scale(M['brevecomb'], .96, mix(.70, .66, .60)); bb = bounds(br); ga = mix(26, 20, 12)
    # each tone has a place of its own, or small text cannot tell them apart: acute to the right, grave to the left, hook the largest shape that fits under 1000 units on a capital
    fit_ = lambda n, y, most: up0(scale(M[n], min(most, (236-y)/(bounds(M[n])[3]-bounds(M[n])[1])))); yb = bb[3]+mix(6, 4, 2)
    for n, src in (('acute', 'acutecomb'), ('grave', 'gravecomb'), ('hook', 'uni0309'), ('tilde', 'tildecomb')):
        if n == 'tilde': t2 = up0(scale(M[src], .88, mix(.76, .64, .48))); M['circumflex_'+n] = [*cu, *shift(t2, 0, cb[3]+ga)]; M['breve_'+n] = [*br, *shift(t2, 0, bb[3]+ga)]; continue
        yc = cb[3]*(mix(.70, .72, .78) if n == 'hook' else mix(.40, .42, .47)); q = fit_(src, yc, mix(.94, .92, .80) if n != 'hook' else mix(1, .94, .84)); b = bounds(q); side = cb[2]*mix(.74, .68, .60) if n == 'hook' else (mix(240, 282, 286) if n == 'acute' else mix(240, 266, 266))-(b[2]-b[0])          # the hook stands high beside the peak, the acute and grave lie low at the ends; none reaches past 286, so a T or k beside it stays clear even where an app does not kern
        M['circumflex_'+n] = [*cu, *shift(q, cb[0]+cb[2]-side-b[2] if n == 'grave' else side-b[0], yc)]
        q = fit_(src, yb, mix(1, .92, .78)); b = bounds(q); M['breve_'+n] = [*br, *shift(q, -(b[0]+b[2])/2+mix(22, 26, 30)*((n == 'acute')-(n == 'grave')), yb)]
    # marks below the line for Sanskrit, Hebrew and African names
    dn = lambda n, q=1, gp_=mix(52, 46, 34): (lambda ps: shift(ps, 0, -gp_-bounds(ps)[3]))(scale(M[n], q))
    M['uni0331'], M['uni0330'], M['uni032D'], M['uni032E'], M['uni0324'], M['uni0325'] = dn('macroncomb', .94), dn('tildecomb', .94), dn('circumflexcomb', .82), dn('brevecomb', .88), dn('dieresiscomb', .92), dn('ringcomb', .74)
    KEY = {0x300: 'gravecomb', 0x301: 'acutecomb', 0x303: 'tildecomb', 0x304: 'macroncomb', 0x307: 'dotaccentcomb', 0x308: 'dieresiscomb', 0x30A: 'ringcomb', 0x30C: 'caroncomb'}; dots = (0x307, 0x308)
    for a, b in STACK:
        if a in (0x30A, 0x30C) or b == 0x307: lo = mix(.84, .78, .64)
        else: lo = 1
        p = up0(scale(M[KEY[a]], mix(.92, .86, .76)) if a in dots else scale(M[KEY[a]], .94, mix(.86, .80, .70)*lo)); q = up0(scale(M[KEY[b]], mix(.86, .78, .66)) if b in dots else scale(M[KEY[b]], .84, mix(.82, .74, .60)*(.93 if b == 0x30C else 1))); M[f'm{a:04X}_{b:04X}'] = [*p, *shift(q, 0, bounds(p)[3]+mix(34, 30, 20))]
    for a, b in STACK:          # over a capital a pair may not stand taller than the line itself: 1000 units, less the capital and the gap
        n = f'm{a:04X}_{b:04X}'; q = bounds(M[n]); M[n] = [c.map(lambda x, y: (x, q[1]+(y-q[1])*min(1, 238/(q[3]-q[1])))) for c in M[n]]
    return G, M


def T_(k): return k.hp
def k_rp(mix): return mix(140, 144, 152)
