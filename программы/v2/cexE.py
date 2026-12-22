# Conjecture E of article v3 is false: any four heights h1>h2>h3>h4 form a relief built in 3 stretches
# (rows of lengths 1,2,3,6), but E({h1..h4}) can be 4.
import sys, random, time
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch,heights
exec(open('emeasure.py').read())
def stair(h):
    s=do_stretch({(0,0)},set(),{(0,0)},1,1,h[0]); r=lambda y:(6 if y<h[3] else 3 if y<h[2] else 2 if y<h[1] else 1)
    s=do_stretch(*s,{(0,y) for y in range(h[0]) if r(y) in(2,6)},0,1,2); mid=heights(s[0])
    s=do_stretch(*s,{(x,y) for x,y in s[0] if r(y) in(3,6)},0,1,3); return mid,heights(s[0])
random.seed(1); t0=time.time(); n=0; N=16
while time.time()-t0<400:
    if n and n%12==0: N+=4
    h=sorted(random.sample(range(2,N),4),reverse=True); n+=1; e=E(h,3)
    if e is None: print('НАЙДЕНО',h,'E > 3; цепочка из 3 действий даёт',stair(h),flush=True); break
print('проверено',n,'N =',N)
