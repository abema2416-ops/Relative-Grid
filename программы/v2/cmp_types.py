import collections
def load(f): return {tuple(map(int,l.split(':')[0].split())):int(l.split(':')[1]) for l in open(f) if ':' in l}
for n,t in ((6,'rg66.txt'),(7,'a7.txt')):
    T=load(t); g=load(f'ug{n}.txt')
    for m,name in (('00','все трещины'),('10','только между столбиками'),('01','только внутри столбиков'),('11','без трещин')):
        P=load(f'ct{n}_{m}.txt'); d=n if False else None
        bad=[h for h,t_ in T.items() if P.get(h,99)!=t_]
        print(n,name,'wrong',len(bad), 'below truth',sum(P.get(h,99)<t_ for h,t_ in T.items()),'%.3f%%'%(100-100*len(bad)/n**n), bad[:4])
