# Dispatcher of methods with certificates (author's plan).
# For a relief H: each method first checks by H's parameters whether it applies, then answers.
#  * proved classes give an exact answer at once;
#  * otherwise a lower bound LB (proved) and an attempt to build a chain of exactly LB actions:
#    if such a chain exists, LB = upper = answer (certificate: chain + bound);
#  * otherwise the general algorithm (exhaustive search, meets in the middle) with a time limit;
#  * whatever no method settles goes to the journal of hard cases with an interval [LB, UB].
# A class miner then looks through solved cases for new rules "if these parameters, then ℓ = ..."
# with zero exceptions; they become candidate classes (conjectures to prove), tested on unseen reliefs.
import time, itertools, random, math, signal
exec(open('bidir3.py').read().split('random.seed(7); n=0')[0])
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
def feats(h):
    w=len(h); M=max(h); m=min(h); d=sorted(set(h))
    runs=1+sum(1 for a,b in zip(h,h[1:]) if a!=b)
    return {'w':w,'max':M,'min':m,'distinct':len(d),'runs':runs,'ones':h.count(1),
            'mono':int(all(a<=b for a,b in zip(h,h[1:])) or all(a>=b for a,b in zip(h,h[1:]))),
            'divmax':int(all(M%x==0 for x in h)),'gcd':math.gcd(*h),'n_max':h.count(M),
            'ends_max':int(h[0]==M or h[-1]==M),'peak_inside':int(max(h[1:-1],default=0)>max(h[0],h[-1])),
            'only_two':int(len(d)==2),'steps_up':sum(1 for a,b in zip(h,h[1:]) if b>a),'steps_dn':sum(1 for a,b in zip(h,h[1:]) if b<a)}
def classes(h):
    w,M=len(h),max(h)
    if w==1 and M==1: return 0,'одна клетка'
    if len(set(h))==1 and (w==1 or M==1): return 1,'брусок-полоска'
    if len(set(h))==1: return 2,'прямоугольник (теорема о бруске)'
    return None,None
def lower(h): return int(len(h)>=2)+int(max(h)>=2)        # one stretch per axis that has length ≥ 2
EXTRA=[]   # mined candidate classes: (name, predicate, value function)
def dispatch(h,limit=5.0,use_extra=False):
    h=tuple(h); v,name=classes(h)
    if v is not None: return v,v,'класс: '+name
    if use_extra:
        for nm,p,f in EXTRA:
            if p(feats(h)): return f(feats(h)),f(feats(h)),'кандидат-класс: '+nm
    LB=lower(h)
    try:
        signal.setitimer(signal.ITIMER_REAL,limit)
        L,_=bidir(h,maxL=LB)                                  # a chain of exactly LB actions?
        if L is not None: signal.setitimer(signal.ITIMER_REAL,0); return L,L,'нижняя оценка + цепочка такой же длины'
        L,_=bidir(h,maxL=9)                                   # general algorithm: shortest chain
        signal.setitimer(signal.ITIMER_REAL,0)
        if L is not None: return L,L,'общий алгоритм (полный поиск)'
    except TO: pass
    signal.setitimer(signal.ITIMER_REAL,0)
    return LB,None,'трудный случай: только коридор'
def mine(data,min_support=15):
    atoms=[]
    for k in ['w','max','min','distinct','runs','ones','n_max','gcd','steps_up','steps_dn']:
        for c in range(0,7): atoms+= [(f'{k}={c}',lambda F,k=k,c=c:F[k]==c),(f'{k}≥{c}',lambda F,k=k,c=c:F[k]>=c)]
    for k in ['mono','divmax','ends_max','peak_inside','only_two']:
        atoms+= [(f'{k}',lambda F,k=k:F[k]==1),(f'не {k}',lambda F,k=k:F[k]==0)]
    FS=[(feats(h),l) for h,l in data]
    rules=[]
    for (n1,p1),(n2,p2) in itertools.combinations(atoms,2):
        S=[l for F,l in FS if p1(F) and p2(F)]
        if len(S)>=min_support and len(set(S))==1:
            rules.append((len(S),f'{n1} и {n2}',lambda F,p1=p1,p2=p2:p1(F) and p2(F),S[0]))
    rules.sort(key=lambda r:-r[0]); out=[]; covered=set()
    for sup,nm,p,val in rules:                          # greedy: keep rules that cover new reliefs
        cov={i for i,(F,l) in enumerate(FS) if p(F)}-covered
        if len(cov)>=min_support: out.append((nm,p,lambda F,val=val:val,sup,val)); covered|=cov
        if len(out)>=8: break
    return out
if __name__=='__main__':
    data=[]
    for fn in ('../r36.txt','../r45.txt'):
        for line in open(fn):
            a,b=line.split(':'); data.append((tuple(map(int,a.split())),int(b)))
    data=list(dict(data).items()); random.seed(1); random.shuffle(data)
    half=len(data)//2; learn,check=data[:half],data[half:half+300]
    print(f'фигур с точно известным ℓ: {len(data)} (учёба {len(learn)}, проверка {len(check)})',flush=True)
    def run(ds,extra):
        cnt={}; wrong=0; t0=time.time(); hard=[]
        for h,l in ds:
            lo,hi,how=dispatch(h,use_extra=extra); key=how.split(':')[0]+(':'+how.split(':')[1] if 'класс' in how else '')
            cnt[key]=cnt.get(key,0)+1
            if hi is not None and hi!=l: wrong+=1
            if hi is None: hard.append(h)
        return cnt,wrong,time.time()-t0,hard
    cnt,wrong,t,hard=run(check,False)
    print('\n1) ДИСПЕТЧЕР на проверочных фигурах (только доказанные методы):')
    for k,v in sorted(cnt.items(),key=lambda z:-z[1]): print(f'   {v:4d}  {k}')
    print(f'   ошибок против точной таблицы: {wrong}; трудных случаев: {len(hard)}; время {t:.1f} с',flush=True)
    t0=time.time(); ok=0
    for h,l in check:
        try:
            signal.setitimer(signal.ITIMER_REAL,5.0); L,_=bidir(h,maxL=9); signal.setitimer(signal.ITIMER_REAL,0); ok+=(L==l)
        except TO: pass
        signal.setitimer(signal.ITIMER_REAL,0)
    print(f'   для сравнения: только общий алгоритм — {time.time()-t0:.1f} с, верно {ok} из {len(check)}',flush=True)
    found=mine(learn)
    print('\n2) НОВЫЕ КАНДИДАТ-КЛАССЫ, найденные на учебных фигурах (без единого исключения):')
    for nm,p,f,sup,val in found: print(f'   если {nm} → ℓ = {val}   (подходит {sup} фигур)')
    EXTRA[:]=[(nm,p,f) for nm,p,f,_,_ in found]
    cnt,wrong,t,hard=run(check,True)
    print('\n3) ДИСПЕТЧЕР с кандидат-классами на НЕВИДАННЫХ проверочных фигурах:')
    for k,v in sorted(cnt.items(),key=lambda z:-z[1]): print(f'   {v:4d}  {k}')
    print(f'   ошибок против точной таблицы: {wrong}; время {t:.1f} с')
