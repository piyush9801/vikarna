"""The rest of GF Latin Core: signs, currency, special letters and accents, on the same rules."""
from types import SimpleNamespace
from pen import *
import letters
from letters import core, ADVS
from more import more


def build(W, T=0):
    if W != 1 and 'exclamdown' not in ADVS[T]: build(1, T)
    G = core(W, T); k = SimpleNamespace(**G.pop('_')); F, rot = k.F, k.rot_
    S = core(.22+W*.98 if W <= 1 else 1.2+(W-1)*(.8 if k.HV else 1.05), T, F); S.pop('_')          # sturdier drawings for small letters
    G['_'] = None; G.pop('_'); L = G
    if k.HV: letters.BLACK = (1.0, k.HV[1]); L = core(W, T, F); L.pop('_'); letters.BLACK = k.HV          # a lighter drawing for the signs that bars run through
    mix, box, ring, dot, leg, el, inn, loop, ends = k.mix, k.box, k.ring, k.dot, k.leg, k.el, k.inn, k.loop, k.ends
    X, H, A, DE, o, V, h, hs, VC, hC, hc = k.X, k.H, k.A, k.DE, k.o, k.V, k.h, k.hs, k.VC, k.hC, k.hc
    st, rd, dg, op, sC, rC, pr, pd, vN, hN, hn, ln, lc = k.st, k.rd, k.dg, k.op, k.sC, k.rC, k.pr, k.pd, k.vN, k.hN, k.hn, k.ln, k.lc
    g = k.g; CUT, T = T, k.hp; Rx = k.Rx
    raw = lambda n, D=G: shift(D[n]['p'], -bounds(D[n]['p'])[0]); wid = lambda ps: bounds(ps)[2]-bounds(ps)[0]
    mini = lambda n, f, y=0: shift(scale(raw(n, S), f), 0, y)
    lo_, com, low = k.lo_, k.com, k.low

    # ---- punctuation
    g('exclamdown', op+14, op+14, *spin(G['exclam']['p'], 0, X)); g('questiondown', op-2, op-6, *spin(G['question']['p'], 0, X))
    g('quotesinglbase', op-2, op-4, com); g('quotedblbase', op-2, op-4, com, *shift([com], k.gp))
    e_ = 2*pd+mix(96, 66, 40); g('ellipsis', op+4, op+4, *[dot(pd+i*e_, low, pr) for i in range(3)])
    g('underscore', 0, 0, box(0, -140-T, 500, -140)); g('backslash', dg, dg, *flip(G['slash']['p'], 0))
    va = V*mix(1, .92, .84); g('bar', st, st, box(0, -160, va, A+60)); mid = (A-100)/2; gb = mix(46, 50, 56)
    g('brokenbar', st, st, box(0, -160, va, mid-gb), box(0, mid+gb, va, A+60))
    bw, y0, y1, tk = mix(150, 160, 180), -140, A+30, hs; vb = V*mix(1, .95, .88)
    br = Path(0, y0).l(bw, y0, bw, y0+tk, vb, y0+tk, vb, y1-tk, bw, y1-tk, bw, y1, 0, y1); g('bracketleft', op+20, op-10, br); g('bracketright', op-10, op+20, *flip([br], bw))
    # brace: straight stem, quarter-circle corners and a 45 degree point
    ym, x, ro = (y0+y1)/2, mix(66, 60, 52), mix(90, 104, 130); ri = mix(70, 46, 34); xb = x+ro; cw = max(xb+mix(40, 36, 40), x+vb+ri+16); th = vb*mix(1.3, 1.24, 1.12); dy = (vb+x-th)*F
    q1, q2, q3, q4 = el(xb, y1-ro, ro), el(x+vb+ri, y1-tk-ri, ri), el(xb, y0+ro, ro), el(x+vb+ri, y0+tk+ri, ri)
    cb = Path(cw, y1).b(q1[1]).l(x, ym+x*F, 0, ym, x, ym-x*F).b(q3[2]).l(cw, y0, cw, y0+tk).b(rev(q4[2])).l(x+vb, ym-dy, th, ym, x+vb, ym+dy).b(rev(q2[1])).l(cw, y1-tk)
    g('braceleft', op, op-8, cb); g('braceright', op-8, op, *flip([cb], cw))
    ar, aw = mix(142, 146, 160), mix(19, 48, 76); g('asterisk', op, op, *shift([q for i in range(3) for q in rot([box(-aw/2, -ar, aw/2, ar)], i*60, 0, 0)], 0, H-ar))
    g('bullet', op+12, op+12, dot(0, 300, pr*mix(2.2, 1.7, 1.25))); g('periodcentered', op+8, op+8, dot(0, 300, pr))
    gh, gt = 140, mix(30, 85, 120); gm = 262
    ang = Path(0, gm).l(gh, gm-gh, gh+gt, gm-gh, gt, gm, gh+gt, gm+gh, gh, gm+gh); ga = gt+mix(84, 66, 62)+(12 if k.HV else 0)
    g('guilsinglleft', op+8, op+8, ang); g('guillemotleft', op+8, op+8, ang, *shift([ang], ga)); an = flip([ang], gh+gt); g('guilsinglright', op+8, op+8, *an); g('guillemotright', op+8, op+8, *an, *shift(an, ga))

    # ampersand: the letters e and t, drawn as one
    r1, r2, mb, xw = k.r1, k.r2, k.mb, 1; tot = H+2*o+hn; r1 = mix(175, 185, 190); r2 = tot/2-r1; mb = -o+2*r2-hn; xw = mix(1, 1, 1.05); c3 = r2*xw; mx = c3+mix(60, 60, 50)
    O, I = el(c3, H+o-r1, r1*xw, r1), inn(c3, H+o-r1, r1*xw-vN*.95, r1-hn, ln*k.op_); t, u = ends(O, I, 0)
    e1 = Path().b(split(O[0], t, 1)).b(O[1]).b(O[2]).l(mx, mb, mx, mb+hn).b(rev(I[2])).b(rev(I[1])).b(rev(split(I[0], u, 1)))
    O, I = el(c3, -o+r2, r2*xw, r2), inn(c3, -o+r2, r2*xw-vN, r2-hn, ln*k.op_); t, u = ends(O, I, 3)
    e2 = Path(mx-30, mb).l(mx-30, mb+hn).b(O[1]).b(O[2]).b(split(O[3], 0, t)).b(rev(split(I[3], 0, u))).b(rev(I[2])).b(rev(I[1]))
    vA = vN*mix(1, 1, .82); tx = 2*c3+mix(30, 30, 26); up = mix(116, 110, 100); g('ampersand', rd-4, op-2, e1, e2, box(mx-6, mb, tx+vA+mix(92, 78, 46), mb+hn), box(tx, mb-up, tx+vA, mb+hn+up))
    # at: a circle around the round a
    s, Ro, cy = mix(18, 50, 78), mix(380, 380, 390), 230; O, I = el(Ro, cy, Ro), inn(Ro, cy, Ro-s, Ro-s, lc*mix(.5, .42, .2)); t, u = ends(O, I, 3, Ro, cy, mix(1, .95, .85))
    ri, vv = mix(165, 170, 180), mix(19, 54, 86); xs = Ro+ri+mix(4, 10, 8); yb = cy-ri; hh = s; rg = (2*Ro-s-xs)/2
    lk = Path(xs, yb+hh).l(xs-vv*.9, yb+hh, xs-vv*.9, yb, xs+rg, yb).b(quarter('hv', (xs+rg, yb), (2*Ro, cy), .57)).b(O[0]).b(O[1]).b(O[2]).b(split(O[3], 0, t)).b(rev(split(I[3], 0, u))).b(rev(I[2])).b(rev(I[1])).b(rev(I[0])).b(quarter('vh', I[0][0], (xs+rg*.86, yb+hh), .56))
    g('at', rd, rd, lk, *ring(xs-ri, cy, ri, vv, vv*.94), box(xs-vv*.9, yb+hh*.5, xs, cy))          # inside stands the round a: a ring and a full stem, as in d and q
    nw, ln_ = mix(548, 576, 640), 96; vn = mix(20, 58, 84); hr = mix(18, 50, 72); lg = lambda x: leg(x+ln_, vn, H, x, vn, 0); a0, a1 = mix(180, 170, 150), mix(430, 420, 420)
    g('numbersign', op, op, lg(mix(116, 104, 82)), lg(mix(320, 326, 338)), box(0, a0, nw-34, a0+hr), box(34, a1, nw, a1+hr))
    # percent: a square and its diagonal
    rp, vp, hp = mix(140, 144, 152), mix(19, 54, 84), mix(18, 50, 78); sf = k.u1*mix(1, 1.25, 1.1); pw_ = H+sf
    g('percent', rd-4, rd-4, *ring(rp, H+o-rp, rp, vp, hp), *ring(pw_-rp, -o+rp, rp, vp, hp), leg(H, sf, H, 0, sf, 0))
    Ts, ws, vs, hz = 500, mix(330, 340, 370), mix(20, 65, 105), mix(20, 45, 70); rs1 = (Ts+2*o+hz)*.25; sp = mix(21, 64, 98); SS = mix(240, 226, 212)
    e1 = k.ess(ws, Ts, vs, hz, rs1, sp, SS, 10, stop=(False, True)); e2 = k.ess(ws, Ts, vs, hz, rs1, sp, SS, 10, stop=(True, False)); so = (Ts+2*o-hz)/2; g('section', op+4, op+4, *shift([e1], 0, so-90), *shift([e2], 0, -90))
    Rc, vc = mix(350, 358, 366), mix(18, 42, 60)
    def badge(n, f):
        c = mini(n, f); b = bounds(c); return [*ring(Rc, H/2, Rc, vc, vc*.96, s=lc*.4), *shift(c, Rc-(b[0]+b[2])/2, H/2-(b[1]+b[3])/2)]
    g('copyright', rd, rd, *badge('C', .48)); g('registered', rd, rd, *badge('R', .48))
    g('ordfeminine', op, op, *mini('a', .58, H-(X+o)*.58)); g('ordmasculine', op, op, *mini('o', .58, H-X*.58))
    Rd = mix(120, 128, 138); g('degree', op, op, *ring(0, H+o-Rd, Rd, mix(19, 50, 78), mix(18, 46, 72)))
    t0, m0 = mini('T', .44, H*.56), mini('M', .44, H*.56); g('trademark', op, op+6, *t0, *shift(m0, wid(t0)+mix(34, 32, 30)+(12 if k.HV else 0)))
    vq = V*mix(1, .92, .82); rq = mix(196, 200, 204); px = rq+40; gq = mix(110, 92, 64); O = el(rq, H-rq, rq)
    g('paragraph', rd, st, Path(px, H-2*rq).l(px, H).b(O[1]).b(O[2]), box(px-10, -110, px+vq, H), box(px+vq+gq, -110, px+2*vq+gq, H), box(px, H-hs*.9, px+2*vq+gq, H))

    # ---- maths and currency
    pL, pc = k.pL, k.pc; eq = mix(84, 84, 90)
    g('minus', op+8, op+8, box(0, pc-T/2, pL, pc+T/2)); g('equal', op+8, op+8, box(0, pc+eq-T/2, pL, pc+eq+T/2), box(0, pc-eq-T/2, pL, pc-eq+T/2))
    cr = rot([box(-pL*.52, -T/2, pL*.52, T/2)], 45)+rot([box(-pL*.52, -T/2, pL*.52, T/2)], -45); pad = (pL-wid(cr))/2; g('multiply', op+8+pad, op+8+pad, *shift(cr, 0, pc))
    dv = T/2+pd+mix(80, 54, 20); g('divide', op+8, op+8, box(0, pc-T/2, pL, pc+T/2), dot(pL/2, pc+dv, pr), dot(pL/2, pc-dv, pr))
    lh = mix(188, 188, 200); tv = T*1.10
    lt = Path(0, pc-tv/2).l(pL, pc-lh-tv/2, pL, pc-lh+tv/2, tv*1.22, pc, pL, pc+lh-tv/2, pL, pc+lh+tv/2, 0, pc+tv/2); g('less', op+8, op+8, lt); g('greater', op+8, op+8, *flip([lt], pL))
    ca = mix(212, 206, 206); cf = mix(20, 60, 94)*R2; g('asciicircum', op+8, op+8, Path(0, H-ca).l(cf, H-ca, ca, H-cf, 2*ca-cf, H-ca, 2*ca, H-ca, ca, H))
    def wave(w, t):
        """two quarter arcs of one circle; both ends fall on 45 degree lines"""
        q = w/(2*R2); a, b, d = q+t/2, q-t/2, q/R2; x1, x2 = w/4, 3*w/4
        return Path().b(seg(x1, -d, b, 135, 90)).b(seg(x1, -d, b, 90, 45)).b(seg(x2, d, a, 225, 270)).b(seg(x2, d, a, 270, 315)).b(seg(x2, d, b, 315, 270)).b(seg(x2, d, b, 270, 225)).b(seg(x1, -d, a, 45, 90)).b(seg(x1, -d, a, 90, 135))
    g('asciitilde', op+8, op+8, *shift([wave(pL*.94, T)], 0, pc))
    vk = mix(19, 58, 84); nub = lambda x, a, b: box(x-vk/2, a, x+vk/2, b); Sw = wid(raw('S'))
    g('dollar', op+6, op+6, *raw('S'), nub(Sw/2, H+o-hc*.5, H+96), nub(Sw/2, -96, hc*.5-o)); g('cent', rd, op-14, *raw('c'), nub(Rx, X+o-h*.5, X+96), nub(Rx, -96, h*.5-o))
    ex = mix(64, 58, 44); er = mix(284, 292, 306); O, I = el(ex+er, H/2, er, k.RC), inn(ex+er, H/2, er-vN, k.RC-hN, lc*k.op_); hb = mix(17, 48, 70); ge = mix(52, 38, 26)
    g('Euro', op-10, op-10, k.ring_cut(ex+er, H/2+mix(60, 66, 76), O, I, 0, 3), box(0, H/2+ge, ex+er+mix(60, 56, 50), H/2+ge+hb), box(0, H/2-ge-hb, ex+er+mix(20, 14, 6), H/2-ge))
    Yw = k.Yw; hy = mix(17, 48, 70); y2, y3 = mix(270, 262, 252), mix(150, 134, 108); by = mix(110, 106, 104); g('yen', dg-2, dg-2, *raw('Y'), box(by, y2, Yw-by, y2+hy), box(by, y3, Yw-by, y3+hy))
    sx, rs = mix(92, 86, 74), mix(168, 176, 200); pt = mix(312, 304, 292); g('sterling', op, op, *shift(flop([k.foot(0, H, vN, hN*mix(1, .9, .82), mix(150, 156, 176), mix(212, 222, 262), mix(130, 84, 46))], H), sx), box(0, 0, mix(416, 426, 456), hN), box(0, pt, mix(306, 316, 346), pt+hn))
    g('uni25CC', rd, rd, *[dot(260+214*math.cos(math.radians(a)), 250+214*math.sin(math.radians(a)), mix(16, 24, 30)) for a in range(0, 360, 36)])

    # ---- rupee, arrows and shapes
    rw, hr_ = mix(440, 450, 470), mix(20, 50, 76)*(.94 if k.HV else 1); rr = H/4; y2 = H*.75+hr_/2; cx = rw-rr-mix(50, 46, 46)
    O, I = el(cx, H-rr, rr), roomy(inn(cx, H-rr, rr-vN, rr-hr_), 0, 3, to=.72); lb = H-2*rr; f1 = k.c1*mix(1, .75, .72); x0 = mix(20, 16, 10); e = hr_*.4
    rl = (lb+hr_)*mix(.80, .80, .82)          # the leg is steeper than 45 degrees, or its foot would run into the next figure
    g('uni20B9', op+10, op+10, box(0, H-hr_, rw, H), box(0, y2-hr_, rw, y2), Path(x0+hr_, lb).b(O[3]).b(O[0]).l(100, H, 100, H-hr_).b(rev(I[0])).b(rev(I[3])).l(x0, lb+hr_), leg(x0, f1*.94, lb+hr_, x0+rl, f1*.94, 0))
    al, ah, ta = mix(560, 570, 592), mix(196, 196, 206), T*mix(1, 1.02, 1); ac = 324; tz = ta*R2
    east = [box(0, ac-ta/2, al-tz*.3, ac+ta/2), Path(al-ah-tz*.5, ac+ah).l(al-tz*.5, ac, al-ah-tz*.5, ac-ah, al-ah+tz*.5, ac-ah, al+tz*.5, ac, al-ah+tz*.5, ac+ah)]; mid = (al/2, ac)
    ds, dh = mix(400, 406, 424), mix(300, 302, 316); b0 = ac-ds/2; ne = [Path(ds, b0+ds).l(ds-dh, b0+ds, ds-dh, b0+ds-ta, ds-ta, b0+ds-ta, ds-ta, b0+ds-dh, ds, b0+ds-dh), Path(ta/R2, b0).l(ds-ta*.5, b0+ds-ta*.5-ta/R2, ds-ta*.5-ta/R2, b0+ds-ta*.5, 0, b0+ta/R2)]
    for n, a in (('uni2192', 0), ('uni2191', 90), ('uni2190', 180), ('uni2193', 270)): g(n, op+16, op+16, *rot(east, a, *mid))
    for n, a in (('uni2197', 0), ('uni2196', 90), ('uni2199', 180), ('uni2198', 270)): g(n, op+16, op+16, *rot(ne, a, ds/2, ac))
    q = mix(260, 264, 270); g('uni25A0', op+20, op+20, box(0, ac-q, 2*q, ac+q)); g('uni25CF', op+20, op+20, loop(el(0, ac, q*2/math.pi**.5))); g('uni25C6', op+20, op+20, poly(0, ac-q*R2, q*R2, ac, 0, ac+q*R2, -q*R2, ac))

    # ---- special letters
    U8, U1 = k.U8, k.U1; E1 = raw('E'); run = H/R8; e0 = run+U8-VC*.10; ab = k.by_
    g('AE', dg-2, op, leg(run, U8, H, 0, U8, 0), box((ab+k.hE)/R8+U8*.5, ab, e0+VC*.5, ab+k.hE), *shift(E1, e0))
    RC = k.Rc; eo = RC+mix(10, 20, 16); O, I = el(RC, H/2, RC, H/2), inn(RC, H/2, RC-k.VCo, H/2-hC, lc); hl = Path().b(I[1]).b(split(I[2], 0, upright(I[2], eo))).l(eo, H-hC); hl.hole = True
    g('OE', rC, op, loop([O[1], O[2]]).l(eo+VC*.5, 0, eo+VC*.5, H), hl, *shift(E1, eo))
    g('ae', rd-2, rd-6, k.a1, k.a2, k.a3, *shift(k.ee(k.R, k.m, V, h, hs, rx=Rx), k.aw-V+mix(0, 4, 40)+(16 if k.HV else 0))); g('oe', rd, rd-6, *raw('o'), *shift(k.ee(k.R, k.m, V, h, hs, rx=Rx), k.ow-V))
    way = k.way; ins = mix(52, 50, 46)
    for n in ('Eth', 'Dcroat'): g(n, op-14, rC, *shift(raw('D'), ins), box(0, way, ins+VC+mix(120, 112, 80), way+hc))
    # eth: the round o with a straight line that touches it
    R, m = k.R, k.m; O = el(Rx, m, Rx, R); t = root(lambda t: at(O[0], t)[1][1]+R2*F*at(O[0], t)[1][0]); (ax, ay), _ = at(O[0], t); n3 = 3**.5; Dn = mix(20, 72, 128); ox, oy = -Dn*R2/n3/F, -Dn/n3; tX = lambda x, y: x-(A-y)/R2/F
    yc = mix(648, 656, 672); bx = tX(ax+ox/2, ay+oy/2)+(A-yc)/R2/F; bl = mix(118, 116, 116)+(18 if k.HV else 0); bt = mix(17, 44, 60)
    g('eth', rd, rd, loop([split(O[0], 0, t), split(O[0], t, 1), *O[1:]]), k.bo[1], Path(ax, ay).l(tX(ax, ay), A, tX(ax+ox, ay+oy), A, ax+ox, ay+oy), *shift(rot([box(-bl, -bt/2, bl, bt/2)], 35.264), bx, yc), w=(0, k.ow))
    g('Thorn', sC, op-8, box(0, 0, VC, H), *k.dee(k.Pw, H/2-k.Pr, H/2+k.Pr, k.vb, hc)); g('thorn', st, rd, box(0, DE, V, A), *k.bL)
    sl = lambda x, y, L, T: rot([box(x-L, y-T/2, x+L, y+T/2)], 45, x, y)
    g('Oslash', rC, rC, *raw('O'), *sl(k.Rc, H/2, (H/2+36)*R2, mix(18, 42, 66)), w=(0, k.Ow)); g('oslash', rd, rd, *raw('o'), *sl(Rx, m, (m+40)*R2, mix(17, 40, 60)), w=(0, k.ow))
    def eszett(v, ht, top, w1, w2, up):
        tot = top+2*o+ht; ru, rl = tot*up/2, tot*(1-up)/2; yu, yl = top+o-ru, -o+rl; mb = yu-ru; cl, c1, c2 = min(ru, w1/2), w1-ru, w2-rl; c1 = max(c1, cl); mx = v+mix(96, 74, 40); m2 = v+mix(60, 56, 50)
        O, I, P, Q = el(c1, yu, w1-c1, ru), roomy(inn(c1, yu, w1-c1-v, ru-ht), 3, to=.68), el(cl, yu, cl, ru), inn(cl, yu, cl-v, ru-ht, ln*mix(1, .5, 0));
        for t_ in range(68, 0, -4):          # the two top corners open as far as they can without meeting
            I2, Q2 = roomy(I, 0, to=t_/100), roomy(Q, 1, to=t_/100)
            if I2[0][3][0]-Q2[1][0][0] >= min(12, I[0][3][0]-Q[1][0][0]): I, Q = I2, Q2; break
        L, M = el(c2, yl, rl), roomy(inn(c2, yl, rl-v, rl-ht), 0, 3, to=.62)
        return [Path(mx, mb).b(O[3]).b(O[0]).b(P[1]).l(0, 0, v, 0).b(rev(Q[1])).b(rev(I[0])).b(rev(I[3])).l(mx, mb+ht), Path(m2, -o).b(L[3]).b(L[0]).l(mx+24, mb+ht, mx+24, mb).b(rev(M[0])).b(rev(M[3])).l(m2, -o+ht)]
    g('germandbls', st, rd-4, *eszett(V, hs, A, mix(410, 420, 446), mix(448, 460, 490), .47)); g('uni1E9E', sC, rC-4, *eszett(VC, hc, H, mix(494, 500, 520), mix(536, 544, 570), .465))
    Hw = k.Hw; bx = mix(44, 44, 44); hz = mix(17, 48, 70); yh = H-mix(170, 166, 160)
    g('Hbar', sC-8, sC-8, *raw('H'), box(-bx, yh-hz/2, Hw+bx, yh+hz/2), w=(-bx*.6, Hw+bx*.6)); yk = A-mix(108, 104, 96); bl, bq = mix(64, 56, 48), mix(150, 130, 96)
    g('hbar', st, st-8, *raw('h'), box(-bl, yk-hz/2, V+bq, yk+hz/2), w=(-16, k.nw)); g('dcroat', rd, st, *raw('d'), box(k.bw-V-bq, yk-hz/2, k.bw+bl, yk+hz/2), w=(0, k.bw+16)); g('dcroat.round', rd, st, *raw('d.round'), box(k.ow-V-bq, yk-hz/2, k.ow+bl, yk+hz/2), w=(0, k.ow+16))
    g('Lslash', sC, op-16, *raw('L'), *sl(VC/2, H/2, mix(150, 150, 186)+(24 if k.HV else 0), mix(17, 50, 78)), w=(-mix(40, 36, 20), k.Lw)); lw = bounds(raw('l'))[2]
    g('lslash', st-10, op-22, *raw('l'), *sl(k.vh/2, mix(384, 380, 384), mix(124, 126, 160)+(22 if k.HV else 0), mix(17, 48, 74)), w=(-mix(40, 32, 12), lw)); g('dotlessj', st, st, k.jt, w=(0, V))

    # ---- accents, drawn with the joining point at 0, 0
    M = {}; up0 = lambda ps: shift(ps, 0, -bounds(ps)[1]); Ta, La = mix(20, 58, 94), mix(150, 156, 172)+(18 if k.HV else 0)
    acu = up0(rot([box(-La/2, -Ta/2, La/2, Ta/2)], 45)); M['acutecomb'] = shift(acu, mix(20, 22, 20)); M['gravecomb'] = flip(M['acutecomb'], 0)
    # circumflex and caron follow rule 3: the rising side is thin, the falling side is thick
    cz, e1, e2 = mix(140, 145, 165), mix(20, 60, 90), mix(40, 90, 150)
    cf = Path(-cz-e1/2, 0).l(-cz+e1/2, 0, (e1-e2)/4, cz-(e1+e2)/4, cz-e2/2, 0, cz+e2/2, 0, (e2-e1)/4, cz+(e1+e2)/4); hc_ = bounds([cf])[3]
    M['circumflexcomb'] = [cf]; M['caroncomb'] = spin([cf], 0, hc_)
    tw = mix(272, 280, 296); M['tildecomb'] = up0(shift([wave(tw, Ta*mix(1, .92, .86))], -tw/2)); M['macroncomb'] = [box(-mix(130, 140, 156), 28, mix(130, 140, 156), 28+Ta*.86)]
    br_ = mix(132, 142, 162); O, I = el(0, br_, br_), el(0, br_, br_-Ta*.92, br_-Ta*.88); M['brevecomb'] = [loop([O[2], O[3]]).b(rev(I[3])).b(rev(I[2]))]
    M['dotaccentcomb'] = [dot(0, pd, pr)]; q = pr*mix(1, .94, .82); dx = mix(92, 98, 108); M['dieresiscomb'] = [dot(-dx, q*k.SQ, q), dot(dx, q*k.SQ, q)]
    q2 = pr*mix(.96, .80, .62); d2_ = q2*k.SQ; M['dieresis.narrow'] = [dot(-d2_-mix(28, 13, 6), d2_, q2), dot(d2_+mix(28, 13, 6), d2_, q2)]
    Rz = mix(92, 104, 118); M['ringcomb'] = ring(0, Rz, Rz, Ta*mix(1, .82, .74), Ta*mix(1, .76, .70), s=ln*.6)
    M['hungarumlautcomb'] = [*shift(acu, -mix(54, 62, 76)), *shift(acu, mix(76, 92, 114))]
    f = .84; cc = scale([com], f); cc = shift(cc, -(bounds(cc)[0]+bounds(cc)[2])/2); M['commaaccentcomb'] = shift(cc, 0, -mix(56, 46, 30)-bounds(cc)[3]); M['commaturnedabovecomb'] = up0(cc)
    tq, hq = Ta*mix(.94, .94, .86), Ta*mix(.80, .80, .74); ro = mix(70, 88, 104); y_ = -mix(40, 30, 28)-ro; O, I = el(0, y_, ro), roomy(el(0, y_, ro-tq, ro-hq), 0, 3, to=.95); xl = -mix(66, 66, 74)
    M['cedillacomb'] = [Path(xl, y_-ro).b(O[3]).b(O[0]).l(-tq/2, y_+ro, -tq/2, y_+ro-hq).b(rev(I[0])).b(rev(I[3])).l(xl, y_-ro+hq), box(-tq/2, y_+ro-hq*.5, tq/2, mix(6, 8, 8, 8, 8, 8))]          # its top hides in the stroke of the letter, also in the thinnest c
    # the ogonek grows out of the letter: both sides run up into it in one sweep, so there is no corner where the inside begins
    ro = mix(84, 98, 112); y_ = mix(4, 6, 6, 6, 6, 6)-ro; tq, hq = Ta*mix(.94, .94, .86), Ta*mix(.80, .80, .74); O, I = el(0, y_, ro), el(0, y_, ro-tq, ro-hq); xl = mix(48, 50, 60)
    out = O[1] if W >= 1 else None; inner = sweep(tq-ro, y_, mix(0, 40, 84), mix(0, 10, 22), (ro-tq)/(ro-hq)**2); xs = mix(26, 44, 92); ye, sl_ = hookend(xs, k.Rx*(letters.WIDE[1] if k.HV else 1), k.R); sl_ = math.degrees(math.atan(sl_)); soft = sweep(tq-ro, y_, xs, ye+1, (ro-tq)/(ro-hq)**2, sl_-1, sl_+1) if W >= 1 else None          # soft: under a round letter it arrives along the curve of the letter itself
    if W < 1: re = 66+k.V-20; out = rev(sweep(-re, y_, -k.V, 0, 1/re)); O = [None, None, arc(0, y_, re, ro, 2)]; I = [None, None, arc(0, y_, re-tq, ro-hq, 2)]; inner = sweep(tq-re, y_, 0, 0, (re-tq)/(ro-hq)**2); soft = sweep(tq-re, y_, xs, ye+1, (re-tq)/(ro-hq)**2, sl_-1, sl_+1)
    M['ogonekcomb'] = [Path(mix(0, 28, 70), mix(5, 14, 30)).b(out).b(O[2]).l(xl, y_-ro, xl, y_-ro+hq).b(rev(I[2])).b(soft)]
    # the same hook for letters with a flat foot (a A i I E): it ends on the baseline, so it can meet the corner of the stem exactly
    lo_, hi_ = 0., 1.
    for _ in range(40): t_ = (lo_+hi_)/2; lo_, hi_ = (t_, hi_) if split(inner, 0, t_)[3][1] < 0 else (lo_, t_)
    low_ = split(inner, 0, t_); cx_ = low_[3][0]
    M['ogonek.flat'] = [Path(cx_, 0).l(cx_-8, 14).b(out).b(O[2]).l(xl, y_-ro, xl, y_-ro+hq).b(rev(I[2])).b((*low_[:3], (cx_, 0)))]
    M['ogonek.alone'] = [Path(cx_, 0).b(out).b(O[2]).l(xl, y_-ro, xl, y_-ro+hq).b(rev(I[2])).b((*low_[:3], (cx_, 0)))]          # the sign on its own: a plain cut on top
    more(W, CUT, G, M, k, S, wave, (al, ah, ta, tz, ac), L); return G, M, k
