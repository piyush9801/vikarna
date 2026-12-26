"""Kerning set by eye on top of what build_ufo.py works out: groups of pairs that looked looser or tighter than their neighbours.
(first letters, second letters, (reading Thin to Bold, reading Black), (headline Thin to Bold, headline Black)). Minus: closer. A whole class moves together, accents included."""
ROUND = 'o e a c d q g s'; STEM = 'n m h i u'; TALL = 'I H M N U'
TOUCH = [
    # a round letter goes in under the arms
    ('Y', ROUND, (-10, -34), (-26, -40)), ('Y', 'n m r p u', (0, -10), (-14, -14)), ('T', ROUND, (0, -14), (-14, -10)), ('F', ROUND, (0, 0), (-8, -8)),
    ('r', 'v w y', (0, -8), (-10, -6)), ('r', 't', (0, -8), (-10, -6)),
    # crossbars and hyphens at one height would read as one line
    (STEM, 'f', (6, 12), (14, 14)), (TALL, 'f', (6, 10), (14, 12)), (STEM, 't', (0, 6), (8, 8)), (TALL, 't', (0, 6), (10, 8)), ('f', ROUND, (4, 6), (8, 6)), ('t', ROUND, (0, 4), (8, 0)),
    ('hyphen endash', 't f', (4, 12), (12, 14)), ('t f', 'hyphen endash', (0, 10), (10, 14)), ('hyphen endash', 'A', (0, 10), (0, 14)), ('A', 'hyphen endash', (0, 10), (0, 14)),
    ('A', 'v w y t', (0, 8), (0, 12)),
    # figures: only where a hole shows. Tabular figures are never kerned with each other
    ('seven', 'two', (-34, -44), (-44, -56)), ('seven', 'four six', (-6, -6), (-14, -14)), ('nine', 'four six', (-12, -12), (-22, -22)), ('nine', 'two', (-8, -18), (-14, -24)), ('zero two three five six eight', 'two', (0, -14), (-8, -20)),
]
# room that belongs to a sign for good: (left, right), Thin to Bold and Black. Index 0 is the headline cut, 1 the reading cut
SIGNS_ = {n: v for ns, v in ((('parenleft', 'bracketleft', 'braceleft'), 'r'), (('parenright', 'bracketright', 'braceright'), 'l')) for n in ns}
def room_of(T):
    b, q, h = (((27, 26), (8, 12), (0, 8)), ((12, 20), (4, 10), (0, 8)))[T]; out = {}
    for n, z in SIGNS_.items(): out[n] = tuple((v, 0) if z == 'l' else (0, v) for v in b)
    for n in ('question', 'exclam'): out[n] = tuple((v, 0) for v in q)
    for n in ('hyphen', 'endash'): out[n] = tuple((v, v) for v in h)
    out['questiondown'] = ((0, 25), (0, 16)) if T == 0 else ((0, 5), (0, 4)); return out
