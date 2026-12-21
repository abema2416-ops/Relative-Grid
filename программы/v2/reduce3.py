# Add: replace any window of 3 consecutive actions by TWO actions with the same result
# (this covers moving an action across a sideways stretch, where its column set changes).
exec(open('reduce2.py').read().split('from collections import Counter')[0])
def window3to2(word):
    L=states(word)
    for i in range(0,len(word)-2):
        s0,s3=L[i],L[i+3]; k3=key(s3)
        for x in alphabet(s0):
            r=apply(s0,x)
            if not r: continue
            for y in alphabet(r):
                q=apply(r,y)
                if q and key(q)==k3: return word[:i]+[x,y]+word[i+3:]
    return None
def reduce3(word):
    w=list(word)
    while True:
        w=reduce2(w)
        nw=window3to2(w)
        if nw is None: return w
        w=nw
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
print('лишних действий после упрощения против ℓ:',dict(sorted(gap.items())))
for e in ex: print(e)
