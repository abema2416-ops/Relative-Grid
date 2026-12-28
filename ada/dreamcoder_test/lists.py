# АДВ на открытых задачах DreamCoder со списками (217 задач, файл data/list_tasks.json авторов DreamCoder).
# Способ АДВ: перебор программ снизу вверх по размеру, одинаково ведущие себя программы отбрасываются;
# программу ищем по первым 8 примерам, а засчитываем, только если она верна на ВСЕХ 15 (7 скрытых).
import json, sys, time, math, itertools
def isprime(n): return n>1 and all(n%i for i in range(2,int(n**0.5)+1))
def issq(n): return n>=0 and int(math.isqrt(n))**2==n
K=list(range(0,10))
F1={'+k':lambda v,k:v+k,'-k':lambda v,k:v-k,'*k':lambda v,k:v*k,'//k':lambda v,k:v//k if k else None,'%k':lambda v,k:v%k if k else None,'^k':lambda v,k:v**k if k<=5 else None}
P1={'==k':lambda v,k:v==k,'!=k':lambda v,k:v!=k,'>k':lambda v,k:v>k,'<k':lambda v,k:v<k,'>=k':lambda v,k:v>=k,'%k==0':lambda v,k:k and v%k==0,'%k!=0':lambda v,k:k and v%k!=0}
P0={'prime':isprime,'even':lambda v:v%2==0,'odd':lambda v:v%2==1,'square':issq}
def ok(v):
    return v is not None and not (isinstance(v,list) and len(v)>60) and not (isinstance(v,int) and not isinstance(v,bool) and abs(v)>10**9)
def L1(x): # список → список
    yield 'sort',sorted(x); yield 'reverse',x[::-1]; yield 'tail',x[1:]; yield 'init',x[:-1]
    yield 'dedup',list(dict.fromkeys(x)); yield 'every2',x[::2]; yield 'every2odd',x[1::2]; yield 'dup',[e for e in x for _ in (0,1)]
    yield 'cumsum',list(itertools.accumulate(x)) if x else []
    for n,p in P0.items(): yield 'filter '+n,[e for e in x if p(e)]; yield 'remove '+n,[e for e in x if not p(e)]
def L2(x,k): # список, число → список
    yield 'map'+'(·+k)',[e+k for e in x]; yield 'map(·*k)',[e*k for e in x]; yield 'map(·-k)',[e-k for e in x]
    if k: yield 'map(·%k)',[e%k for e in x]; yield 'map(·//k)',[e//k for e in x]
    if k<=5: yield 'map(·^k)',[e**k for e in x]
    if k<0: return
    if k>20: return
    yield 'take k',x[:k]; yield 'drop k',x[k:]; yield 'append k',x+[k]; yield 'prepend k',[k]+x
    yield 'rotate k',(x[k%len(x):]+x[:k%len(x)]) if x else []
    yield 'rotate right k',(x[-(k%len(x)):]+x[:-(k%len(x))] if k%len(x) else x[:]) if x else []
    yield 'remove index k',x[:k]+x[k+1:]
    if 0<=k<=5: yield 'repeat k',x*k
    if 0<=k<len(x): yield 'map(=x[k])',[x[k]]*len(x)
    for n,p in P1.items(): yield 'filter '+n,[e for e in x if p(e,k)]; yield 'remove '+n,[e for e in x if not p(e,k)]
    if 0<=k<len(x): yield 'append x[k]',x+[x[k]]; yield 'prepend x[k]',[x[k]]+x
def LI(x): # список → число
    if x: yield 'head',x[0]; yield 'last',x[-1]; yield 'max',max(x); yield 'min',min(x)
    yield 'len',len(x); yield 'sum',sum(x); yield 'product',math.prod(x)
    if x: yield 'count head in tail',x[1:].count(x[0])
    if x and 0<=x[0]<len(x): yield 'x[head]',x[x[0]]
def LIk(x,k):
    if k<len(x): yield 'x[k]',x[k]
    if 1<=k<=len(x): yield 'k-й наибольший',sorted(x)[-k]; yield 'k-й наименьший',sorted(x)[k-1]
    yield 'count k',x.count(k)
def LB(x):
    yield 'empty',len(x)==0
    if x: yield 'has head in tail',x[0] in x[1:]
    for n,p in P0.items(): yield 'all '+n,all(p(e) for e in x)
def LBk(x,k): yield 'has k',k in x
def LLB(x,k):
    for n,p in P1.items(): yield 'map('+n+')',[bool(p(e,k)) for e in x]
def LLB0(x):
    for n,p in P0.items(): yield 'map('+n+')',[bool(p(e)) for e in x]
def I1(n):
    if 0<=n<=30: yield 'range',list(range(n)); yield 'range1',list(range(1,n+1))
    if 0<=n<=30:
        a,b=0,1
        for _ in range(n): a,b=b,a+b
        yield 'fib',a
    for k in K:
        if 0<=n<=30 and k<=9: yield 'repeat n k',[k]*n; yield 'repeat k n',[n]*k
def solve(task,budget=10.0,ntrain=8):
    ex=task['examples']; tr=ex[:ntrain]; xs=[e['i'] for e in ex]; ys=[e['o'] for e in ex]
    t0=time.time()
    def vec(f): # значение программы на всех примерах
        out=[]
        for x in xs:
            try: v=f(x)
            except Exception: return None
            if not ok(v): return None
            out.append(v)
        return out
    target_tr=[e['o'] for e in tr]
    def same_type(a,b):
        if isinstance(b,bool) or isinstance(a,bool): return type(a)==type(b)
        if isinstance(b,list) and isinstance(a,list): return all(same_type(p,q) for p,q in zip(a,b)) and len(a)==len(b)
        return a==b
    def hit(v): return v[:ntrain]==target_tr and all(same_type(a,b) for a,b in zip(v[:ntrain],target_tr))
    def full(v): return v==ys
    # уровень 0: вход
    if isinstance(xs[0],int) or task['type']['input']=='int':
        cands=[]
        for name,_ in I1(xs[0] if isinstance(xs[0],int) else 0): pass
        names=set()
        for x in xs[:1]:
            for nm,_ in I1(x): names.add(nm)
        for nm in names:
            v=vec(lambda x,nm=nm:dict(I1(x)).get(nm))
            if v and hit(v): return (nm,full(v))
        for f,g in itertools.product(list(names),repeat=1):
            pass
        # число → (число/список) → список
        base={}
        for nm in names:
            v=vec(lambda x,nm=nm:dict(I1(x)).get(nm))
            if v and isinstance(v[0],list): base[nm]=v
        for nm,v in base.items():
            for k in K:
                for nm2 in ['map(·+k)','map(·*k)','reverse','sort']:
                    pass
        return (None,False)
    # банк списков (значение → имя), чтобы склеивать программы
    bank={}; key=lambda v:json.dumps(v)
    def add(name,v):
        if v is None or key(v) in bank: return None
        bank[key(v)]=(name,v); return v
    add('x',xs)
    if hit(xs): return ('x',full(xs))
    ints,bools,lbs=[],[],[]
    for depth in range(3):
        if time.time()-t0>budget: break
        items=list(bank.values())
        for name,v in items:
            if time.time()-t0>budget: break
            # всё, что из списка получается, проверяем как ответ
            for gen,args in ((L1,()),):
                names=[nm for nm,_ in gen(v[0])] if v[0] is not None else []
                for nm in set(names):
                    w=vec(lambda x,i=[0]:None) # заглушка
            for x_i in range(1):
                pass
            # список → список
            outs={}
            for i,x in enumerate(v):
                for nm,val in L1(x): outs.setdefault(nm,[None]*len(v))[i]=val
                if x and 0<=x[0]<=20:
                    try:
                        for nm,val in L2(x[1:],x[0]): outs.setdefault(nm.replace('k','head')+' over tail',[None]*len(v))[i]=val
                    except Exception: pass
                    if len(x)>1 and 0<=x[0]<=8: outs.setdefault('repeat x[1] head times',[None]*len(v))[i]=[x[1]]*x[0]
                for k in K:
                    for nm,val in L2(x,k): outs.setdefault(nm.replace('k',str(k)) if 'k' in nm else nm+' '+str(k),[None]*len(v))[i]=val
            for nm,w in outs.items():
                if any(o is None or not ok(o) for o in w): continue
                full_name=f'{nm}({name})'
                if hit(w): return (full_name,full(w))
                if depth<2: add(full_name,w)
            # список → число / логика
            for gen in (LI,LB,LLB0):
                o={}
                for i,x in enumerate(v):
                    for nm,val in gen(x): o.setdefault(nm,[None]*len(v))[i]=val
                for nm,w in o.items():
                    if any(z is None for z in w): continue
                    if hit(w): return (f'{nm}({name})',full(w))
            for gen in (LIk,LBk,LLB):
                for k in K:
                    o={}
                    for i,x in enumerate(v):
                        for nm,val in gen(x,k): o.setdefault(nm,[None]*len(v))[i]=val
                    for nm,w in o.items():
                        if any(z is None for z in w): continue
                        if hit(w): return (f'{nm.replace("k",str(k))}({name})',full(w))
            # двойной параметр: срез k..n, шифр Цезаря (·+k) mod n
            for k in K:
                for n in range(1,12):
                    w=[x[k:n] for x in v]
                    if hit(w): return (f'slice {k}..{n}({name})',full(w))
                    if n>=2:
                        w=[[(e+k)%n for e in x] for x in v]
                        if hit(w): return (f'map((·+{k}) mod {n})({name})',full(w))
    return (None,False)
if __name__=='__main__':
    T=json.load(open(sys.argv[1])); budget=float(sys.argv[2]) if len(sys.argv)>2 else 10
    solved=0; fam={}; t0=time.time(); fails=[]
    for t in T:
        prog,okk=solve(t,budget,int(sys.argv[3]) if len(sys.argv)>3 else 8)
        f=t['name'].split(' with')[0]; fam.setdefault(f,[0,0]); fam[f][1]+=1
        if prog and okk: solved+=1; fam[f][0]+=1
        else: fails.append((t['name'],prog))
    print(f'решено (верно на всех 15 примерах, искала по 8): {solved}/{len(T)} = {100*solved/len(T):.1f}%  за {time.time()-t0:.0f} с')
    print('не решено:',', '.join(f'{k} {v[1]-v[0]}/{v[1]}' for k,v in fam.items() if v[0]<v[1]))
    for n,p in fails[:40]: print('  ✗',n,'→',p)
