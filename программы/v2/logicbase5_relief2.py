exec(open('logicbase5.py').read().split("if __name__=='__main__':")[0])
A=np.load('eql_data2.npy'); r=np.random.default_rng(42); idx=r.permutation(len(A)); c=int(.8*len(A))
names=['w','D','R','E','maxh','turns','divp','ones','tall','blocks','steps','edge','mono','gcd']
T=Task(names,A); TR,TE=A[idx[:c]],A[idx[c:]]
base=np.mean((np.where(TE[:,0]>1,1,0)+TE[:,2])==TE[:,-1])
import random as _r
results=[]
for run in range(5):
    def solve_seed(s):
        LIB.clear(); W.clear(); random.seed(s); np.random.seed(s)
        y=TR[:,-1]; best=None
        for rr in range(3):
            P=evolve(T,TR,y); b=P[0]
            if best is None or score(b,T,TR,y)>score(best,T,TR,y): best=b
            top=P[:20]
            cnt=collections.Counter(s2 for t in top for _,s2 in subtrees(t) if isinstance(s2,tuple) and 3<=size(s2)<=7)
            for s2,cc in cnt.most_common(2):
                if cc>=3 and s2 not in LIB.values(): LIB[f'N{len(LIB)+1}']=s2
        for cc in range(3):
            res=y-ev(best,T,TR)
            if np.all(np.abs(res)<0.5): break
            fix=evolve(T,TR,res,gens=60)[0]; cand=('+',best,fix)
            if score(cand,T,TR,y)>score(best,T,TR,y): best=cand
        return expand(best)
    b=solve_seed(100+run); LIB.clear()
    tr=fit(b,T,TR,TR[:,-1]); te=fit(b,T,TE,TE[:,-1])
    results.append((tr,te,b)); print(f'прогон {run+1}: учебные {tr:.1%}, невиданные {te:.1%} | {show(b)}',flush=True)
best=max(results,key=lambda z:z[0])
print(f'\nВЫБРАН по учебным: невиданные {best[1]:.1%} (старая [w≥2]+R — {base:.1%}) | формула: {show(best[2])}')
