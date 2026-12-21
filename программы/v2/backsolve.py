# Fast upper bounds for big reliefs: backward search on heights only (undo steps), then every found word is
# replayed forward in the faithful model (P3, P5); only words that replay correctly count.
import time, signal
exec(open('bidir3.py').read().split('random.seed(7); n=0')[0])
W,Hb=10,64
def replay(word,h):
    tc=frozenset((x,y) for x,hx in enumerate(h) for y in range(hx)); s=({(0,0)},set())
    for x in word:
        s=apply(s,x)
        if s is None: return False
    return frozenset(s[0])==tc
def backsolve(h,maxL=6,cap=200000,tlimit=20):
    t0=time.time(); h=tuple(h)
    layer={h:[[]]}; seen={h}
    for d in range(1,maxL+1):
        nl={}
        for hs,wds in layer.items():
            for p,letter in undo_with_letters(hs):
                if p in seen: continue
                seen.add(p); nl.setdefault(p,[]).extend([[letter]+wd for wd in wds[:4]])
            if len(seen)>cap or time.time()-t0>tlimit: return None
        if (1,) in nl:
            for wd in nl[(1,)]:
                if replay(wd,h): return wd
        layer=nl
    return None
