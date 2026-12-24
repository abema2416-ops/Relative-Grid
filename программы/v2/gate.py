# Do two far-apart pieces of a relief "talk" through the middle? Width 7: left L (2 columns), middle M (3), right R (2).
# Interaction I = l(L1 M R1) - l(L1 M R0) - l(L0 M R1) + l(L0 M R0). I != 0: the cost of one side depends on the other.
import itertools, random, collections, sys
T={}
for l in open('/home/claude/np/v2/s7_16.txt'):
    if ':' in l: a,b=l.split(':'); T[tuple(map(int,a.split()))]=int(b)
l=lambda h: T.get(h,6)          # absent = 6 (exact counts N=7)
P=list(itertools.product(range(1,8),repeat=2)); Ms=list(itertools.product(range(1,8),repeat=3))
random.seed(1); c=collections.Counter(); flat=collections.Counter(); ex={}
for _ in range(400000):
    L0,L1=random.sample(P,2); R0,R1=random.sample(P,2); M=random.choice(Ms)
    I=l(L1+M+R1)-l(L1+M+R0)-l(L0+M+R1)+l(L0+M+R0); c[I]+=1; ex.setdefault(I,(L0,L1,M,R0,R1))
for M in [(1,1,1)]:
    for L0,L1 in itertools.combinations(P,2):
        for R0,R1 in itertools.combinations(P,2):
            flat[l(L1+M+R1)-l(L1+M+R0)-l(L0+M+R1)+l(L0+M+R0)]+=1
print('random',sorted(c.items())); print('middle 1 1 1',sorted(flat.items())); print(ex)
