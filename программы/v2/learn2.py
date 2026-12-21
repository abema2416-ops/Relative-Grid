# Learning solver, step 2: turn the learned patterns into rules and test them on NEW chains.
# A learned rule (long types -> short types) is tried on every window whose letter types match the long side;
# the replacement is searched only among words of the short types (the last letter is solved directly).
import pickle, time
exec(open('bidir3.py').read().split('random.seed(7); n=0; rows=[]')[0])
pairs,pat=pickle.load(open('learn_pairs.pkl','rb'))
rules=[(lp,sp) for (lp,sp),c in pat.most_common() if len(sp)<len(lp) and len(sp)<=3]
def of_type(st,t): return [x for x in alphabet(st) if x[0]==t]
def cells(st): return frozenset(st[0])
def last_letter(s,t,target):
    for x in of_type(s,t):
        r=apply(s,x)
        if r and cells(r)==target: return x
    return None
def try_rule(word, lp, sp):
    L=states(word); k=len(lp); types=[x[0] for x in word]
    for i in range(len(word)-k+1):
        if tuple(types[i:i+k])!=lp: continue
        s0=L[i]; goal=cells(L[i+k]); suffix=word[i+k:]
        def rec(s,rest,acc):
            if len(rest)==1:
                x=last_letter(s,rest[0],goal)
                return acc+[x] if x else None
            for x in of_type(s,rest[0]):
                r=apply(s,x)
                if r:
                    got=rec(r,rest[1:],acc+[x])
                    if got: return got
            return None
        rep=rec(s0,list(sp),[])
        if rep:
            cand=word[:i]+rep+suffix
            S=states(cand)
            if S and cells(S[-1])==cells(L[-1]): return cand
    return None
def learned_reduce(word):
    w=reduce3(word)
    changed=True
    while changed:
        changed=False
        for lp,sp in rules:
            nw=try_rule(w,lp,sp)
            if nw and len(nw)<len(w): w=reduce3(nw); changed=True; break
    return w
random.seed(11); n=0; base_ok=learn_ok=0; stuck=0; tb=tl=0
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    n+=1; l=exact[tuple(hs)]
    t0=time.time(); r1=reduce3(word); tb+=time.time()-t0
    base_ok+= len(r1)==l
    if len(r1)==l: learn_ok+=1; continue
    stuck+=1; t0=time.time(); r2=learned_reduce(word); tl+=time.time()-t0
    learn_ok+= len(r2)==l
    print(f'{hs}: ℓ={l}, без обучения {len(r1)}, с выученными правилами {len(r2)}', flush=True)
print(f'НОВЫЕ 300 цепочек: без обучения точно {base_ok}, с выученными правилами {learn_ok} (застрявших было {stuck})')
