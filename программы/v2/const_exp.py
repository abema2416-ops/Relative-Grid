# Typical number of actions for random reliefs: width N, heights 1..N. Exact for small N (tables), upper bound (backsolve) for larger N.
import random, math, time, statistics as st
exec(open('backsolve.py').read())
d={}
for fn in ('../r36.txt','../r45.txt'):
    for l in open(fn):
        a,b=l.split(':'); d[tuple(map(int,a.split()))]=int(b)
for N in (3,4):
    v=[l for h,l in d.items() if len(h)==N and max(h)<=N]
    print(f'N={N}: точно, фигур {len(v)}, среднее ℓ {st.mean(v):.2f}, ℓ/log2(N) = {st.mean(v)/math.log2(N):.2f}',flush=True)
random.seed(1)
for N in (5,6,8):
    got=[];miss=0;t0=time.time()
    while time.time()-t0<70 and len(got)<25:
        h=tuple(random.randint(1,N) for _ in range(N)); r=backsolve(h,maxL=7,tlimit=6)
        if r: got.append(len(r[0]))
        else: miss+=1
    if got: print(f'N={N}: сверху (не точно), фигур {len(got)}, не найдено {miss}, среднее {st.mean(got):.2f}, /log2(N) = {st.mean(got)/math.log2(N):.2f}',flush=True)
