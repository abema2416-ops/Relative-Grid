# Author's "overlay" method: build several different reductions of the same chain (random order of tries,
# random neutral reshuffles first), overlay them, keep the best; then fix what all best variants share and
# re-search only the rest.
import time
exec(open('reduce5.py').read().rsplit('from collections import Counter',1)[0])
_alph5=alphabet
def alphabet(st):
    out=_alph5(st); random.shuffle(out); return out
def neutral_moves(word, steps):
    w=list(word); target=key(states(w)[-1])
    for _ in range(steps):
        if len(w)<2: break
        i=random.randrange(len(w)-1)
        c=w[:i]+[w[i+1],w[i]]+w[i+2:]
        L=states(c)
        if L and key(L[-1])==target: w=c
    return w
def overlay(word, K=6):
    variants=[]
    for _ in range(K):
        w=neutral_moves(word, random.randint(0,8))
        variants.append(reduce3(w))
    best=min(len(v) for v in variants)
    return best, variants
exec(open('bigwindow.py').read().split('def shortest')[0].split("exec(open('reduce5.py')")[0])
from collections import Counter
random.seed(7); n=0; stuck=0; solved=0; t_over=0
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    n+=1; l=exact[tuple(hs)]
    random.seed(1000+n); red=reduce3(word)
    if len(red)==l: continue
    stuck+=1; t0=time.time(); best,_=overlay(word); t_over+=time.time()-t0
    ok=best==l; solved+=ok
    print(f'{hs}: ℓ={l}, обычный {len(red)}, наслоение из 6 вариантов {best}', '✓' if ok else '', flush=True)
print(f'наслоение решило {solved} из {stuck} застрявших; среднее время {t_over/max(stuck,1):.1f} с')
