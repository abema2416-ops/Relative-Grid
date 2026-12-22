# Fast upper bounds for big reliefs: backward search on heights (undo U, D, H, T), several parents kept for each
# intermediate relief; every found word is replayed forward in the faithful model (P3, P5) before it counts.
# Mirror actions (left copies) are covered by also solving the reversed relief.
import time, itertools
exec(open('bidir3.py').read().split('random.seed(7); n=0')[0])
W,Hb=10,130
def undoD(h):
    out=[]; M=max(h)
    for f in range(2,M+1):
        for m in range(1,M//f+1):
            p=[]
            for x in h:
                if x<=f*m:
                    if x%f: break
                    p.append(x//f)
                else: p.append(x-f*m+m)
            else:
                if max(p)>=m: out.append((tuple(p),('D',frozenset(range(len(h))),m-1,f)))
    return out
def replay(word,h):
    tc=frozenset((x,y) for x,hx in enumerate(h) for y in range(hx)); s=({(0,0)},set())
    for x in word:
        s=apply(s,x)
        if s is None: return False
    return frozenset(s[0])==tc
def back1(h,maxL,K,cap,tlimit):
    t0=time.time(); h=tuple(h); depth={h:0}; layer={h:[[]]}
    for d in range(1,maxL+1):
        nl={}
        for hs,wds in layer.items():
            for p,letter in undo_with_letters(hs)+undoD(hs):
                if depth.get(p,d)<d: continue
                depth[p]=d; L=nl.setdefault(p,[])
                room=(2000 if p==(1,) else K)-len(L)
                if room>0: L.extend([letter]+w for w in wds[:room])
            if time.time()-t0>tlimit or len(depth)>cap: return None,'лимит'
        for w in nl.pop((1,),[]):
            if replay(w,h): return w,'ok'
        depth.pop((1,),None); layer=nl
    return None,'нет'
def backsolve(h,maxL=6,K=12,cap=400000,tlimit=25):
    best=None
    for g,mir in ((tuple(h),False),(tuple(h)[::-1],True)):
        w,_=back1(g,(len(best[0])-1 if best else maxL),K,cap,tlimit)
        if w and (best is None or len(w)<len(best[0])): best=(w,mir)
    return best
