"""Vikarna for Hindi: the letters of akshar.py, written with the pen of kalam.py, placed as glyphs in font units.
T 0: the headline cut, T 1: the reading cut; wt 100 to 900. The headline is 630 units high in the headline cut and 672 in the reading cut."""
import os, json; import kalam; from akshar import write; from outline import Path, poly, flat
SLOPE = 1/6 if os.environ.get('ITAL') == '1' else 0; IM = {}; ROW = {}            # SLOPE: the italic leans one unit for every six; IM: the short i for an arch of any length; ROW: the heights on which letters hand over to one another, in units
RAKAR = 'ka kha ga gha ca ja nna tha dha na pa pha ba bha ma ya la va ssa sa'.split(); ROOF = 'tta ttha dda ddha cha'.split()          # ra as a stroke from the upright, and as a roof under the letter
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', '')
STEMS = {0: {100: 20, 200: 34, 300: 50, 400: 66, 500: 78, 600: 92, 700: 108, 800: 127, 900: 148}, 1: {100: 28, 200: 45, 300: 63, 400: 80, 500: 92, 600: 105, 700: 121, 800: 139, 900: 158}}
WIDE = {500: 1.008, 600: 1.017, 700: 1.03, 800: 1.047, 900: 1.07}                 # the heavier weights stand on wider squares: the strokes grow and the openings stay open
LEAN = {0: {100: -.30, 200: -.32, 300: -.34, 400: -.35, 500: -.34, 600: -.32, 700: -.30, 800: -.28, 900: -.26}, 1: {100: -.24, 200: -.26, 300: -.28, 400: -.28, 500: -.28, 600: -.27, 700: -.26, 800: -.24, 900: -.22}}   # how much thick and thin. Below 0: the pen of Hindi is cut the other way than the pen of English, so a round is thickest at the top left and the bottom right
THIN = {500: .025, 600: .055, 700: .085, 800: .12, 900: .155}                  # letters with many strokes are a little lighter inside as the weight grows; their main upright is not
MANY = 'da a sa e ya bha la kha gha dha da_ya cha ddha jha dda nga u uu ja_nya ta_ra sha_ra ra_u ra_uu sha tha lla nya ja ca pha seven om avagraha ta_ra.j ca_ca da_ma na_na aCandra tta_ya ttha_ya dda_ya ddha_ya cha_ya'.split()
MOST = 'ha ba ssa ka_ssa ri rri li lli i jha om one three four six nine da_va da_dha tta_tta tta_ttha dda_dda dda_ddha da_da ha_ma ha_ya ha_na ha_va ha_ra ra_uu da_ba da_gha da_bha da_ga tta_va dda_va cha_va ttha_ttha ha_la nga_ga nga_ka'.split()
# how much lighter the pen of a letter is than the main uprights, in steps of THIN; below 0: heavier. Measured, so that no letter of a thick weight is a dark patch or a pale one
EVEN = json.load(open(DATA+'even.json'))
def lighter(b):
    if b not in EVEN['k'] and b[:3] == 'da_' and b.endswith(('_u', '_uu', '_ri')): b = b.rsplit('_', 1)[0]          # with a sign below, a letter keeps its own pen
    return EVEN['k'].get(b, 1.75 if b in MOST else 1 if b in MANY else 0)
_s = json.load(open(DATA+'splits.json'))          # in how many curves each piece of a stroke is drawn, the same in every weight
kalam.TURN.update({(k, int(i)): False for k, v in _s.pop('_flat', {}).items() for i in v}); kalam.SPLIT.update({k: {int(i): n for i, n in v.items()} for k, v in _s.items()})


NECK = [9., .32, 8., .25]          # the white under the top line, in drawing units: headline cut in Regular and how fast it closes with weight; the same for the reading cut
def measures(T, wt):
    fx = WIDE.get(wt, 1); s = 6.3 if not T else 6.72; V = STEMS[T][wt]/fx; kh = fx**.5; h = V*kh*((.95-.0018*V) if not T else (.99-.0016*V))*(1-.12*max(0, wt-400)/500); h = V-(V-h)*(1-.28*max(0, wt-400)/500); hd = V*kh*(.85-.001*V); return fx, s, V/s, h/s, hd/s
class Pen(float): level = 1.          # a thinner pen whose level strokes keep their weight
def drawn(T, wt, c):
    """every letter with the pen c times as heavy, its main upright as heavy as the weight asks"""
    fx, s, v, h, hd = measures(T, wt); D = max(0, v-10.5); hv = min(1, D/6); gap = (NECK[0]-NECK[1]*D) if not T else (NECK[2]-NECK[3]*max(0, v-11.9)); top = 75.6-.43*D+.5*T; bot = 13.3-.37*D
    return write(v*c, h*getattr(c, 'level', c), hd, v, D, hv, LEAN[T][wt], .2 if not T else .1, top, bot, T, fx)
def penned(path, V, h, lean, q, fx, name, arm):
    """one stroke. A start cut ('lock', y) is a tail that leaves the 45 degree corner of a level arm at y: its cut is made exactly as high as the arm, top and bottom"""
    if not isinstance(q[2], tuple): return kalam.trace(path, V, h, lean, 1, q[2], q[3], q[4], fx, name)
    K = 1.; w = path.split(); y = q[2][1]
    for _ in range(4):
        ps = kalam.trace(' '.join(w), V*K, h*K, lean, 1, 45, q[3], q[4], fx, name); e = sorted(p[1] for p in ps[0].ends[0]); up = y-(e[0]+e[1])/2
        if abs(up) < .02 and abs(e[1]-e[0]-arm) < .03: break
        K *= arm/(e[1]-e[0])
        for i, f in ((1, 1), (4, 1), (6, .5)): w[i] = repr(float(w[i])+up*f/fx); w[i+1] = repr(float(w[i+1])+up*f)
    return ps
def letters(T=0, wt=400):
    """every glyph of one drawing, in units: p the outlines, w the width, top where a sign above stands, bot where a sign below hangs, end the corners of an arm"""
    fx, s, v, h, hd = measures(T, wt); H = 100*s; d_ = THIN.get(wt, 0); sets = {}; G = {}; X = s*fx
    def pick(n):
        b = n.split('.')[0]; k = lighter(b), EVEN['level'].get(b)          # level: letters that hand an arm to the next keep the weight of their level strokes; only what falls and rises gets lighter or heavier
        if k not in sets:
            c = Pen(1-k[0]*d_)
            if k[1] is None: c.level = float(c)
            else: c.level = 1-k[1]*d_
            sets[k] = c, drawn(T, wt, c)
        return sets[k]
    base = pick('aaMatra')
    def ink(q, c, name, dx=0):
        """one stroke in units"""
        if q[0] == 'box': return [poly(*(a for z in ((q[1]*X+dx, q[2]*s), (q[3]*X+dx, q[2]*s), (q[3]*X+dx, q[4]*s), (q[1]*X+dx, q[4]*s)) for a in z))], [((q[1]*X+dx, q[2]*s), (q[1]*X+dx, q[4]*s)), ((q[3]*X+dx, q[2]*s), (q[3]*X+dx, q[4]*s))]
        if q[0] == 'tri': return [poly(q[1]*X+dx, q[2]*s, q[3]*X+dx, q[4]*s, q[3]*X+dx, q[2]*s)], None
        if q[0] == 'gem': x, y, r = q[1]*X+dx, q[2]*s, q[3]*s; return [poly(x, y-r, x+r, y, x, y+r, x-r, y)], None
        k = q[5]; kv, kh = k if isinstance(k, tuple) else (k, k); ch = getattr(c, 'level', c); ps = penned(q[1], v*fx*c*kv, h*ch*kh, LEAN[T][wt], q, fx, name, h*ch); m = lambda z: (z[0]*s+dx, z[1]*s); out = []
        for p in ps: o = Path(); o.p = [(z[0], *map(m, z[1:])) for z in p.p]; o.x, o.y = o.p[-1][-1]; o.hole = p.hole; out.append(o)
        return out, [tuple(map(m, e)) for e in ps[0].ends] if hasattr(ps[0], 'ends') else None
    box = lambda a, b: poly(a, H-hd*s, b, H-hd*s, b, H, a, H)
    def place(n, o, c):
        if o.get('mark'): return dict(p=[p for i, q in enumerate(o['q']) for p in ink(q, c, f'{n}:{i}')[0]], w=0, top=None, mark=1)
        d = o['l']*X; ps = []; ends = []
        for i, q in enumerate(o['q']): p, e = ink(q, c, f'{n}:{i}', d); ps += p; ends.append(e)
        head = o['head']; x0 = None if head == 0 else -5 if head[0] is None else head[0]*X+d
        if 'arm' in o:
            if o['arm'] is None: w = round(o['w']*X+d+6.5*X); return dict(p=ps+([box(x0, w+5)] if o['headline'] else []), w=w, top=None)
            e = ends[o.get('at', -1)][o['arm']]; w = max(x for x, y in e); return dict(p=ps+([box(x0, w+5)] if o['headline'] else []), w=w, top=None, end=sorted(e, key=lambda z: z[1]), headline=o['headline'])
        w = round(o['w']*X+d+o['r']*X); t = o['top']; bt = o['bot']; return dict(p=ps+([] if x0 is None else [box(x0, w+5)]), w=w, dx=d, c=c, top=None if t is None else round(t*X+d), bot=None if bt is None else (round(bt[0]*X+d), round(bt[1]*s)))
    Y_ = lambda y: (base[1][4]+(y-11)*(base[1][5]-base[1][4])/71.8)*s; ROW['now'] = dict(v=v*X, thin=.07*min(1.15, max(0, v-10.5)/11.45)*h*s, n=Y_(55), y=Y_(57), j=Y_(67.5), h=h*s, at=dict(na=27*X, sha=20*X, sa=19.5*X, ya=(v+.2)*X, tha=(v+.6)*X))
    for n in base[1][0]:
        if n != 'jha.wide': c, (Q, *_) = pick(n); G[n] = place(n, Q[n], c)
    iM = base[1][1]
    def im(L): return place('iMatra', iM(L/X), 1)
    IM[T] = im
    G['iMatra.0'] = im(75*X)
    lo, rf = base[1][2:4]; kj = 1-.24*min(1, max(0, v-10.5)/6)
    for n in RAKAR+ROOF+['jha']:
        c, (Q, *_) = pick(n); z = place(n, Q['jha.wide'], c) if n == 'jha' else G.get(n) or place(n, Q[n], c); t = z['top']/X; ps = []
        if n in ROOF: x, y = z['bot']; q = rf(x/X, y/s+1.5); b = (x, y-round(20*s))
        elif n == 'jha': q = (lo(t, 25, kj),); b = None
        else: q = (lo(t),); b = None
        if n not in ROOF:                                      # its lower edge leaves the upright well above the foot or right at it: no crumb of the foot looks out
            o = flat(ink(q[0], 1, f'{n}_ra:0')[0][0]); xl = (t-base[1][6]/2)*X-1; e = min(y1+(y0-y1)*(xl-x1)/(x0-x1) for (x0, y0), (x1, y1) in zip(o, o[1:]+o[:1]) if (x0 > xl) != (x1 > xl)); hh = h*s
            if -5 < e < .48*hh: q = (lo(t, (25 if n == 'jha' else 17)+((.5*hh-e) if e > .27*hh or n == 'jha' else (-7-e))/s, kj if n == 'jha' else 1.),)
            if n in ('gha', 'dha'):                            # the white between the bowl and this stroke ends at the upright in a clean point, not in a flat of a few units
                at = lambda P, x: [y0+(y1-y0)*(x-x0)/(x1-x0) for o in P for (x0, y0), (x1, y1) in zip(o, o[1:]+o[:1]) if (x0 > x) != (x1 > x)]; f = flat(ink(q[0], 1, f'{n}_ra:0')[0][0]); d_y = min(at([flat(p) for p in z['p']], xl+.5))-max(at([f], xl+.5))
                if 0 < d_y < 13 and (d_y < 2.5 or min(at([f], xl+.5)) > .3*hh): u = q[0][1].split(); i_ = [i for i, t_ in enumerate(u) if not t_.isalpha()][1::2]; u = [repr(float(t_)+(d_y+.6)/s) if i in i_ else t_ for i, t_ in enumerate(u)]; q = ((*q[0][:1], ' '.join(u), *q[0][2:]),)
        for i, k in enumerate(q): ps += ink(k, 1, f'{n}_ra:{i}')[0]
        if n in ROOF: b = (b[0], round(min(q[1] for p in ps for c in p.p for q in c[1:])-2.2*s))          # a sign hangs clear below the roof
        G[n+'_ra'] = dict(z, p=z['p']+ps, bot=b)
    return G
