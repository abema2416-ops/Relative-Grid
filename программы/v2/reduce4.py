# Add the missing letter T(a,k,f): sideways stretch of the rows y<k, tail from column a.
exec(open('reduce3.py').read().rsplit('from collections import Counter',1)[0])
_apply_old=apply
def apply(st,act):
    if st is None: return None
    if act[0]!='T': return _apply_old(st,act)
    C,G=st; _,a,k,f=act
    grp={p for p in C if p[0]>=a and p[1]<k}
    if not grp or min(p[0] for p in grp)!=a: return None
    r=do_stretch(C,G,grp,0,1,f)
    if r is None or max(p[0] for p in r[0])>=W or max(p[1] for p in r[0])>=Hb: return None
    return r
_alph_old=alphabet
def alphabet(st):
    out=_alph_old(st); C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    for a in range(w):
        for k in range(1,h):
            for f in range(2,W+1): out.append(('T',a,k,f))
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
print('с буквой T, лишних действий против ℓ:',dict(sorted(gap.items())))
for e in ex: print(e)
