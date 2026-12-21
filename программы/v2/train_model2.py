import pickle, random, time, math, numpy as np
exec(open('intuition.py').read().rsplit("if __name__=='__main__':",1)[0])
exec(open('model.py').read())
data=pickle.load(open('solved.pkl','rb'))+pickle.load(open('solved_struct.pkl','rb'))
score_old=pickle.load(open('intuition.pkl','rb'))
W,Hb=6,30
def examples(items):
    ex=[]
    for hs,word in items:
        s=({(0,0)},set()); H=[(1,)]
        for x in word:
            s=apply(s,x); hh=heights(s[0]) if s else None; H.append(tuple(hh) if hh else None)
        for i in range(len(word),0,-1):
            h,p=H[i],H[i-1]
            if h is None or p is None: continue
            opts=undo_with_letters(h)
            if not opts or len(opts)>3000: continue
            X=np.array([feats(h,q,l) for q,l in opts]); y=np.array([q==p for q,l in opts],dtype=float)
            if y.sum()==0: continue
            old=np.array([score_old.get(feat(h,q,l),0.01) for q,l in opts])
            ex.append((X,y,old))
    return ex
random.seed(5); random.shuffle(data); cut=int(len(data)*0.8)
t0=time.time(); tr=examples(data[:cut]); te=examples(data[cut:])
print(f'примеров для учёбы {len(tr)}, для проверки {len(te)}  ({time.time()-t0:.0f} с)',flush=True)
w=np.zeros(DIM); m=np.zeros(DIM); v=np.zeros(DIM); lr=0.05
for ep in range(1,201):
    g=np.zeros(DIM); L=0
    for X,y,_ in tr:
        s=X@w; s-=s.max(); e=np.exp(s); pr=e/e.sum()
        pc=(pr*y).sum(); L-=math.log(pc+1e-12)
        g+= X.T@pr - (X.T@(pr*y))/max(pc,1e-12)
    g/=len(tr); g+=1e-4*w
    m=0.9*m+0.1*g; v=0.999*v+0.001*g*g
    w-=lr*(m/(1-0.9**ep))/(np.sqrt(v/(1-0.999**ep))+1e-8)
    if ep%100==0: print(f'эпоха {ep}: ошибка {L/len(tr):.3f}',flush=True)
def acc(ex,score_fn):
    t1=t5=0
    for X,y,old in ex:
        s=score_fn(X,old); order=np.argsort(-s); ranks=[i for i,j in enumerate(order) if y[j]]
        r=min(ranks); t1+= r==0; t5+= r<5
    return t1/len(ex), t5/len(ex)
a_new=acc(te,lambda X,o: X@w); a_old=acc(te,lambda X,o: o)
print(f'на НЕВИДАННЫХ задачах: лучший ход угадан первым — старое чутьё {a_old[0]:.0%}, новая модель {a_new[0]:.0%}; в первой пятёрке — {a_old[1]:.0%} против {a_new[1]:.0%}')
pickle.dump(w,open('model_w2.pkl','wb'))
# ranks for the counterexample's needed moves
W,Hb=6,30
need=[((2,3,6,5,10,15),(2,3,6,1,2,3)),((2,3,6,1,2,3),(2,1,2,1,2,1)),((2,1,2,1,2,1),(1,1,1,1,1,1)),((3,5,11,9,19,29),(2,3,6,5,10,15))]
for h,p in need:
    opts=undo_with_letters(h); X=np.array([feats(h,q,l) for q,l in opts]); s=X@w
    order=np.argsort(-s); r=min(i for i,j in enumerate(order) if opts[j][0]==p)
    so=np.array([score_old.get(feat(h,q,l),0.01) for q,l in opts]); oo=np.argsort(-so); ro=min(i for i,j in enumerate(oo) if opts[j][0]==p)
    print(f'контрпример {h} → {p}: место нужного хода — старое чутьё {ro+1}, новая модель {r+1} (из {len(opts)})')

# beam search on the counterexample with the new model
def beam_model(hs,maxL,B):
    tcells=frozenset((x,y) for x,hx in enumerate(hs) for y in range(hx))
    layer=[(0.0,tuple(hs),[])]; seen={tuple(hs)}
    for d in range(maxL+1):
        for sc,h,tail in layer:
            if h in memo and d+memo[h]<=maxL:
                head=small_word(h)
                if head is None: continue
                s=({(0,0)},set())
                for x in head+tail:
                    s=apply(s,x)
                    if s is None: break
                if s and frozenset(s[0])==tcells: return head+tail
        cand=[]
        for sc,h,tail in layer:
            opts=undo_with_letters(h)
            if not opts: continue
            X=np.array([feats(h,q,l) for q,l in opts]); z=X@w; z-=z.max(); lp=z-np.log(np.exp(z).sum())
            for (q,l),v in zip(opts,lp):
                if q in seen: continue
                seen.add(q); cand.append((sc+v,q,[l]+tail))
        cand.sort(key=lambda t:-t[0]); layer=cand[:B]
    return None
import time
for h in [(2,3,6,5,10,15),(3,5,11,9,19,29)]:
    for B in (100,1000):
        t=time.time(); b=beam_model(h,5,B)
        print(h,'луч',B,f'{time.time()-t:.0f} с:',len(b) if b else 'нет',[str(x) for x in b] if b else '',flush=True)
        if b: break
