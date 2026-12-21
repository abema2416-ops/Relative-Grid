# Species of solvers (author's idea): several species, each with its own time budget (10/20/30 s for all tasks),
# evolve separately; every 3 generations their best race each other, the losing species is replaced by a cross
# of the two leaders; at the end all species merge into one hybrid that races everyone on unseen tasks.
src=open('meta2.py').read().split("random.seed(0); np.random.seed(0)")[0]
exec(src)
from multiprocessing import Pool
def run_budget(args):
    cfg,tasks,seed,budget=args
    tasks=TRAIN if tasks=='TRAIN' else TEST
    random.seed(seed); np.random.seed(seed)
    tot=0.0; acc=0
    for name,f in tasks:
        left=budget-tot
        if left<1: continue          # budget spent: remaining tasks count as failed
        T,TR,TE=make(f)
        LIB.clear(); W.clear(); W.update(cfg['W'])
        t1=time.time()
        try:
            signal.alarm(max(1,int(left))); b,g=solve(T,TR,True); signal.alarm(0)
            acc+=fit(b,T,TE,TE[:,-1])
        except Exception: pass
        signal.alarm(0); tot+=time.time()-t1
    return tot,acc/len(tasks)
def sp_mut(c):
    n=copy.deepcopy(c)
    for k in list(n['W']): n['W'][k]=max(0.0,n['W'][k]*float(np.exp(np.random.normal(0,0.4))))
    for k in random.sample(list(UN)+list(BIN)+['sum','if'],2): n['W'][k]=n['W'].get(k,0)+random.choice([1,2,4])
    return n
def sp_cross(a,b):
    keys=set(a['W'])|set(b['W'])
    return {'W':{k:(a['W'].get(k,0)+b['W'].get(k,0))/2 for k in keys},'kents':[]}
vfit=lambda tot,acc,budget:acc-tot/(100*budget)   # accuracy first; among equal, the faster wins
if __name__=='__main__':
    random.seed(1); np.random.seed(1)
    BUD=[10,10,20,20,30,30]
    species=[[{'W':{},'kents':[]}]+[sp_mut({'W':{},'kents':[]}) for _ in range(2)] for _ in BUD]
    P=Pool(2); t0=time.time(); GEN=10
    for gen in range(GEN):
        jobs=[(c,'TRAIN',gen,BUD[s]) for s,sp in enumerate(species) for c in sp]
        res=P.map(run_budget,jobs); i=0; line=[]
        for s,sp in enumerate(species):
            sc=[]
            for c in sp:
                tot,acc=res[i]; i+=1; sc.append((vfit(tot,acc,BUD[s]),tot,acc,c))
            sc.sort(key=lambda z:-z[0]); best=sc[0][3]
            species[s]=[best,sp_mut(best),sp_mut(best)]
            line.append(f'{BUD[s]}с:{sc[0][2]:.0%}/{sc[0][1]:.0f}с')
        print(f'поколение {gen+1}: '+'  '.join(line)+f'   ({time.time()-t0:.0f} с)',flush=True)
        if gen%3==2:   # race of species leaders: same budget 20 s, two seeds
            jobs=[(sp[0],'TRAIN',s2,20) for sp in species for s2 in (100+gen,200+gen)]
            r=P.map(run_budget,jobs)
            race=[(sum(vfit(*r[2*s+j],20) for j in (0,1))/2,s) for s in range(len(species))]
            race.sort(reverse=True); w1,w2,lose=race[0][1],race[1][1],race[-1][1]
            species[lose]=[sp_cross(species[w1][0],species[w2][0]),sp_mut(species[w1][0]),sp_mut(species[w2][0])]
            print(f'  ГОНКА: победил вид {w1+1} ({BUD[w1]} с), второй вид {w2+1} ({BUD[w2]} с); вид {lose+1} вымер, на его месте помесь лидеров',flush=True)
    leaders=[sp[0] for sp in species]
    hyb={'W':{},'kents':[]}
    for c in leaders:
        for k,v in c['W'].items(): hyb['W'][k]=hyb['W'].get(k,0)+v/len(leaders)
    cands=[('с нуля',{'W':{},'kents':[]}),('гибрид всех видов',hyb)]+[(f'вид {s+1} ({BUD[s]} с)',c) for s,c in enumerate(leaders)]
    print('\nФИНАЛ на НОВЫХ задачах (20 с, три прогона, среднее):',flush=True)
    jobs=[(c,'TEST',sd,20) for _,c in cands for sd in (7,8,9)]
    r=P.map(run_budget,jobs)
    for k,(name,c) in enumerate(cands):
        t=sum(r[3*k+j][0] for j in range(3))/3; a=sum(r[3*k+j][1] for j in range(3))/3
        print(f'  {name}: точность {a:.0%}, время {t:.1f} с',flush=True)
    print('кирпичики гибрида:',sorted(((k,round(v,1)) for k,v in hyb['W'].items()),key=lambda z:-z[1])[:8])
