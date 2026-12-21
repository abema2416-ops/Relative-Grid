# Evolution of SOLVERS (author's idea): each branch = guide weights for bricks + a set of allowed kents.
# Branches that solve a training set of tasks faster (fewer generations) and more exactly survive and give
# slightly changed children. The winner is then tested on tasks no branch has seen.
exec(open('logicbase6.py').read().rsplit("if __name__=='__main__':",1)[0])
import copy, time
from sympy import divisor_count, fibonacci
def lucas(n):
    a,b=2,1
    for _ in range(n): a,b=b,a+b
    return a
TRAIN=[('треугольные',lambda n:n*(n+1)//2),('сумма кубов',lambda n:(n*(n+1)//2)**2),('число делителей',lambda n:int(divisor_count(n))),
       ('Фибоначчи',lambda n:int(fibonacci(n))),('3^n',lambda n:3**n),('шаг Коллатца',lambda n:n//2 if n%2==0 else 3*n+1)]
TEST=[('сумма квадратов',lambda n:n*(n+1)*(2*n+1)//6),('числа Люка',lucas),('сумма делителей',lambda n:sum(k for k in range(1,n+1) if n%k==0))]
def make(f):
    rows=[[n,f(n-1) if n>1 else 0,f(n-2) if n>2 else 0,f(n)] for n in range(1,21)]
    M=np.array(rows,dtype=float); r=np.random.default_rng(3); idx=r.permutation(len(M)); c=int(.7*len(M))
    return Task(['n','p1','p2'],M),M[idx[:c]],M[idx[c:]]
POOL={}   # kents collected from experience
import signal, sys
sys.setrecursionlimit(3000)
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
LIMIT=10
def run_tasks(cfg,tasks,seed):
    tot=0.0; acc=0
    for name,f in tasks:
        T,TR,TE=make(f)
        LIB.clear(); need=list(cfg['kents'])
        while need:
            k=need.pop()
            if k in POOL and k not in LIB:
                LIB[k]=POOL[k]; need+= [q for q in POOL if q not in LIB and q in repr(POOL[k])]
        W.clear(); W.update(cfg['W'])
        random.seed(seed); np.random.seed(seed); t1=time.time()
        try:
            signal.alarm(LIMIT); b,g=solve(T,TR,True); signal.alarm(0)
            acc+=fit(b,T,TE,TE[:,-1])
        except Exception: pass   # a broken branch simply fails the task and dies out
        signal.alarm(0); tot+=time.time()-t1
        for k,v in LIB.items():
            if k not in POOL: POOL[k]=v
    return tot,acc/len(tasks)
def mutate_cfg(c):
    n=copy.deepcopy(c)
    for k in list(n['W']): n['W'][k]=max(0.0,n['W'][k]*float(np.exp(np.random.normal(0,0.5))))
    for k in random.sample(list(UN)+list(BIN)+['sum','if'],3): n['W'][k]=n['W'].get(k,0)+random.choice([0,1,3])
    if POOL and random.random()<0.5: n['kents']=list(set(n['kents'])|{random.choice(list(POOL))})
    if n['kents'] and random.random()<0.4: n['kents'].remove(random.choice(n['kents']))
    return n
random.seed(0); np.random.seed(0)
pop=[{'W':{},'kents':[]} for _ in range(6)]
pop=[pop[0]]+[mutate_cfg(p) for p in pop[1:]]
t0=time.time(); history=[]
for gen in range(5):
    scored=[]
    for c in pop:
        tot,acc=run_tasks(c,TRAIN,seed=gen)
        scored.append((acc-tot/2000,tot,acc,c))
    scored.sort(key=lambda z:-z[0]); best=scored[0]
    history.append((gen,best[1],best[2]))
    print(f'поколение ветвей {gen+1}: лучшая — {best[1]:.0f} с на 6 задач, точность {best[2]:.0%}; худшая — {scored[-1][1]:.0f} с, {scored[-1][2]:.0%}  (всего {time.time()-t0:.0f} с)',flush=True)
    surv=[s[3] for s in scored[:2]]
    pop=surv+[mutate_cfg(random.choice(surv)) for _ in range(4)]
win=scored[0][3]
print('\nПроверка победителя на НОВЫХ задачах:',flush=True)
for label,cfg in (('с нуля (без ветвей)',{'W':{},'kents':[]}),('победившая ветвь',win)):
    tot,acc=run_tasks(cfg,TEST,seed=99)
    print(f'  {label}: {tot:.0f} с, точность {acc:.0%}',flush=True)
print('кенты победителя:',[show(POOL[k]) for k in win['kents']][:5]); print('самые весомые кирпичики:',sorted(win['W'].items(),key=lambda z:-z[1])[:6])
