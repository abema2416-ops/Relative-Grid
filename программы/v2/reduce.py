# Word reduction with the basic rules: merge (R1 up, R4 sideways) + swap adjacent letters when both orders
# are allowed and give the same figure (R2/R5 style). Compare the reduced length with the exact l.
import sys, random, itertools
sys.path.insert(0,'.')
from grid import do_stretch, heights
random.seed(7)
W,Hb=4,5
exact={}
for line in open('r45.txt'):
    hs,l=line.split(':'); exact[tuple(map(int,hs.split()))]=int(l)
def apply(st,act):
    if st is None: return None
    C,G=st
    if act[0]=='U':
        _,S,a,f=act; grp={p for p in C if p[0] in S and p[1]>=a}
        if not grp or min(p[1] for p in grp)!=a: return None
        r=do_stretch(C,G,grp,1,1,f)
    else:
        _,a,f=act; grp={p for p in C if p[0]>=a}
        if not grp or min(p[0] for p in grp)!=a: return None
        r=do_stretch(C,G,grp,0,1,f)
    if r is None: return None
    if max(p[0] for p in r[0])>=W or max(p[1] for p in r[0])>=Hb: return None
    return r
def run(word):
    st=({(0,0)},set())
    for a in word:
        st=apply(st,a)
        if st is None: return None
    return st
def merge(x,y):
    if x[0]==y[0]=='U' and x[1]==y[1] and x[2]==y[2]: return ('U',x[1],x[2],x[3]*y[3])
    if x[0]==y[0]=='H' and x[1]==y[1]: return ('H',x[1],x[2]*y[2])
    return None
def reduce(word):
    target=run(word)[0]
    best=list(word); frontier=[tuple(word)]; seen={tuple(word)}
    while frontier:
        nf=[]
        for w in frontier:
            for i in range(len(w)-1):
                m=merge(w[i],w[i+1])
                cands=[]
                if m: cands.append(w[:i]+(m,)+w[i+2:])
                cands.append(w[:i]+(w[i+1],w[i])+w[i+2:])
                for c in cands:
                    if c in seen: continue
                    r=run(c)
                    if r and r[0]==target:
                        seen.add(c); nf.append(c)
                        if len(c)<len(best): best=list(c)
        frontier=nf
        if len(seen)>4000: break
    return best
def rand_act(st):
    C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    if random.random()<0.35: return ('H',random.randint(0,w-1),random.randint(2,3))
    S=frozenset(random.sample(range(w),random.randint(1,w)))
    return ('U',S,random.randint(0,h-1),random.randint(2,3))
from collections import Counter
gap=Counter(); n=0; examples=[]
while n<300:
    L=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    red=reduce(word); l=exact[tuple(hs)]
    n+=1; gap[(len(word)-len(red), len(red)-l)]+=1
    if len(red)-l>=2 and len(examples)<3: examples.append((hs,l,[str(x) for x in red]))
print('(сокращено букв, осталось лишних против ℓ): число случаев')
for k,v in sorted(gap.items()): print(' ',k,v)
tot=sum(v for k,v in gap.items()); opt=sum(v for k,v in gap.items() if k[1]==0)
print(f'упрощатель дошёл до точного ℓ в {opt} из {tot}')
for e in examples: print(e)
