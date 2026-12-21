# Stronger reducer: besides merges and swaps, replace any window of 2..4 consecutive actions by ONE action
# (from the full alphabet U(S,a,f), H(a,f)) that gives the same figure (cells and seams). This finds rules
# like R6, R7 automatically. Compare the reduced length with the exact l.
import sys, random, itertools
exec(open('reduce.py').read().split('def rand_act')[0])
def alphabet(st):
    C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    out=[]
    for a in range(w):
        for f in range(2,W+1): out.append(('H',a,f))
    for k in range(1,w+1):
        for S in itertools.combinations(range(w),k):
            for a in range(h):
                for f in range(2,Hb+1): out.append(('U',frozenset(S),a,f))
    return out
def key(st): return (frozenset(st[0]),frozenset(st[1]))
def states(word):
    st=({(0,0)},set()); L=[st]
    for a in word:
        st=apply(st,a); L.append(st)
        if st is None: return None
    return L
def window_replace(word):
    L=states(word)
    for k in (4,3,2):
        for i in range(0,len(word)-k+1):
            s0,s1=L[i],L[i+k]
            for x in alphabet(s0):
                r=apply(s0,x)
                if r and key(r)==key(s1): return word[:i]+[x]+word[i+k:]
    return None
def reduce2(word):
    w=list(word)
    while True:
        w=reduce(w)
        nw=window_replace(w)
        if nw is None: return w
        w=nw
def rand_act(st):
    C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    if random.random()<0.35: return ('H',random.randint(0,w-1),random.randint(2,3))
    S=frozenset(random.sample(range(w),random.randint(1,w)))
    return ('U',S,random.randint(0,h-1),random.randint(2,3))
from collections import Counter
random.seed(7); gap=Counter(); n=0; ex=[]
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    red=reduce2(word); l=exact[tuple(hs)]; n+=1; gap[len(red)-l]+=1
    if len(red)-l>=1 and len(ex)<4: ex.append((hs,l,len(red),[str(x) for x in red]))
print('лишних действий после упрощения против ℓ:',dict(sorted(gap.items())))
for e in ex: print(e)
