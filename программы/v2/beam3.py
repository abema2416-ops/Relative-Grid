# Beam search with the trained model, keeping several different paths per figure (a path that breaks
# the seam rule P5 on replay must not hide a good one).
import pickle, time, numpy as np
exec(open('intuition.py').read().rsplit("if __name__=='__main__':",1)[0])
exec(open('model2.py').read())
w=pickle.load(open('model_w3.pkl','rb'))
def beam_model(hs,maxL,B,K=40):
    tcells=frozenset((x,y) for x,hx in enumerate(hs) for y in range(hx))
    layer={tuple(hs):[(0.0,[])]}
    for d in range(maxL+1):
        for h,lst in layer.items():
            if h in memo and d+memo[h]<=maxL:
                head=small_word(h)
                if head is None: continue
                for sc,tail in lst:
                    s=({(0,0)},set())
                    for x in head+tail:
                        s=apply(s,x)
                        if s is None: break
                    if s and frozenset(s[0])==tcells: return head+tail
        cand={}
        for h,lst in layer.items():
            opts=undo_with_letters(h)
            if not opts: continue
            X=np.array([feats(h,q,l) for q,l in opts]); z=X@w; z-=z.max(); lp=z-np.log(np.exp(z).sum())
            for (q,l),v in zip(opts,lp):
                for sc,tail in lst:
                    cand.setdefault(q,[]).append((sc+v,[l]+tail))
        for q in cand: cand[q]=sorted(cand[q],key=lambda t:-t[0])[:K]
        best=sorted(cand.items(),key=lambda kv:-kv[1][0][0])[:B]
        layer=dict(best)
    return None
W,Hb=6,30
for h in [(3,5,11,9,19,29)]:
    for B in (300,1000):
        t=time.time(); b=beam_model(h,5,B)
        print(h,'луч',B,f'{time.time()-t:.0f} с:',len(b) if b else 'нет',[str(x) for x in b] if b else '',flush=True)
        if b: break
