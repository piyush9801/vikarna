"""How the letters are put together: vowels with their signs, dots, ra below, half letters that reach the next letter, the headline that never breaks, and the rules by which a font picks all of these.
compose() gives one drawing, features() the rules in the language of OpenType feature files"""
import os, sys, json, math, numpy as np; from collections import defaultdict
import arms, space; from deva import letters, DATA, ROW, STEMS, WIDE, SLOPE, RAKAR, ROOF; from outline import Path, poly, shift, bounds, at, lines
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); from letters import core as latin          # sources/letters.py: the comma is the one of the Latin
CONS = dict(zip('ka kha ga gha nga ca cha ja jha nya tta ttha dda ddha nna ta tha da dha na nnna pa pha ba bha ma ya ra rra la lla llla va sha ssa sa ha'.split(), range(0x915, 0x93A)))
U = {n: u for n, u in CONS.items() if n not in ('nnna', 'rra', 'llla')} | dict(a=0x905, i=0x907, u=0x909, uu=0x90A, ri=0x90B, e=0x90F, om=0x950, avagraha=0x93D, aaMatra=0x93E, iiMatra=0x940, uMatra=0x941, uuMatra=0x942, riMatra=0x943,
    rri=0x960, li=0x90C, lli=0x961, abbr=0x970, rriMatra=0x944, liMatra=0x962, lliMatra=0x963, udatta=0x951, anudatta=0x952, candra=0x945, eMatra=0x947, aiMatra=0x948, oCandra=0x949, oMatra=0x94B, auMatra=0x94C, halant=0x94D, candrabindu=0x901, anusvara=0x902, visarga=0x903, nukta=0x93C, danda=0x964, ddanda=0x965) \
    | dict(zip('zero one two three four five six seven eight nine'.split(), range(0x966, 0x970)))
VOWEL = {'aa': (0x906, 'aaMatra'), 'o': (0x913, 'oMatra'), 'au': (0x914, 'auMatra'), 'aCandraO': (0x911, 'oCandra')}
OVER = {'ii': (0x908, 'i', 'reph'), 'ai': (0x910, 'e', 'eMatra'), 'eCandra': (0x90D, 'e', 'candra'), 'aCandra': (0x972, 'a', 'candra')}                  # a vowel with a sign above it
DOTS = 'dda ddha ka kha ga ja pha ya na'.split()                             # letters with a dot whose dot makes room for a sign under the letter
NUKTA = dict(ka=0x958, kha=0x959, ga=0x95A, ja=0x95B, dda=0x95C, ddha=0x95D, pha=0x95E, ya=0x95F, na=0x929, ra=0x931, lla=0x934)
CJCT = {'na_na': 'na na', 'ca_ca': 'ca ca', 'ka_ssa': 'ka ssa', 'ja_nya': 'ja nya', 'da_ya': 'da ya', 'da_va': 'da va', 'da_dha': 'da dha', 'tta_tta': 'tta tta', 'ta_ra': 'ta ra', 'sha_ra': 'sha ra', 'da_ra': 'da ra',
    'tta_ttha': 'tta ttha', 'dda_dda': 'dda dda', 'dda_ddha': 'dda ddha', 'da_da': 'da da', 'da_ma': 'da ma', 'ha_ma': 'ha ma', 'ha_na': 'ha na', 'ha_ya': 'ha ya', 'ha_va': 'ha va',
    **{n: n.replace('_', ' ') for n in 'tta_ya ttha_ya dda_ya ddha_ya cha_ya da_ba da_gha da_bha da_ga tta_va dda_va cha_va ttha_ttha ha_la nga_ga nga_ka'.split()}}
ROOM = json.load(open(DATA+'room.json'))['pieces']          # pieces of headline for places where two syllables would run into each other
UNDER = 'da da_da da_dha da_va da_ra da_ba da_gha da_bha da_ga'.split()          # letters whose tail runs on into the sign under them
ABOVE = ['eMatra', 'aiMatra', 'reph', 'reph.i', 'reph.ii', 'reph.k', 'reph.m', 'reph.n', 'reph.p', 'candra', 'candrabindu', 'anusvara', 'anusvara.e', 'anusvara.m', 'anusvara.r', 'anusvara.k', 'anusvara.i', 'anusvara.a', 'anusvara.c', 'candrabindu.e', 'candrabindu.r', 'candrabindu.q', 'candrabindu.k', 'candrabindu.c', 'udatta']; BELOW = ['uMatra', 'uuMatra', 'uMatra.r', 'uuMatra.r', 'riMatra', 'riMatra.r', 'uMatra.d', 'uuMatra.d', 'riMatra.d', 'rriMatra', 'liMatra', 'lliMatra', 'halant', 'halant.d', 'nukta', 'anudatta']


def belly(g, n, r_, gap):
    """where the dot hangs: under the lowest point of the first bowl, clear of the upright. Beside the leg of ra, which leaves no room below it. Gives x, and the height for ra"""
    ps = g['p'][:-1]; pt = [q for p in ps for l in lines(p) for q in l]; x0 = min(q[0] for q in pt)
    if n == 'ra': y = .35*r_; return min(q[0]+q[1] for q in pt if q[1] < 330)-gap*2**.5-r_-y, y
    lim = x0+(g['top']-x0)*.55 if n == 'kha' else g['top']-ROW['now']['v']/2-6; xs = np.arange(x0+12, lim, 3); f = np.array([floor_at(ps, x-5, x+5) for x in xs]); k = xs[f < f.min()+5]; x = (k.min()+k.max())/2
    return min(x, g['top']-ROW['now']['v']/2-gap-r_), None          # never closer to the upright than to the bowl
def left_at(ps, y0, y1):
    """the ink that lies furthest to the left between two heights"""
    lo = 9e9
    for p in ps:
        for (a, b), (c, d) in lines(p):
            for t in range(9):
                y = b+(d-b)*t/8
                if y0 <= y <= y1: lo = min(lo, a+(c-a)*t/8)
    return lo
def floor_at(ps, x0, x1):
    """the lowest ink between two places"""
    lo = 9e9
    for p in ps:
        z = None
        for c in p.p:
            pts = [(z[0]+(c[1][0]-z[0])*t/12, z[1]+(c[1][1]-z[1])*t/12) for t in range(13)] if c[0] == 'L' and z else [at((z, *c[1:]), t/16)[0] for t in range(17)] if c[0] == 'C' else [c[1]]
            lo = min([lo]+[y for x, y in pts if x0 <= x <= x1]); z = c[-1]
    return lo
EYELASH = {'rra.h': 'ra_n'}          # the short ra of Marathi and Nepali belongs to the letter rra
JA = 'ja ja_n ja_ra ja_n_ra'.split()              # the level stroke of ja stands higher than the arms: before it ja has a form .o
DDA = 'dda dda_ra dda_n dda_n_ra dda_dda dda_ddha dda_ya dda_va'.split(); NA = ['na', 'na_ra', 'na.h']; SHA = ['sha', 'sha.h']
ALT = {'va': DDA, 'ba': DDA, 'ja': JA, 'ma': NA, 'na': ['ma', 'ma_ra', 'ma.h', 'bha', 'bha_ra', 'bha.h']}                                     # the letters before which a half letter takes its form .o: without arm, or with the arm on the row of that letter
HA = 'ha ha_ra ha.h ha_ma ha_na ha_ya ha_va ha_la'.split()
MID = {**{n: NA+DDA for n in 'ca pa ssa gha dha ya tha'.split()}, 'sa': NA, 'ja': NA, **{n: ['sa', 'sa_ra', 'sa.h']+(['kha', 'kha_n', 'kha_ra', 'kha.h', 'kha_n.h'] if n == 'na' else ['sha', 'sha_ra', 'sha_n', 'sha.h']) for n in ('na', 'ma', 'bha')}, **{n: DDA+HA+['ma', 'ma_ra', 'ma.h'] for n in 'la ka pha ta'.split()}}        # and those before which it takes its form .n
JB = dict.fromkeys('ka la ta pha na'.split(), JA)
YA = {n: ['ya', 'ya_n', 'ya_ra', 'ya.h']+['tha', 'tha_ra', 'tha.h']*(n in ('ma', 'bha')) for n in ('na', 'sa', 'ma', 'bha')}                                       # .y: the arm on the shoulder of ya
TRA = ['sa']                # half letters whose arm lies on the row of the arch of tra: after them it takes its form .j
TIP = 'ya tha sa sha kha ra jha i'.split(); OPEN = 'tha dha bha sha'.split()                 # letters that begin with an open loop, without headline: before them a half letter takes its form .s
FORMS = [('other', '.o.h', ALT), ('mid', '.n.h', MID), ('shoulder', '.y.h', YA), ('level', '.j.h', JB)]                 # the lookup, the ending of the glyph name, and before which letters
def form(G, h, b):
    v = form_(G, h, b); k = arms.which(v, b); return f'{v}.a{k}' if k and f'{v}.a{k}' in G else v
def form_(G, h, b):
    """the glyph a half letter h has before the letter b"""
    for _, x, D in FORMS:
        if h[:-2]+x in G and b in D.get(h[:-2].replace('_n', ''), []): return h[:-2]+x
    v = h[:-2]+'.s.h'; return v if v in G and b.split('_')[0].split('.')[0] in OPEN else h
APART = {tuple(x) for x in json.load(open(DATA+'apart.json'))}          # the pairs that no arm can join: the same ones in every weight
PAIRS = json.load(open(DATA+'pair-counts.json')); SET = {}          # how often two letters meet in Hindi; which letter an arm was laid level with
def remap(p, f):
    z = Path(); z.hole = p.hole; z.p = [(c[0], *map(f, c[1:])) for c in p.p]; return z
CUPS = [n+'.n.h' for n in ('ca', 'pa', 'ssa', 'gha', 'dha', 'ya', 'tha')]; soft_ = lambda t: 1-(1-min(1, max(0, t)))**2
def follow(a, p, all_, e, mv, y0, y1, d0, d1):
    """where an arm is laid a little lower or higher (its underside by d0, its top by d1), the stroke it grows out of goes along: all of it near the arm, less and less towards its far end. So no bump and no barb stays behind"""
    on = [c[-1] for c in p.p]; lo = min(q[1] for q in on); hi = max(q[1] for q in on); near = lambda q, z: abs(q[0]-z[0])+abs(q[1]-z[1]) < .2
    if a[:2] == 'sa':
        if lo > y1+5: f = lambda q: q          # the headline
        elif lo < y0-20: f = lambda q: mv(q) if mv(q) != q else (q[0], q[1]+(d0*soft_((q[1]-lo)/(y0-lo)) if q[1] < y0 else d0+(d1-d0)*min(1, (q[1]-y0)/(y1-y0))))
        elif hi > y1+20: f = lambda q: mv(q) if mv(q) != q or q[1] <= y1 else (q[0], q[1]+d1*soft_((hi-q[1])/(hi-y1)))
        else: f = mv
        return [(c[0], *map(f, c[1:])) for c in p.p]
    ends = [next((i for i, q in enumerate(on) if near(q, z)), None) for z in e]
    if None in ends:
        if a == 'ssa.n.h' and lo < y0 and hi > y1:          # the slanting stroke of ssa ends on that stroke
            x_ = (min(q[0] for q in on)+max(q[0] for q in on))/2; b_ = min(c[-1][1] for z in all_ for c in z.p); return [(c[0], *[(q[0], q[1]+d0*soft_((q[1]-b_)/(y0-b_))) if q[0] > x_ else q for q in c[1:]]) for c in p.p]
        return p.p
    n = len(on)-(1 if near(on[0], on[-1]) else 0); c = [list(q) for q in p.p]; sg = lambda i: c[i] if i else (c[n] if len(c) > n else None)          # the piece that ends in point i
    for i, other, y_, d in ((ends[0], ends[1], e[0][1], d1 if e[0][1] > e[1][1] else d0), (ends[1], ends[0], e[1][1], d1 if e[1][1] > e[0][1] else d0)):
        i %= n; other %= n; w = -1 if (i+1) % n == other else 1; run = [i]
        while len(run) < n and on[(run[-1]+w) % n][1] <= on[run[-1]][1]+.3: run.append((run[-1]+w) % n)
        b_ = on[run[-1]][1]; g = lambda q: (q[0], q[1]+d*soft_((q[1]-b_)/max(1, y_-b_))); new = {}
        for k, j in enumerate(run):
            if k:
                z = sg(j if w == 1 else run[k-1])
                if z and z[0] == 'C': z[1:3] = [g(q) for q in z[1:3]]
            new[j] = g(on[j])
        for j, q in new.items():
            c[j][-1] = q
            if j == 0 and len(c) > n: c[n][-1] = q
    return [tuple(q) for q in c]
def level(G):
    """the dense letters have a little less weight, their level strokes too. Where an arm runs on into the level stroke of one letter, its top is laid on the top of that stroke, or a step of a few units shows"""
    SET.clear()          # what the weight before left behind does not belong to this one
    def top(n, x):
        """the top of the level stroke of a letter, x units from its left edge"""
        r = [y0+(x-x0)*(y1-y0)/(x1-x0) for p in G[n]['p'][:-1] for (x0, y0), (x1, y1) in lines(p) if min(x0, x1) <= x < max(x0, x1)]; return r
    R_ = ROW['now']
    for b, k, forms in (('na', 'n', ['sa.n.h', 'ja.n.h', 'ja_n.n.h', 'ma.o.h']+[n+'.n.h' for n in ('ca', 'pa', 'ssa', 'gha', 'dha', 'ya', 'tha')]), ('sha', 'n', [n for n in G if n.endswith('.s.h') and n != 'jha.s.h']), ('sa', 'n', ['ma.n.h', 'bha.n.h']), ('ya', 'y', ['ma.y.h', 'bha.y.h', 'sa.y.h', 'ja.h', 'ja_n.h']), ('tha', 'y', ['sa.s.h', 'na.s.h', 'na_n.s.h', 'ja.s.h', 'ja_n.s.h'])):          # not half jha: its arm keeps the thickness it has at the body, or a step shows where it begins
        r = top(b, G[b]['dx']+R_['at'][b]); hh = R_['h']*G[b]['c']; hi = min(r, key=lambda v: abs(v-R_[k]-hh/2)); lo = hi-hh
        if b in ('ya', 'tha'):          # the underside of the arm runs into the point at the left of the letter
            q = [z for p in G[b]['p'][:-1] for l in lines(p) for z in l if abs(z[1]-lo) < 16]; x_ = min(z[0] for z in q); lo = min(z[1] for z in q if z[0] < x_+2)
        for a in forms:
            e = G.get(a, {}).get('end')
            if not e or abs(e[0][0]-e[1][0]) > 1 or abs((e[0][1]+e[1][1])/2-R_[k]) > 9: continue
            y0, y1 = sorted(v for _, v in e); g = G[a]; mv = lambda q: (q[0], hi) if abs(q[1]-y1) < .6 else (q[0], lo) if abs(q[1]-y0) < .6 else q; out = []
            for p in g['p']:
                z = Path(); z.hole = p.hole; ys = [q[1] for c in p.p for q in c[1:]]; y_ = min(ys)
                if a[:2] == 'ja' and len(p.p) > 6: f = lambda q: (q[0], y_+(q[1]-y_)+(hi-y1)*max(0, (q[1]-y_)/(y1-y_))**1.4)          # the hook of ja hangs on the bar: it follows as a whole
                elif a[:2] == 'sa' or a in CUPS: z.p = follow(a, p, g['p'], e, mv, y0, y1, lo-y0, hi-y1); out.append(z); continue
                else: f = mv
                z.p = [(c[0], *map(f, c[1:])) for c in p.p]
                if f is mv:          # a curve that begins or ends on the arm goes along as a whole, or its first bit turns into a barb
                    for i, c in enumerate(p.p):
                        if c[0] != 'C' or not i: continue
                        a_, b_ = p.p[i-1][-1][1], c[-1][1]; da, db = z.p[i-1][-1][1]-a_, z.p[i][-1][1]-b_
                        if abs(a_-b_) > 1 and (da or db): z.p[i] = ('C', *[(q[0], q[1]+(db+(da-db)*min(1, max(0, (q[1]-b_)/(a_-b_))) if mv(q) == q else mv(q)[1]-q[1])) for q in c[1:3]], z.p[i][-1])
                out.append(z)
            G[a] = dict(g, p=out, end=[mv(q) for q in e]); SET[a] = b
    q = [z for l in lines(G['ja']['p'][0]) for z in l]; hi = max(z[1] for z in q if z[0] < min(v[0] for v in q)+R_['v']); lo = hi-R_['h']*G['ja']['c']          # the top of the left end of ja, level with its bar
    for a in ('ta.j.h', 'na.j.h', 'na_n.j.h'):
        if a in G: g = G[a]; y0, y1 = sorted(v for _, v in g['end']); f = lambda q: (q[0], hi) if abs(q[1]-y1) < .6 else (q[0], lo) if abs(q[1]-y0) < .6 else q; G[a] = dict(g, p=[remap(p, f) for p in g['p'][:-1]]+g['p'][-1:] if g['headline'] else [remap(p, f) for p in g['p']], end=[f(q) for q in g['end']])
    for a in [n for n in G if n.endswith('.j.h') and n[:2] in ('ka', 'la', 'ph')]:          # the outer edge of the arch meets the corner of the left end of ja
        g = G[a]; e = [tuple(v) for v in g['end']]; y = max(v[1] for v in e); l = math.hypot(e[0][0]-e[1][0], e[0][1]-e[1][1]); dy = abs(e[0][0]-e[1][0])/l; new = arms.corners(e, max(0, (y-hi)/dy), 0); ps = arms.ended(g, e, new); assert ps, a; G[a] = dict(g, p=ps, end=list(new))
    if G.get('sa.h', {}).get('end') and 'ta_ra.j' in G:          # the foot of the arch of tra ends exactly on the underside of the bar of half sa
        lo = min(y for _, y in G['sa.h']['end']); g = G['ta_ra.j']; ft = [a[1] for p in g['p'][:-1] for a, b in lines(p) if abs(a[1]-b[1]) < .3 and abs(a[0]-b[0]) > 9 and abs(a[1]-lo) < 14 and a[0] < 200]
        if ft:
            mv = lambda q: (q[0], lo) if abs(q[1]-ft[0]) < .4 and q[0] < 200 else q; out = []
            for p in g['p']: z = Path(); z.hole = p.hole; z.p = [(c[0], *map(mv, c[1:])) for c in p.p]; out.append(z)
            G['ta_ra.j'] = dict(g, p=out)
        else: print('no foot found on ta_ra.j')
def joins(G, T, wt, full, halves):
    """every half letter with an arm and every letter: the arm ends inside the stroke of the letter, both corners covered, never through to its other side, and the rest of the two keeps its distance.
    Gives {(half, letter): units}, and sets the width and the headline of the half letters, so that the headline never breaks"""
    V = STEMS[T][wt]; SQ = (48 if T else 45); H = 14*SQ; u = SQ*WIDE.get(wt, 1); st = 3; Y = np.arange(-60, H, st)+.37; low = Y < H-SQ*1.6; U = {}
    def runs(n, right, cap=0):
        """on every row: the right end of the ink, or the left end and how thick the first stroke is"""
        x = [[] for _ in Y]; hole = [[] for _ in Y]
        for p in G[n]['p'][:-1 if cap else None]:
            c = [[] for _ in Y]
            for (x0, y0), (x1, y1) in lines(p):
                if y0 == y1: continue
                a, b = sorted((y0, y1)); i, j = np.searchsorted(Y, a), np.searchsorted(Y, b)
                for k, v in zip(range(i, j), x0+(Y[i:j]-y0)*(x1-x0)/(y1-y0)): c[k].append(v)
            for k, v in enumerate(c): v.sort(); (hole if p.hole else x)[k] += list(zip(v[::2], v[1::2]))
        if right: return np.array([max((b for a, b in r), default=-9e3) for r in x])
        L, D = np.full(len(Y), 9e3), np.zeros(len(Y))
        for k, r in enumerate(x):
            if not r: continue
            r.sort(); a, b = r[0]
            for c, d in r[1:]:
                if c <= b+1: b = max(b, d)
            for c, d in hole[k]:
                if a < c < b: b = c
            L[k], D[k] = a, b-a
        return L, D
    near = lambda o: np.max([np.roll(o, k)-abs(k*st)*.45*u/SQ for k in range(-int(.6*SQ/st), int(.6*SQ/st)+1)], axis=0)                 # ink a little higher or lower counts too
    wide_ = lambda o: np.max([np.roll(o, k)-abs(k*st)*.45*u/SQ for k in range(-int(1.3*SQ/st), int(1.3*SQ/st)+1)], axis=0)
    S = {b: runs(b, 0) for b in full+halves}; J, top = {}, Y > H-SQ*1.1; loop = lambda b: float(S[b][0][top].min()); is_open = lambda b: b.split('_')[0].split('.')[0] in OPEN; m = max(5, .12*V)+5*bool(SLOPE)
    segs = {}; cache = {}
    def first(b, y, bar=False):
        """the first stroke of a letter met at one height: where it starts and where it ends"""
        k = (b, round(y, 1))
        if k in cache: return cache[k]
        if b not in segs: segs[b] = [(p.hole, [(q, r) for q, r in lines(p) if q[1] != r[1]]) for p in (G[b]['p'] if b.endswith('.h') and not G[b].get('headline') else G[b]['p'][:-1])]
        on, off = [], []
        for h_, es in segs[b]:
            x = sorted(q[0]+(y-q[1])*(r[0]-q[0])/(r[1]-q[1]) for q, r in es if min(q[1], r[1]) <= y < max(q[1], r[1])); (off if h_ else on).extend(zip(x[::2], x[1::2]))
        if not on: cache[k] = (9e3, 9e3); return cache[k]
        on.sort(); s_, e_ = on[0]
        for q, r in on[1:]:
            if q <= e_+1: e_ = max(e_, r)
        for q, r in off:
            if s_ < q < e_: e_ = q
        cache[k] = (s_, e_); return s_, e_
    COUNT = defaultdict(float)
    for a, b, n in PAIRS: COUNT[a, b] += n
    for h in halves:
        by = defaultdict(list)
        for b in S: by[form(G, h, b)].append(b)
        for a, some in by.items():
            short_ = all(is_open(b) for b in some)
            if not G.get(a, {}).get('end') or not some: continue
            level_ = abs(G[a]['end'][0][0]-G[a]['end'][1][0]) < .01; ja_ = a.endswith('.j.h')
            def fit(stretch=0):
                R = runs(a, 1, G[a]['headline']); (x0, y0), (x1, y1) = G[a]['end']; w = max(x0, x1); t = np.r_[.8/abs(y1-y0), .2, .35, .5, .65, .8, 1-.8/abs(y1-y0)] if level_ else np.linspace(.04, .96, 9); ex, ey = x0+(x1-x0)*t, y0+(y1-y0)*t
                if ja_: ey = np.clip(ey, ROW['now']['j']-ROW['now']['h']*.42, ROW['now']['j']+ROW['now']['h']*.42)
                rows = low & (Y < 11.2*SQ) if ja_ else low | short_; Rn = near(np.where(R < min(x0, x1)-stretch-.55*u-m, R, -9e3)); up = float(np.where(top, R, -9e3).max()) if not G[a]['headline'] else -9e3; out = {}
                for b in some:
                    L, D = S[b]; A, B = map(np.array, zip(*(first(b, float(y)) for y in ey)))
                    if ja_: bar_ = abs(Y-ROW['now']['j']) < ROW['now']['h']*.45; L = np.where(bar_, L[bar_].min(), L); A = np.full(len(A), A.min())
                    hi = float((ex-A).min())-(1.5 if level_ and a in SET and b.split('_')[0].split('.')[0] == SET[a] else m+(.1*abs(y1-y0) if level_ else 0)+4*ja_)-w; lo = float((ex-B).max())+m*.6-w
                    free = max(float((Rn-L)[rows].max())+.55*u-w, up+.62*u-w if not is_open(b) else -9e3); out[b] = (hi, lo, free, L, A, B, ex)
                return out, R, w, (x0, y0, x1, y1)
            F_, R, w, E4 = fit()
            if level_:                                                    # an arm that would stop short of the letters it meets in Hindi is drawn longer, but never for a pair that stands apart anyway
                need = sorted(((f[2]-f[0]-.12*u, COUNT[h.replace('_n', ''), b]) for b, f in F_.items() if f[2]-f[0] > .12*u), reverse=True); all_ = sum(COUNT[h.replace('_n', ''), b] for b in some) or 1; must = max([F_[b][2]-F_[b][0]+2 for b in some if a in SET and b.split('_')[0].split('.')[0] == SET[a] and (h, b) not in APART], default=0); seen = 0; ext = 0
                for n_, c_ in need:
                    seen += c_
                    if seen > .02*all_: ext = n_; break
                ext = max(0, must, min(ext, .9*u))
                if ext > .5:
                    g = G[a]; mv = lambda q: (q[0]+ext, q[1]) if abs(q[0]-w) < .05 else q; out = []
                    for p in g['p']: z = Path(); z.hole = p.hole; z.p = [(c[0], *map(mv, c[1:])) for c in p.p]; out.append(z)
                    G[a] = dict(g, p=out, end=[mv(q) for q in g['end']]); F_, R, w, E4 = fit(ext)
            base = {}; x0, y0, x1, y1 = E4
            for b, (hi, lo, free, L, A, B, ex) in F_.items():
                if not level_ and b.split('_')[0].split('.')[0] in TIP:        # the upper edge of the arm runs through the corner of the next letter: its tip does not look out
                    bb = b.split('_')[0].split('.')[0]; yc = ROW['now']['y' if bb in ('ya', 'tha') else 'n']+ROW['now']['h']*G[b].get('c', 1)/2-.8; xs = [q[0]+(yc-q[1])*(r[0]-q[0])/(r[1]-q[1]) for q, r in lines(G[a]['p'][-2 if G[a]['headline'] else -1]) if (q[1] > yc) != (r[1] > yc)]
                    if xs: kt = max(xs)-first(b, yc)[0]-2.-w; hi = min(hi, kt)
                k = hi if lo <= hi else (lo+hi)/2; k = max(k, free-(min(.34*u, free-hi+3) if 0 < free-hi < .4*u and lo <= hi else 0))          # rather a little closer than a hair of white at the end of the arm
                if ja_ and not level_: q = [z for l in lines(G[b]['p'][0]) for z in l]; x_ = min(z[0] for z in q)+V*1.04+4; t_ = max(z[1] for z in q if z[0] < x_); k = max(x0, x1)+1.5-max(z[0] for z in q if z[0] < x_ and z[1] > t_-.6)-w          # the arch runs into the inner corner of the left end of ja, so no step is left between them
                if (h, b) in APART: k = max(free, float((wide_(R)-L)[low].max())+.75*u-w)          # these two stand apart, with clear air between them
                base[b] = k
            if not short_:                                                                            # the headline runs on to where the furthest letter begins
                add = max(base.values()); G[a]['w'] = w+round(add); end = w+add+5
            else: add = 0; G[a]['w'] = round(w); end = min(w+k+loop(b) for b, k in base.items())-.62*u
            for b, k in base.items():
                J[a, b] = round((w+k-G[a]['w'])/3)*3
                if b.endswith('.h'): J.update({(a, b[:-2]+x): J[a, b] for x in ('.s.h', '.o.h', '.n.h', '.y.h', '.j.h') if b[:-2]+x in G})
            if G[a]['headline']: c = G[a]['p'][-1].p; q = [z[-1] for z in c]; G[a]['p'] = G[a]['p'][:-1]+[poly(q[0][0], q[0][1], end, q[0][1], end, q[2][1], q[0][0], q[2][1])]
    return J
def kern_feature(P, tag='kern', name='K'):
    """letters that kern alike share a class, on the left and on the right"""
    rows, cols = defaultdict(dict), defaultdict(dict)
    for (a, b), v in P.items(): rows[a][b] = v; cols[b][a] = v
    L, R = defaultdict(list), defaultdict(list)
    for a, r in rows.items(): L[tuple(sorted(r.items()))].append(a)
    for b, c in cols.items(): R[tuple(sorted(c.items()))].append(b)
    L, R = list(L.values()), list(R.values()); f = ''.join(f'@{name}L{i} = [{" ".join(c)}];\n' for i, c in enumerate(L))+''.join(f'@{name}R{i} = [{" ".join(c)}];\n' for i, c in enumerate(R))
    f += f'feature {tag} {{\n  lookupflag IgnoreMarks;\n'+''.join(f'  pos @{name}L{i} @{name}R{j} {P[a[0], b[0]]};\n' for i, a in enumerate(L) for j, b in enumerate(R) if (a[0], b[0]) in P)+f'}} {tag};\n'; return f, len(L), len(R)
def compose(T, wt=400):
    """every letter of the font for one cut and weight, before the i sign gets its widths: the letters, their codes, the full and half letters, the arch each needs, how far a half letter stands from the next"""
    G = letters(T, wt); G.update({n: dict(G[n], bot=(G[n]['bot'][0], G[n]['bot'][1]-k)) for n, k in (('ha_ya', 10), ('tta_va', 4), ('cha_va', 4)) if G.get(n, {}).get('bot')})          # here the sign hangs a little lower, or a white speck stays between its arch and the letter
    LG = latin((wt-100)/300 if wt < 400 else 1+(wt-400)/500, T); cm = {v: k for k, v in U.items()}; SQ = 48 if T else 45
    for n, (u, m) in VOWEL.items(): A, B = G['a'], G[m]; G[n] = dict(p=A['p']+shift(B['p'], A['w']), w=A['w']+B['w'], top=A['w']+B['top']); cm[u] = n
    for n, (u, b, m) in OVER.items(): A = G[b]; G[n] = dict(A, p=A['p']+shift(G[m]['p'], A['top'])); cm[u] = n
    d = bounds(G['nukta']['p']); half = (d[2]-d[0])/2; mid = (d[1]+d[3])/2
    for n, u in NUKTA.items():                                        # the dot hangs under the body of the letter, to the left of its upright
        for m in (n, n+'.h', n+'.s.h', n+'.o.h', n+'.n.h', n+'.y.h', n+'.j.h', n+'_ra'):
            if m not in G: continue
            g = G[m]; F = G[n]; x, y_ = (F['bot'][0], None) if n in ('dda', 'ddha', 'lla') else belly(F, n, d[3]-mid, .62*SQ); x = bounds(g['p'][-1:])[0]-half-.5*SQ if m == n+'_ra' and n in ROOF else x; lo = min(floor_at(g['p'], x-half*.8, x+half*.8), 2.2*SQ if m != n+'_ra' or n not in ROOF else .9*SQ)          # beside a stroke of ra the dot stands to its left, beside a roof too
            if m == n+'_ra' and n in RAKAR:                                # the lower right side of the dot runs along the stroke of ra, always at the same distance
                fx = WIDE.get(wt, 1); sl = g['p'][-1] if n == 'kha' else g['p'][len(F['p'])]; E_ = min(z[-1][0]*fx-z[-1][1] for z in sl.p); x0 = x; r_ = d[3]-mid
                for _ in range(4): lo = min(floor_at(F['p'], x-half*.8, x+half*.8), 1.6*SQ); x = min(x0, (E_-.62*SQ*2**.5-r_+lo-.62*SQ-r_)/fx)
            dot = shift(G['nukta']['p'], x-(d[0]+d[2])/2, (lo-.62*SQ-(d[3]-mid) if y_ is None else y_)-mid); k = -1 if g.get('headline') else len(g['p']); v = m.replace(n, n+'_n', 1); G[v] = dict(g, p=g['p'][:k]+dot+g['p'][k:]); cm.update({u: v} if m == n else {})
    for n in DOTS:                                                    # a sign under the letter takes the middle: the dot moves out to its left
        g = G[n]; X, Y0 = g['bot'] or (g['top'], 0); Y0 = min(Y0, 1.2*SQ); r_ = (d[3]-d[1])/2; w_ = half+(.42 if n in ('dda', 'ddha') else .52)*SQ*WIDE.get(wt, 1); k = 1.2 if n in ('dda', 'ddha') else 1.6
        if n in ('dda', 'ddha'):                                      # rra and rha: the dot stays in the middle, a little smaller, and the sign hangs below the dot
            d2 = bounds(G['nukta.d']['p']); r2 = (d2[3]-d2[1])/2; y = floor_at(g['p'], X-r2*.6, X+r2*.6)-.64*SQ-r2
            G[n+'_n.l'] = dict(g, p=g['p']+shift(G['nukta.d']['p'], X-(d2[0]+d2[2])/2, y-(d2[1]+d2[3])/2), bot=(X, y-r2-(.62+max(0, wt-400)/500*.1)*SQ)); continue
        for v, ms in (('.l', ('uuMatra', 'riMatra')), ('.m', ('uMatra',))):
            for x in np.arange(X-half if k == 1.2 else belly(g, n, r_, .62*SQ)[0], X-11*SQ, -4):
                y = min(floor_at(g['p'], x-half*.8, x+half*.8), k*SQ)-(.45 if k == 1.2 else .62)*SQ-r_
                if all(left_at(G[m]['p'], y-Y0-r_*1.2, y-Y0+r_*1.2)+X > x+w_+(v == '.m')*(.12+max(0, wt-400)/500*.22)*SQ for m in ms): break
            G[n+'_n'+v] = dict(g, p=g['p']+shift(G['nukta']['p'], x-(d[0]+d[2])/2, y-mid))
    del G['nukta.d']
    full = [n for n in G if G[n].get('top') is not None and (n.split('_')[0] in CONS) and not n.endswith('.h')]; halves = [n for n in G if n.endswith('.h') and n.count('.') == 1]
    im = G['iMatra.0']; ls = im['p'][0].p[0][1][0]                         # where the stem of the i sign starts
    level(G); J = joins(G, T, wt, full, halves); arms.apply(G, J, T, wt)
    space.apply(G, J, T, wt, VOWEL, OVER); im = G['iMatra.0']; ls = im['p'][0].p[0][1][0]; lens = {n: round((im['w']-ls+G[n]['top'])/10)*10 for n in full}          # the room of the letters comes last: every join stays as it was
    def to(a, b):
        """where the letter b begins after the half letter a, in the form that a takes before it"""
        a = form(G, a, b); return G[a]['w']+J.get((a, b), 0)
    two = {(a, b): round((im['w']-ls+to(a, b)+G[b]['top'])/20)*20 for a in halves for b in full}             # over a half letter and a whole one: the arch follows the kerning between them
    for k in [k for k in G if k.startswith('iMatra.')]: del G[k]
    short = round(2.3*SQ/20)*20+(20 if wt <= 500 else 40)                                          # the arch stops this much earlier when the hook of ra follows it
    hl = bounds([G['aaMatra']['p'][-1]]); i = (0 if T else 9)+round(wt/100)-1               # pieces of headline that go in where two syllables would run into each other (data/room.json)
    for k, z in enumerate(ROOM): v = z['width'][i]; G[f'line.{k}'] = dict(p=[Path(-5, hl[1], v+5, hl[1], v+5, hl[3], -5, hl[3])], w=v, top=None)
    G['comma'] = dict(p=LG['comma']['p'], w=LG['comma']['w'], top=None); cm.update({32: 'space', 0xA0: 'space', 0x2C: 'comma', 0x25CC: 'space', 0x200D: 'zwj', 0x200C: 'zwj'})
    return G, cm, full, halves, lens, two, short, SQ, J


def features(G, order, full, halves, F, HW, arch, short, usual, top, low, kern):
    """the joining rules, the places of the signs and the kerning. F: arch -> full letters, HW: half letter -> arch -> full letters, arch and short: the i sign for an arch
    and for the one before a hook of ra, usual: the arch the plain i sign has, top and low: the anchors of a letter as text"""
    base = [n for n in G if G[n].get('top') is not None]; sub = lambda a, b: f'  sub {a} by {b};\n'; feat = lambda t, b: f'feature {t} {{\n{b}}} {t};\n' if b else ''
    f = 'languagesystem DFLT dflt; languagesystem dev2 dflt; languagesystem deva dflt;\n'
    f += ''.join(f'markClass {n} <anchor 0 0> @T;\n' for n in ABOVE if n != 'reph.ii')+'markClass reph.ii <anchor 0 0> @R;\n'+''.join(f'markClass {n} <anchor 0 0> @B;\n' for n in BELOW)
    f += feat('nukt', ''.join(sub(f'{n} nukta', n+'_n') for n in NUKTA))
    f += feat('akhn', ''.join(sub(CJCT[c].replace(' ', ' halant '), c) for c in ('ka_ssa', 'ja_nya', 'na_na', 'ca_ca')))+feat('rphf', sub('ra halant', 'reph'))
    f += feat('rkrf', ''.join(sub(f'{n[:-3]} halant ra', n) for n in G if n.endswith('_ra')))
    f += feat('half', ''.join(sub(f'{EYELASH.get(n, n[:-2])} halant', n) for n in halves)+sub('ra halant', 'rra.h'))          # ra and halant are still there only where a joiner has kept the hook of ra away: then ra is the short wave of Marathi
    f += feat('cjct', ''.join(sub(v.replace(' ', ' halant '), c) for c, v in CJCT.items() if c not in ('ka_ssa', 'ja_nya', 'na_na', 'ca_ca') and not c.endswith('_ra')))
    k = lambda d, v: '['+' '.join(d[v])+']'
    plain = lambda: ''.join(f"  sub iMatra' {a} {k(HW[a], v)} by {arch(v)};\n" for a in HW for v in sorted(HW[a]))+''.join(f"  sub iMatra' {k(F, v)} by {arch(v)};\n" for v in sorted(F) if v != usual)
    f += feat('pres', plain()+short)          # first the arch, then any arch gives way to its own shorter form
    f += '@ISIGN = ['+' '.join(n for n in G if n.split('.')[0] == 'iMatra')+'];\n@FULL = ['+' '.join(full)+'];\n@HALF = ['+' '.join(halves)+'];\n'          # the dot stands clear of the end of the arch
    f += feat('abvs', "  sub [eMatra aiMatra oMatra auMatra o au ai] reph' by reph.m;\n  sub iiMatra reph' [anusvara candrabindu] by reph.m;\n  sub iiMatra reph' by reph.ii;\n  ignore sub [candra eCandra aCandra oCandra aCandraO] reph' [anusvara candrabindu];\n  sub reph' [anusvara candrabindu] by reph.k;\n  sub @ISIGN @FULL reph' by reph.i;\n  sub @ISIGN @HALF @FULL reph' by reph.i;\n  sub [aiMatra auMatra au] anusvara' by anusvara.a;\n  sub [eMatra oMatra o ai] anusvara' by anusvara.m;\n  sub reph.m anusvara' by anusvara.r;\n  sub reph.k anusvara' by anusvara.k;\n  sub ii anusvara' by anusvara.i;\n  sub [reph.ii iiMatra] anusvara' by anusvara.e;\n  sub @ISIGN @HALF @FULL anusvara' by anusvara.e;\n  sub @ISIGN @FULL anusvara' by anusvara.e;\n  sub [candra eCandra aCandra oCandra aCandraO] reph anusvara' by anusvara.c;\n  sub [candra eCandra aCandra oCandra aCandraO] reph candrabindu' by candrabindu.c;\n  sub reph.m candrabindu' by candrabindu.q;\n  sub reph.k candrabindu' by candrabindu.k;\n  sub [ii reph reph.i] candrabindu' by candrabindu.r;\n  sub [eMatra aiMatra oMatra auMatra o au ai iiMatra reph.ii] candrabindu' by candrabindu.e;\n  sub @ISIGN @HALF @FULL candrabindu' by candrabindu.e;\n  sub @ISIGN @FULL candrabindu' by candrabindu.e;\n  sub [candra eCandra aCandra oCandra aCandraO] anusvara' by anusvara.c;\n  sub [candra eCandra aCandra oCandra aCandraO] candrabindu' by candrabindu.c;\n  lookup nest {\n  sub reph.m' anusvara.r by reph.n;\n  sub @ISIGN @FULL reph.k' anusvara.k by reph.n;\n  sub @ISIGN @HALF @FULL reph.k' anusvara.k by reph.n;\n  sub reph.k' anusvara.k by reph.p;\n  } nest;\n  lookup nested {\n  sub reph.n anusvara.k' by anusvara.r;\n  } nested;\n")
    rr = ' '.join(n for n in G if n.endswith('_ra') and n[:-3].replace('_n', '') in RAKAR+['jha'])          # after a stroke of ra that falls from the upright the two signs leave it room
    f += feat('blws', sub('ra uMatra', 'ra_u')+sub('ra uuMatra', 'ra_uu')+''.join(sub(f'{b} {m}Matra', f'{b}_{m}') for b in UNDER for m in ('u', 'uu', 'ri') if f'{b}_{m}' in G)+f"  sub [{rr}] uMatra' by uMatra.r;\n  sub [{rr}] uuMatra' by uuMatra.r;\n  sub [{rr}] riMatra' by riMatra.r;\n  sub [da da_da] halant' by halant.d;\n"+''.join(f"  sub [dda_n ddha_n{''.join(' '+n+'_ra' for n in ROOF if n+'_ra' in G)}] {x}' by {x}.d;\n" for x in ('uMatra', 'uuMatra', 'riMatra')))
    hs = lambda x: [n for n in G if n.endswith(x)]; own = lambda b: b in full or b in halves; by = defaultdict(list)
    for t, x in [z[:2] for z in FORMS]+[('short', '.s.h')]: f += f"lookup {t} {{\n"+''.join(sub(n.replace(x, '.h'), n) for n in hs(x))+f"}} {t};\n"
    f += f"lookup beside {{\n{sub('ta_ra', 'ta_ra.j')}{''.join(sub(n+'_n', n+'_n.l') for n in DOTS)}}} beside;\nlookup under {{\n{''.join(sub(n+'_n', n+'_n.m') for n in DOTS if n+'_n.m' in G)}}} under;\n"
    f2 = ''
    for t, x, D in FORMS:
        by = defaultdict(list)
        for n in hs(x): by[tuple(b for b in D[n[:-4].replace('_n', '')] if b in G and b != 'ta_ra.j')].append(n[:-4]+'.h')
        f2 += ''.join(f"  sub [{' '.join(v)}]' lookup {t} [{' '.join(b)}];\n" for b, v in by.items())
    f2 += f"  sub [{' '.join(n.replace('.s.h', '.h') for n in hs('.s.h'))}]' lookup short [{' '.join(n for n in G if own(n) and n.split('_')[0].split('.')[0] in OPEN)}];\n"
    f2 += f"  sub [{' '.join(n+x for n in TRA for x in ('.h', '.n.h') if n+x in G)}] ta_ra' lookup beside;\n  sub [{' '.join(n+'_n' for n in DOTS)}]' lookup beside [uuMatra riMatra rriMatra uuMatra.d riMatra.d uMatra.d];\n  sub [{' '.join(n+'_n' for n in DOTS if n+'_n.m' in G)}]' lookup under [uMatra];\n"
    f += feat('psts', f2)+arms.rules(G)
    if ROOM:
        isign = [n for n in G if n.split('.')[0] == 'iMatra']; b3 = ''; f += '@UP = ['+' '.join(ABOVE)+'];\n@SIGNS = ['+' '.join(ABOVE+BELOW)+'];\n'
        isn = lambda x: '@ISIGN' if x == ['iMatra'] else '['+' '.join(n for n in x if n in G)+']'
        for k, z in enumerate(ROOM): f += f"lookup room{k} {{\n{''.join(sub(n, f'{n} line.{k}') for n in sorted({n for p in z['places'] for n in p['sign']}))}}} room{k};\n"
        for _, k, p in sorted(((-len(p['then']), k, p) for k, z in enumerate(ROOM) for p in z['places']), key=lambda x: x[:2]):          # the longer rule first
            for x in ('', '@SIGNS', '@SIGNS @SIGNS') if any(p['before']) else ('',): b3 += f"  sub {isn(p['before']) if any(p['before']) else ''} {x} [{' '.join(p['sign'])}]' lookup room{k} {isn(p['next'])} {' '.join(p['then'])};\n"
        f += feat('calt', b3)
    f += feat('abvm', ''.join(f'  pos base {n} <anchor {top(n)} 0> mark @T;\n' for n in base)+f'  pos base iiMatra <anchor {top("iiMatra")} 0> mark @R;\n')
    f += feat('blwm', ''.join('  pos base {} <anchor {} {}> mark @B;\n'.format(n, *low(n)) for n in base))
    f += kern
    f += 'table GDEF { GlyphClassDef ['+' '.join(n for n in order if n not in ABOVE+BELOW)+'], , ['+' '.join(ABOVE+BELOW)+'], ; } GDEF;\n'
    return f
