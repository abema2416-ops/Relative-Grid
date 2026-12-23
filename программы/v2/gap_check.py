# Rows of lengths 2^0..2^n, ANY row multiplicities => any n+1 distinct heights, in 1+ceil(log2(n+1)) stretches.
import sys,random; sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch,heights
random.seed(3)
for n in (3,5,7,8):
  for _ in range(3):
    H=sorted(random.sample(range(1,26),n+1)); M=H[-1]          # row y has index = number of heights > y ... 
    idx=lambda y: sum(1 for h in H if h>y)-1                    # n at the bottom, 0 at the top
    s=do_stretch({(0,0)},set(),{(0,0)},1,1,M); st=1; k=0
    while (1<<k)<=n:
        s=do_stretch(*s,{(x,y) for x,y in s[0] if idx(y)>>k&1},0,1,2**(1<<k)); st+=1; k+=1
        assert s is not None
    assert set(heights(s[0]))==set(H); print('n+1 =',n+1,'высоты',H,'действий',st)
