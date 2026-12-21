# Key observation: stretching ALL cells at height >= a upward (every column's tail from level a) never breaks a seam,
# so for any relief O:  l(g(O)) <= l(O) + 1, where g(h) = a + f(h-a) for h > a.
# If some exact relief has R(g(H)) > l(O) + 1, the conjecture l >= R(H) is FALSE.
import sys
sys.path.insert(0,'.')
from colcheck_R import R
from grid import do_stretch
# 1) confirm admissibility in the faithful model on random reliefs with full glues
import random
def relief(h):
    C={(x,y) for x,hx in enumerate(h) for y in range(hx)}
    G=set()
    for (x,y) in C:
        for d in ((1,0),(0,1)):
            q=(x+d[0],y+d[1])
            if q in C: G.add(tuple(sorted(((x,y),q))))
    return C,G
bad=0
for _ in range(300):
    h=[random.randint(1,6) for _ in range(random.randint(1,4))]
    C,G=relief(h); a=random.randint(0,max(h)-1); f=random.randint(2,3)
    grp={p for p in C if p[1]>=a}
    if do_stretch(C,G,grp,1,1,f) is None: bad+=1
print('whole-tail stretch refused in faithful model:',bad,'of 300')
# 2) test the necessary condition on exact data
worst=[]
for fn in ('/home/claude/np/r36.txt','/home/claude/np/r45.txt'):
    for line in open(fn):
        hs,l=line.split(':'); h=tuple(map(int,hs.split())); l=int(l)
        for a in range(0,max(h)):
            for f in range(2,6):
                nh=tuple(a+f*(x-a) if x>a else x for x in h)
                r=R(tuple(sorted(set(nh))))
                if r>l+1: worst.append((h,l,a,f,nh,r))
print('violations of l(O)+1 >= R(g(H)):',len(worst)); [print(w) for w in worst[:10]]
