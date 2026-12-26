"""The room between a Hindi word and the Latin signs beside it: signs.py FONT.ttf OUT.fea, for example signs.py '../../../fonts/variable/Vikarna[opsz,wght].ttf' ../signs.fea
The two alphabets were spaced apart from each other, so a bracket could run into the dot of (में) or the ring of (दू). For every way a Hindi word can end or begin, and every sign,
the finished font is measured in all 18 drawn weights and half way between them; where the ink comes nearer than it should, the sign moves away by what is missing.
Needed after a letter has changed its shape: build the font, run this for the upright and the italic, and build again"""
import sys, os, math, numpy as np; from collections import defaultdict; from multiprocessing import Pool; import uharfbuzz as hb, pyclipper as pc
from fontTools.pens.basePen import BasePen
Q, K = 64, 2          # places are kept to a 64th of a unit; the font has 2000 units, the distances here are in 1000ths of the size
class Flat(BasePen):
    """an outline as points"""
    def __init__(s): super().__init__(None); s.out = []
    def _moveTo(s, p): s.out.append([p])
    def _lineTo(s, p): s.out[-1].append(p)
    def _curveToOne(s, a, b, c):
        z = s.out[-1][-1]; s.out[-1] += [tuple((1-t)**3*z[i]+3*(1-t)**2*t*a[i]+3*(1-t)*t*t*b[i]+t**3*c[i] for i in (0, 1)) for t in [k/20 for k in range(1, 21)]]
    def _closePath(s): pass
def ink(font, gid):
    """a glyph as one flat shape"""
    p = Flat(); font.draw_glyph_with_pen(gid, p); c = pc.Pyclipper(); z = [[(round(x*Q/K), round(y*Q/K)) for x, y in o] for o in p.out if len(o) > 2]; z = [o for o in z if pc.Area(o)]
    if not z: return []
    c.AddPaths(z, pc.PT_SUBJECT, True); return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
def open_(path, at): f = hb.Font(hb.Face(hb.Blob.from_file_path(path))); f.set_variations(at); return f
def shape(f, w):
    """what the font makes of a word: glyph, width, place"""
    b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(f, b, {}); return [(f.glyph_to_string(i.codepoint), p.x_advance/K, p.x_offset/K, p.y_offset/K) for i, p in zip(b.glyph_infos, b.glyph_positions)]
AFTER, BEFORE = ')]}?!:;.,…/-–—%*"\'”’»', '([{"\'“‘«/-–—₹#*'
C = [(T, w) for T in (1, 0) for w in range(100, 1000, 100)]; STEP = 4; LOW, ROWS = -480, 400; FAR = 1e6
ROOM = {1: ((100, 58), (400, 52), (900, 44)), 0: ((100, 48), (400, 42), (900, 36))}          # the distance ink to ink that is kept, in units
EXTRA = {'!': 40, '?': 24}          # these stand upright or end a sentence: a little more air, as after an n in the Latin
LETTERS = 'क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह ळ क़ ख़ ग़ ज़ ड़ ढ़ फ़ य़ क्ष त्र ज्ञ श्र क्त त्त द्द द्ध द्व द्य द्म द्भ ट्ट ट्ठ ड्ड ड्ढ ष्ट ष्ठ ह्म ह्य ह्न ह्र ह्व प्र क्र ग्र द्र ट्र ड्र'.split()
ALONE = 'अ आ इ ई उ ऊ ऋ ए ऐ ओ औ ऑ ॐ ० १ २ ३ ४ ५ ६ ७ ८ ९ अं अँ इं ईं उं ऊँ ऊं एँ एं ऐं ओं औं आँ आं'.split()
SIGNS = ['']+'ं ँ े ें ै ैं ॅ ु ू ृ ् ुं ूं ुँ ूँ ि िं ः'.split(); TALL = 'ा ां ाँ ी ीं ो ों ौ ौं ॉ ॉं'.split()
RAS = [c+'्र' for c in 'क ख ग घ च छ ज झ ट ठ ड ढ ण त थ द ध न प फ ब भ म य ल व श ष स ह क़ ख़ ग़ ज़ ड़ ढ़ फ़'.split()]          # a stroke of ra moves the sign under the letter
ENDS = ALONE+['स्त्र'+s for s in ['']+'ु ू ृ ं ें'.split()]+[r+s for r in RAS for s in ['', 'ि']+'ु ू ृ ुं ूं ुँ ूँ े ें ं'.split()]+[l+s for l in LETTERS for s in SIGNS]+['क'+s for s in TALL]+['र्'+l+s for l in 'क ख ग घ च छ ज झ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह क़ ख़ ग़ ज़ फ़'.split() for s in ('', 'े', 'ें', 'ै', 'ं', 'ि', 'ु', 'ू')]+['र्क'+s for s in TALL]
OVER = [l+s for l in LETTERS+RAS for s in 'ेै']          # a sign that leans out to the left over a narrow letter: (टै
STARTS = ALONE[:23]+['ऍ', 'रु', 'रू']+[a+'्'+b for a in 'क ख ग घ च ज झ ञ ण त थ ध न प फ ब भ म य ल व श ष स क़ ख़ ग़ ज़ फ़ क्ष'.split() for b in 'त न य स श म ड ज र'.split()]+LETTERS+RAS+[l+'ि' for l in LETTERS]
ENDS += [r_+l+s for r_, L_ in (('र्', 'क ख ग घ च छ ज झ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह क़ ख़ ग़ ज़ फ़'.split()), ('', RAS+'च्च न्न ल्ल त्न प्त क्क'.split())) for l in L_ for s in ('िं', 'िँ')]+[l+s for l in 'च्च न्न ल्ल त्न प्त क्क'.split() for s in SIGNS]+[l+s for l in ('ड़', 'ढ़') for s in 'ृ ुँ ूँ ूं ुं'.split()]
STARTS += 'दु दू दृ द्रु द्रू द्दु द्दू द्धु द्धू हु हू हृ रुँ रूँ च्च न्न ड़ु ड़ू'.split()
HALF_, WHOLE_ = 'क ख ग घ च ज झ ञ ण त थ ध न प फ ब भ म य ल व श ष स क़ ख़ ग़ ज़ फ़ क्ष त्र ज्ञ श्र'.split(), 'क ख ग घ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह ळ क्ष त्र ज्ञ श्र'.split()
def halves(f):
    """every form a half letter takes at the beginning of a word, one word for each"""
    d = {}
    for a in HALF_:
        for b in WHOLE_: x = a+'्'+b; d.setdefault(shape(f, x)[0][0], x)
    return list(d.values())
def room(T, w): p = ROOM[T]; return float(np.interp(w, [a for a, _ in p], [b for _, b in p]))
def edge(cs, side):
    """how far the ink reaches in every row of 4 units: side 1 to the right, -1 to the left"""
    r = np.full(ROWS, -FAR); cs = [np.array(c, float)/Q for c in cs if len(c)]
    if not cs: return r
    a, b = np.concatenate(cs), np.concatenate([np.roll(c, -1, 0) for c in cs]); n = (np.abs(b[:, 1]-a[:, 1])/2).astype(int)+1; i = np.repeat(np.arange(len(a)), n+1); t = (np.arange(len(i))-np.repeat(np.cumsum(n+1)-n-1, n+1))/n[i]
    p = a[i]+(b[i]-a[i])*t[:, None]; np.maximum.at(r, np.clip(((p[:, 1]-LOW)/STEP).astype(int), 0, ROWS-1), side*p[:, 0]); return r
def grown(r, t):
    """the edge with a rim of t units around it"""
    n = int(t//STEP); o = np.full(ROWS, -FAR)
    for d in range(-n, n+1): z = np.roll(r, d)+math.sqrt(t*t-(d*STEP)**2); (z.__setitem__(slice(0, d), -FAR) if d > 0 else z.__setitem__(slice(ROWS+d, ROWS), -FAR) if d < 0 else None); o = np.maximum(o, z)
    return o
MID = [(.45, w) for w in range(100, 1000, 100)]+[(T, w+50) for T in (0, 1) for w in range(100, 900, 100)]          # half way between two drawings: .45 is size 30
def setting(a):
    font, T, w = a; f = open_(font, {'wght': w, 'opsz': {1: 14, 0: 48}.get(T, 30)}); mem = {}; t = room(T, w) if T in (0, 1) else room(1, w)*(1-T)+room(0, w)*T
    def side(n, s):
        if (n, s) not in mem: mem[n, s] = edge(ink(f, f.glyph_from_string(n)), s)
        return mem[n, s]
    def word(x, s):
        """the outer edge of a word, measured from its end (s 1) or its beginning (s -1)"""
        z = shape(f, x); full = sum(q[1] for q in z); o = np.full(ROWS, -FAR); pen = 0
        for n, adv, dx, dy in z: r = np.roll(side(n, s), round(dy/STEP)); o = np.maximum(o, r+s*(pen+dx)-(full if s > 0 else 0)); pen += adv
        return z, o
    S1 = {c: shape(f, c)[0] for c in AFTER+BEFORE}; out = {}
    for x in ENDS:
        z, o = word(x, 1); g = grown(o, t); k = next(i for i in range(len(z)-1, -1, -1) if z[i][1] > 0); key = tuple(q[0] for q in z[k:]); lead = z[0][0] if k and z[0][0].startswith('iMatra') else ''
        for c in AFTER: v = float((g+side(S1[c][0], -1)).max())+EXTRA.get(c, 0); u = out.setdefault((1, key, S1[c][0]), {}); u[lead] = max(u.get(lead, -FAR), v)
    for x in STARTS+OVER+halves(f):
        z, o = word(x, -1); g = grown(o, t); n = tuple(q[0] for q in z[:1+(x in OVER)])
        for c in BEFORE: v = float((g+side(S1[c][0], 1)).max()-S1[c][1]); u = out.setdefault((0, n, S1[c][0]), {}); u[''] = max(u.get('', -FAR), v)
    return out
def measure(font):
    with Pool(int(os.environ.get('JOBS', 3))) as p: R = p.map(setting, [(font, T, w) for T, w in C+MID], 1)
    return {k: [r[k] for r in R] for k in R[0] if all(k in r for r in R)}
def filled(v):
    """the room in the 18 drawings, raised where half way between two of them too little would be left: a dot can pass the end of a quote there"""
    v, m = v[:18], v[18:]; at = {c: i for i, c in enumerate(C)}
    for (T, w), need in zip(MID, m):
        i, j, k = (at[1, w], at[0, w], T) if T == .45 else (at[T, w-50], at[T, w+50], .5); lack = need-(v[i]*(1-k)+v[j]*k)-14
        if lack > 0: v[i] += math.ceil(lack); v[j] += math.ceil(lack)
    return v
def groups(items, slack):
    """items that ask for nearly the same room, put together: nobody gets less than they need, or more than slack beyond it. items: {name: numbers}"""
    left = dict(items); out = []
    while left:
        ns = list(left); A = np.array([left[n] for n in ns], float); best = None
        for i in np.argsort(-A.sum(1))[:40]:
            order_ = np.argsort(np.abs(A-A[i]).max(1)); top, low, take = A[i].copy(), A[i].copy(), []
            for j in order_:
                a, b = np.maximum(top, A[j]), np.minimum(low, A[j])
                if (a-b).max() > slack: continue
                top, low = a, b; take.append(j)
            if best is None or len(take) > len(best[0]): best = take, top
        out.append(([ns[j] for j in best[0]], [int(v) for v in best[1]])); [left.pop(ns[j]) for j in best[0]]
    return out
SLACK = 14
def rules(M, every):
    """[(before, marks, signs, room in 18 weights)] for the end of words, [(signs, letters, room)] for the beginning"""
    V = {k: filled([max(0, math.ceil(max(x.values())-.5)) for x in v]) for k, v in M.items()}; ends, starts = [], []; tail = defaultdict(lambda: defaultdict(dict)); head = defaultdict(dict); over = defaultdict(lambda: defaultdict(dict)); more = []
    for (s, key, c), v in V.items():
        if s: tail[key[1:]][c][key[0]] = v
        elif len(key) == 1: head[c][key[0]] = v
        else: over[key[1]][c][key[0]] = [max(0, a-b) for a, b in zip(v, V[0, key[:1], c])]
    for marks, by in tail.items():
        letters = sorted(next(iter(by.values())))
        for cs, _ in groups({c: sum((by[c][l] for l in letters), []) for c in by}, SLACK):
            for ls, v in groups({l: np.max([by[c][l] for c in cs], axis=0).tolist() for l in letters}, SLACK):
                if max(v) >= 6: ends.append((ls, marks, cs, v))
    letters = sorted(next(iter(head.values())))
    for cs, _ in groups({c: sum((head[c][l] for l in letters), []) for c in head}, SLACK):
        for ls, v in groups({l: np.max([head[c][l] for c in cs], axis=0).tolist() for l in letters}, SLACK):
            if any(l.startswith('iMatra') for l in ls): ls = [l for l in ls if not l.startswith('iMatra')]+[n for n in every if n.startswith('iMatra')]
            if max(v) >= 6: starts.append((cs, ls, v))
    for mark, by in over.items():
        letters = sorted(next(iter(by.values())))
        for cs, _ in groups({c: sum((by[c][l] for l in letters), []) for c in by}, SLACK):
            for ls, v in groups({l: np.max([by[c][l] for c in cs], axis=0).tolist() for l in letters}, SLACK):
                if max(v) >= 6: more.append((cs, ls, mark, v))
    return ends, starts, more
def text(v): v = [x*K for x in v]; return str(v[0]) if len(set(v)) == 1 else '('+' '.join(f'wght={w},opsz={14 if T else 48}:{x}' for (T, w), x in zip(C, v))+')'
def main(font, out):
    M = measure(font); f = hb.Face(hb.Blob.from_file_path(font)); assert f.upem == 1000*K; every = [hb.Font(f).glyph_to_string(i) for i in range(f.glyph_count)]; ends, starts, more = rules(M, every)
    vals = {}; z = lambda v: vals.setdefault(tuple(v), f'room{len(vals)}'); c = lambda ns: '['+' '.join(sorted(ns))+']'
    body = [f"    pos {c(ls)} {' '.join(marks)} {c(cs)}' lookup {z(v)};" for ls, marks, cs, v in sorted(ends, key=lambda r: -len(r[1]))]; signs = c({s for r in ends for s in r[2]}); pairs = []
    for cs in dict.fromkeys(tuple(r[0]) for r in starts): pairs += ['    subtable;']*bool(pairs)+[f'    pos {c(cs)} {c(ls)} {text(v)};' for k, ls, v in starts if tuple(k) == cs]
    wide = {}; y = lambda v: wide.setdefault(tuple(v), f'wide{len(wide)}'); lean = [f"    pos {c(cs)}' lookup {y(v)} {c(ls)} {mark};" for cs, ls, mark, v in more]; front = c({s for r in more for s in r[0]})
    fea = '\n'.join([f'lookup {n} {{ pos {signs} <{text(v)} 0 {text(v)} 0>; }} {n};' for v, n in vals.items()]+[f'lookup {n} {{ pos {front} {text(v)}; }} {n};' for v, n in wide.items()]+['lookup after {']+body+['} after;', 'lookup before {']+pairs+['} before;', 'lookup lean {']+lean+['} lean;', 'feature dist { lookup after; lookup before; lookup lean; } dist;'])
    open(out, 'w').write('# room between a Hindi word and the Latin signs beside it, measured on the finished letters in all 18 drawings\n'+fea)
    print('rules: ends', len(ends), 'beginnings', len(starts), 'leaning', len(more), 'amounts', len(vals), 'largest', max(max(r[-1]) for r in ends+starts))
if __name__ == '__main__': main(*sys.argv[1:3])
