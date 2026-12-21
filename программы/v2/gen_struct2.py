# Structured hard examples: a row, then several multiplications on overlapping column groups,
# sometimes a lift of everything from a level or a copy of lower rows. Label = best known chain
# (the generating chain or the teacher's shorter one). The counterexample itself is excluded.
import pickle, time, random
exec(open('intuition.py').read().rsplit("if __name__=='__main__':",1)[0])
W,Hb=6,30
EXCL={(2,3,6,5,10,15),(3,5,11,9,19,29)}
def gen():
    w=random.randint(3,6); word=[('H',0,w)]; s=apply(({(0,0)},set()),word[0])
    for _ in range(random.randint(2,4)):
        r=random.random(); C=s[0]; hh=max(p[1] for p in C)+1
        if r<0.45:
            S=frozenset(random.sample(range(w),random.randint(1,w-1))); x=('U',S,0,random.choice([2,3,5,7]))
        elif r<0.85: x=('U',frozenset(range(w)),random.randint(1,max(1,hh-1)),random.choice([2,3]))
        else: x=('T',random.randint(0,w-1),random.randint(1,max(1,hh-1)),2)
        n=apply(s,x)
        if n: s=n; word.append(x)
    return s,word
random.seed(2027); data=[]; seenh=set(); t0=time.time(); improved=0
while time.time()-t0<900:
    s,word=gen(); hs=heights(s[0])
    if not hs or tuple(hs) in seenh or tuple(hs) in EXCL or len(set(hs))<3: continue
    seenh.add(tuple(hs)); best=word
    try:
        signal.alarm(3); b=teacher2(tuple(hs),len(word)); signal.alarm(0)
    except TO: b=None
    signal.alarm(0)
    if b and len(b)<len(word): best=b; improved+=1
    data.append((tuple(hs),best))
    if len(data)%200==0:
        pickle.dump(data,open('solved_struct2.pkl','wb')); print(f'собрано {len(data)}, учитель сократил {improved}, {time.time()-t0:.0f} с',flush=True)
pickle.dump(data,open('solved_struct2.pkl','wb')); print('итого',len(data),'учитель сократил',improved)
