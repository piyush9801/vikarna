"""The hand: a letter is a few places where the pen turns, and the way it goes there. A soft line runs through them; the pen of kalam.py gives it weight.

A stroke is a row of places 'x,y way', in hundredths of the height of a Regular letter: the line is 0, the middle of the headline 95, the left edge of the pen stands at 6.
way: > < ^ v (level or upright: the place is the outermost point of a round) or @degrees; none: the line decides. '-' before a place: a straight line leads there. 'x,y/x,y': where the place moves to in Black."""
import math
WAY = {'>': 0., '^': 90., '<': 180., 'v': 270.}
def places(txt, t=0.):
    out = []
    for w in txt.split():
        if w[0] in '><^v@': out[-1][2] = WAY[w] if w in WAY else float(w[1:].split('/')[0])*(1-t)+float(w[1:].split('/')[-1])*t; continue
        line = w[0] == '-' and not (w[1:2] == '-'); a = [tuple(map(float, z.split(','))) for z in (w[1:] if line else w).split('/')]; b = a[-1]; a = a[0]; out.append([a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, None, line])
    return out
def soft(p):
    """curves through the places, each as round as its two ways allow (John Hobby, 1986)"""
    n = len(p); a = [None if q[2] is None else math.radians(q[2]) for q in p]; ch = [math.atan2(p[i+1][1]-p[i][1], p[i+1][0]-p[i][0]) for i in range(n-1)]; turn = lambda z: (z+math.pi)%(2*math.pi)-math.pi
    for i in range(1, n-1):
        if a[i] is None: d0, d1 = math.dist(p[i-1][:2], p[i][:2]), math.dist(p[i][:2], p[i+1][:2]); a[i] = ch[i-1]+turn(ch[i]-ch[i-1])*d0/(d0+d1)
    if a[0] is None: a[0] = ch[0]-turn(a[1]-ch[0]) if a[1] is not None else ch[0]
    if a[-1] is None: a[-1] = ch[-1]+turn(ch[-1]-a[-2])
    o = f'M {p[0][0]} {p[0][1]} '
    for i in range(n-1):
        (x0, y0), (x1, y1) = p[i][:2], p[i+1][:2]; d = math.dist((x0, y0), (x1, y1))
        if p[i+1][3]: o += f'L {x1} {y1} '; continue
        th, ph = turn(a[i]-ch[i]), turn(ch[i]-a[i+1]); s, u, c, w = math.sin(th), math.sin(ph), math.cos(th), math.cos(ph); al = 2**.5*(s-u/16)*(u-s/16)*(c-w); r = lambda c, w, al: min(1.6, (2+al)/(1+.5*(5**.5-1)*c+.5*(3-5**.5)*w))/3*d
        k, m = r(c, w, al), r(w, c, -al); o += f'C {x0+k*math.cos(a[i])} {y0+k*math.sin(a[i])} {x1-m*math.cos(a[i+1])} {y1-m*math.sin(a[i+1])} {x1} {y1} '
    return o
