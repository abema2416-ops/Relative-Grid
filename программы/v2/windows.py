# d windows with 3 stretches + 1 glue, for every d
import sys; sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch
def euler_holes(C,g): # planar cell complex: holes = 1 - V + E - (full 2x2 glued blocks), one component
    q=sum(1 for x,y in C if {(x+1,y),(x,y+1),(x+1,y+1)}<=C)
    return 1-len(C)+len(g)-q
for d in (1,2,3,10,50):
    w=2*d+1
    s=do_stretch({(0,0)},set(),{(0,0)},1,1,3)
    s=do_stretch(*s,{(0,0),(0,2)},0,1,w)
    s=do_stretch(*s,{(x,0) for x in range(2,w,2)},1,1,2)
    C,g=s; allg={(p,q) for p in C for q in ((p[0]+1,p[1]),(p[0],p[1]+1)) if q in C}
    print('окон',d,'| до склейки дыр',euler_holes(C,g),'| после одной склейки',euler_holes(C,allg))
# d slits with 2 stretches + 1 unglue
for d in (1,2,3,10):
    w=2*d+1; s=do_stretch({(0,0)},set(),{(0,0)},0,1,w); s=do_stretch(*s,set(s[0]),1,1,2); C,g=s
    g=set(g)-{((x,0),(x,1)) for x in range(1,w,2)}
    q=sum(1 for x,y in C if all(e in g for e in (((x,y),(x+1,y)),((x,y+1),(x+1,y+1)),((x,y),(x,y+1)),((x+1,y),(x+1,y+1)))))
    print('щелей',d,'| по формуле дыр',1-len(C)+len(g)-q)
