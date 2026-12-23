"""python tools/check.py : every glyph, every weight: same structure, same width, open holes, side room"""
import sys, os; T=int(os.environ.get('CUT',0)); sys.path.insert(0,'sources'); sys.dont_write_bytecode=True
import pathops
from pen import *
from extras import build
import letters
B={W:build(W,T) for W in (0,.5,1,1.5,2)}
for bl,n_ in ((letters.WIDE,''),(letters.SIGNS,'signs'),(letters.MARKS,'marks')): letters.BLACK=bl; B|={(W,n_):build(W,T) for W in (1.25,1.5,2)}          # the wide Black, and the signs that keep their width in it
letters.BLACK=None; LIGHT=[W for W in B if not isinstance(W,tuple)]; N=list(B[1][0]); bad=0
def pth(qs):
    p=pathops.Path()
    for q in qs: draw(q,p.getPen())
    return p
def area(p): return abs(p.area) if p else 0
def op(a,b,o):
    r=pathops.Path(); pathops.op  # noqa
    return pathops.op(a,b,o)
def ops(ps,n,W):
    from fontTools.pens.recordingPen import RecordingPen
    out=[]
    for q in ps:
        r=RecordingPen(); draw(q,r); out.append(''.join(o[0][0] for o in r.value)); last=None
        for o,a in r.value:
            if o=='lineTo' and W==1 and last and abs(a[0][0]-last[0])+abs(a[0][1]-last[1])<1.5: print('SHORT LINE',n,[round(v) for v in a[0]])
            if a: last=a[-1]
    return out
for n in N:
    S={W:ops(B[W][0][n]['p'],n,W) for W in B}
    if len({tuple(v) for v in S.values()})>1: print('STRUCTURE',n,S); bad+=1
    if len({B[W][0][n]['w'] for W in LIGHT})>1: print('WIDTH',n); bad+=1
    for W in B:
        ps=B[W][0][n]['p']
        if not ps: continue
        pos=[q for q in ps if not q.hole]; hol=[q for q in ps if q.hole]
        if hol:
            u=pth(pos); u.simplify(fix_winding=True,keep_starting_points=False)
            out=op(pth(hol),u,pathops.PathOp.DIFFERENCE); a=area(out)
            if a>40: print('HOLE OUTSIDE SHAPE',n,W,round(a)); bad+=1
        b=bounds(ps); l,r=b[0],B[W][0][n]['w']-b[2]
        if W in (0,1,2) and (l<-2 or r<-2) and '--side' in sys.argv: print('side',n,W,round(l),round(r))
MK=set.intersection(*[set(B[W][1]) for W in B])
for n in MK:
    if len({tuple(''.join(c[0] for c in q.right().p) for q in B[W][1][n]) for W in B})>1: print('STRUCTURE mark',n); bad+=1
print('reading cut:' if T else 'headline cut:',len(N),'glyphs,',len(MK),'marks, problems:',bad)
