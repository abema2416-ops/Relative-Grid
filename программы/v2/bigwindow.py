# "Big window": treat the whole chain as one block and look for the shortest word in the same alphabet
# (breadth-first search over figures). Run it on the chains the local reducer could not finish.
exec(open('reduce5.py').read().rsplit('from collections import Counter',1)[0])
def shortest(target_cells, maxd):
    start=({(0,0)},set()); lvl=[start]; seen={key(start)}
    for d in range(1,maxd+1):
        nl=[]
        for st in lvl:
            for x in alphabet(st):
                r=apply(st,x)
                if not r: continue
                k=key(r)
                if k in seen: continue
                seen.add(k)
                if frozenset(r[0])==target_cells: return d
                nl.append(r)
        lvl=nl
    return None
from collections import Counter
random.seed(7); n=0; res=Counter(); fails=[]
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    n+=1; l=exact[tuple(hs)]
    red=reduce3(word)
    if len(red)==l: continue
    d=shortest(frozenset(st[0]), len(red)-1)
    got=d if d is not None else len(red)
    res[got-l]+=1
    if got>l: fails.append((hs,l,got))
    print(f'{hs}: ℓ={l}, местный упрощатель {len(red)}, большое окно {got}', flush=True)
print('большое окно, лишних против ℓ:',dict(sorted(res.items())))
print('не решено:',fails)
