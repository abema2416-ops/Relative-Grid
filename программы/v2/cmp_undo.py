import collections,sys
def load(f): return {tuple(map(int,l.split(':')[0].split())):int(l.split(':')[1]) for l in open(f) if ':' in l}
pre=sys.argv[1]
for n,t in ((4,'rg_4_4_4.txt'),(5,'rg_5_5_5.txt'),(6,'rg66.txt'),(7,'a7.txt')):
    T=load(t); P=load(f'{pre}{n}.txt'); assert len(P)==n**n,(n,len(P))
    c=collections.Counter()
    for h,p in P.items():
        t_=T.get(h,5); c[(t_,min(p,5) if n==7 else p)]+=1
    ok=sum(v for (a,b),v in c.items() if a==b); print(n,len(P),'exact %.3f%%'%(100*ok/len(P)),{k:v for k,v in c.items() if k[0]!=k[1]}, 'pred dist',sorted(collections.Counter(P.values()).items()))
