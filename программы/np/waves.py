# Sleep 4: are "wave" reliefs cheap or expensive? Width 7, heights 1..7, h(x) = round(c + A*sin(2*pi*k*x/7 + phi)).
# Exact l for every 7x7 relief from the slit rule (s7_16.txt, exact up to 5; absent = 6).
import math, itertools, collections, statistics
T={}
for l in open('/home/claude/np/v2/s7_16.txt'):
    if ':' in l: a,b=l.split(':'); T[tuple(map(int,a.split()))]=int(b)
L=lambda h: T.get(h,6)
print('all reliefs: mean l = %.2f'%(sum(L(h) for h in itertools.product(range(1,8),repeat=7))/7**7))
for k in (1,2,3):
    for A in (1,2,3):
        vals=set()
        for c in (2.5,3.5,4.5,5.5):
            for p in range(12):
                phi=2*math.pi*p/12
                h=tuple(min(7,max(1,round(c+A*math.sin(2*math.pi*k*x/7+phi)))) for x in range(7))
                vals.add(h)
        ls=[L(h) for h in vals]
        print('frequency k=%d amplitude %d: %2d distinct waves, mean l = %.2f, min %d max %d'%(k,A,len(vals),statistics.mean(ls),min(ls),max(ls)))
