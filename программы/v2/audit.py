# Independent audit of theorem E, theorem 16 and the tables (separate code, no imports from const_one except the gadget under test)
import itertools, math, random, collections, sys
from fractions import Fraction as Fr
import numpy as np
print('1) step 1, exact averages over ALL anchor choices')
for m,mod in ((1,4),(2,16)):
    k=2*m; words=[S for S in itertools.combinations(range(k),m) if all(sum(i>=k-n for i in S)<=n/2 for n in range(1,k+1))]
    C=math.comb(2*m,m)//(m+1); assert len(words)==C
    tot=0; pairs=0; cnt=0
    for A in itertools.product(range(mod),repeat=k):
        r=[sum(3*A[i]*4**(m-1-j) for j,i in enumerate(S))%mod for S in words]; tot+=len(set(r)); pairs+=sum(x==y for x in r for y in r); cnt+=1
    rho=Fr(tot,cnt*mod); print('  m',m,'words',C,'mean pairs',float(Fr(pairs,cnt)),'<= bound',C*(1+m),'; mean density',float(rho),'>= bound',1/((2*m+1)*(m+1)**2)); assert Fr(pairs,cnt)<=C*(1+m) and rho>=Fr(1,(2*m+1)*(m+1)**2)
for m in (3,4,5,6):   # combinatorial count behind the bound, exact, no sampling
    k=2*m; W=[S for S in itertools.combinations(range(k),m) if all(sum(i>=k-n for i in S)<=n/2 for n in range(1,k+1))]
    worst=0
    for S in W:
        c=collections.Counter()
        for T in W:
            v=0
            while v<m and S[-1-v]==T[-1-v]: v+=1
            c[v]+=1
        worst=max(worst,max(c[v]/4**(m-v) for v in range(m)))
    print('  m',m,'words',len(W),'largest (same suffix count)/4^(m-v) =',worst); assert worst<=1
print('2) step 2, exact: average new hole share over all anchors = delta^2')
for P,holes in ((4,{1,2}),(16,{0,3,5,6,7,11})):
    d=Fr(len(holes),P); s=Fr(0); 
    for h in range(4*P):
        an=[a for a in range(4*P) if a%4==h%4]; b=sum(((h+3*a)//4)%P in holes for a in an); s+=Fr(b,len(an))**2
    assert s/(4*P)==d*d; print('  P',P,'delta',d,'average',s/(4*P))
print('3) full gadget (with squaring levels), huge heights, exact integers')
from const_one import gadget
G=gadget(3,np.random.default_rng(3)); A,P,words,_=G; amax=max(A); r=random.Random(1); u={len(w) for w in words.values()}; print('  lifts',len(A),'P',P,'uses per column',u)
bad=0; mx=0
for _ in range(20000):
    t0=t=r.randint(1,10**r.randint(1,40)); ws=[]
    while t>P*amax:
        w=words[t%P]; B=0
        for i in w: B=4*B+3*A[i]
        x,rem=divmod(t+B,P); assert rem==0 and amax<x<=t/P*(1+1e-9)+amax; ws.append(w); t=x
    mx=max(mx,len(ws)); h=t
    for w in reversed(ws):
        assert list(w)==sorted(w)
        for i in w: assert h>A[i]>=1; h=4*h-3*A[i]
    bad+=h!=t0
print('  20000 heights up to 10^40, wrong:',bad,'max repeats',mx)
print('4) theorem 16 on every relief: distinct heights <= 2^(l-1)')
for f,n in (('rg_4_4_4.txt',4),('rg_5_5_5.txt',5),('rg66.txt',6),('s7_5.txt',7)):
    v=n_=0
    for line in open(f):
        if ':' in line: a,b=line.split(':'); n_+=1; v+=len(set(a.split()))>2**(int(b)-1)
    print('  N',n,'reliefs',n_,'violations',v)
