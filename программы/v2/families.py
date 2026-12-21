# Classes by the KIND of numbers in the heights (author's idea): powers, factorials, arithmetic progressions,
# squares, triangular, primes, Fibonacci. For each relief: lower bound max(E, axes), upper bound = best chain
# found by the learned beam search (replayed in the faithful model). Equal => exact if conjecture E holds.
import time, signal, itertools, random
src=open('beam3.py').read(); i=src.rfind("\nif __name__=='__main__':"); exec(src[:i] if i>0 else src)
_feats=feats
def feats(h,q,l):
    try:
        v=np.array(_feats(h,q,l),dtype=float)
        if v.shape==(len(w),): return v
    except Exception: pass
    return np.zeros(len(w))
exec(open('emeasure.py').read().rsplit("if __name__=='__main__':",1)[0])
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
def lim(fn,sec,*a):
    try:
        signal.setitimer(signal.ITIMER_REAL,sec); r=fn(*a); signal.setitimer(signal.ITIMER_REAL,0); return r
    except Exception: signal.setitimer(signal.ITIMER_REAL,0); return None
FAM={'степени 2':[1,2,4,8,16],'степени 3':[1,3,9,27],'факториалы':[1,2,6,24],'квадраты':[1,4,9,16,25],
     'треугольные':[1,3,6,10,15],'простые':[2,3,5,7,11,13],'Фибоначчи':[1,2,3,5,8,13],
     'прогрессия шаг 2':[1,3,5,7,9,11],'прогрессия шаг 3':[2,5,8,11,14],'прогрессия ×2+1':[1,3,7,15,31]}
random.seed(4); t0=time.time(); rows=[]
for name,vals in FAM.items():
    tests=[]
    for w in (3,4):
        for comb in itertools.combinations(vals,w):
            tests+= [comb, comb[::-1]]
    random.shuffle(tests); tests=tests[:6]
    res=[]
    for h in tests:
        lb=max(int(len(h)>=2)+int(max(h)>=2), lim(E,3,h,7) or 0)
        w_=lim(beam_model,15,list(h),7,40); ub=len(w_) if w_ else None
        res.append((h,lb,ub))
    exact=[r for r in res if r[2] is not None and r[1]==r[2]]
    print(f'{name}: фигур {len(res)}, коридор сошёлся у {len(exact)}; ответы: '+', '.join(f'{",".join(map(str,h))}→{lb}' + ('' if ub==lb else f'..{ub if ub else "?"}') for h,lb,ub in res),flush=True)
    if time.time()-t0>520: break
