# Add mirrored letters: HL (sideways to the left), TL (lower k rows to the left), D (column groups downward).
# All results are shifted so the lowest-left cell is at (0,0).
exec(open('reduce4.py').read().rsplit('from collections import Counter',1)[0])
_apply4=apply
def shift(r):
    C,G=r; mx=min(p[0] for p in C); my=min(p[1] for p in C)
    C2={(x-mx,y-my) for x,y in C}; G2={((a[0]-mx,a[1]-my),(b[0]-mx,b[1]-my)) for a,b in G}
    return C2,G2
def apply(st,act):
    if st is None: return None
    C,G=st
    if act[0] in ('U','H','T'): r=_apply4(st,act); return shift(r) if r else None
    if act[0]=='HL':
        _,a,f=act; grp={p for p in C if p[0]<=a}; r=do_stretch(C,G,grp,0,-1,f) if grp and max(p[0] for p in grp)==a else None
    elif act[0]=='TL':
        _,a,k,f=act; grp={p for p in C if p[0]<=a and p[1]<k}; r=do_stretch(C,G,grp,0,-1,f) if grp and max(p[0] for p in grp)==a else None
    else:
        _,S,a,f=act; grp={p for p in C if p[0] in S and p[1]<=a}; r=do_stretch(C,G,grp,1,-1,f) if grp and max(p[1] for p in grp)==a else None
    if r is None: return None
    r=shift(r)
    if max(p[0] for p in r[0])>=W or max(p[1] for p in r[0])>=Hb: return None
    return r
_alph4=alphabet
def alphabet(st):
    out=_alph4(st); C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    for a in range(w):
        for f in range(2,W+1): out.append(('HL',a,f))
        for k in range(1,h):
            for f in range(2,W+1): out.append(('TL',a,k,f))
    for kk in range(1,w+1):
        for S in itertools.combinations(range(w),kk):
            for a in range(h):
                for f in range(2,Hb+1): out.append(('D',frozenset(S),a,f))
    return out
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
    red=reduce3(word); l=exact[tuple(hs)]; n+=1; gap[len(red)-l]+=1
    if len(red)-l>=1 and len(ex)<4: ex.append((hs,l,len(red),[str(x) for x in red]))
    if n%50==0: print(n, dict(sorted(gap.items())), flush=True)
print('с зеркальными буквами, лишних действий против ℓ:',dict(sorted(gap.items())))
for e in ex: print(e)
