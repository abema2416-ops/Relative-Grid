import sys
sys.path.insert(0,'.')
from emeasure import E
from colcheck_R import R
from collections import Counter
cnt=Counter(); below=[]
for fn in ('/home/claude/np/r36.txt','/home/claude/np/r45.txt'):
    for line in open(fn):
        hs,l=line.split(':'); h=tuple(map(int,hs.split())); l=int(l)
        if len(h)<3: continue
        e=E(set(h)); w=len(h)
        e2=max(e,1 if w>1 else 0)
        cnt[(l-e2)]+=1
        if e2>l: below.append((h,l,e2))
print('l - max(E,[w>=2]) distribution:',dict(sorted(cnt.items())))
print('violations (E > l):',len(below),below[:5])
