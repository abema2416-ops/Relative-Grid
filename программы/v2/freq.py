import math, random, statistics as st, collections, time
src=open('constant.py').read().split("random.seed(1)")[0]; exec(src)
def load(f):
    d={}
    for l in open(f):
        a,b=l.split(':'); d[tuple(map(int,a.split()))]=int(b)
    return d
d=load('/home/claude/np/v2/rb55.txt')
two=lambda N:(N-1)+(2**N-2)*(N-1)+(N-1)*(N-2)
print('Точно: доли по числу действий')
for N in (2,3,4,5):
    v=[l for h,l in d.items() if len(h)==N and max(h)<=N]; c=collections.Counter(v); n=len(v)
    assert n==N**N and c[2]==two(N),(N,c,two(N))
    print(N,n,{k:(c[k],round(c[k]/n,3)) for k in sorted(c)},'среднее %.3f коэф %.3f'%(st.mean(v),st.mean(v)/math.log2(N)))
print('формула для ровно 2 действий совпала при N=2..5; доля при N=6,8,10,20:',[f'{two(N)/N**N:.2e}' for N in (6,8,10,20)])
random.seed(11); np.random.seed(11)
print('Случайные фигуры: снизу (доказано для пути через рельефы) и сверху (найдено)')
for N in (8,16,32,64,128,256):
    lo=[];hi=[]; t0=time.time()
    for _ in range(40):
        h=np.random.randint(1,N+1,N); D=len(set(h.tolist())); lo.append(1+math.ceil(math.log2(D)))
        big=len(set(x for x in h.tolist() if x>1))
        hi.append(min(1+big,3+len(beam(h,25)) if h.max()>2 else 3))
        if time.time()-t0>60: break
    L=math.log2(N); print(f'{N:4d} проб {len(lo)}: снизу {st.mean(lo):.3f} сверху {st.mean(hi):.3f} | коэф {st.mean(lo)/L:.3f} … {st.mean(hi)/L:.3f} (±{st.stdev(hi)/L/math.sqrt(len(hi)):.3f})',flush=True)
