from g3 import *
box=tuple(int(x) for x in sys.argv[1:4]); D=int(sys.argv[4]); TL=float(sys.argv[5])
one=(frozenset({(0,0,0)}),frozenset()); L=[one]; seen={one}; t0=time.time(); stat={'skipped':0}
best=collections.defaultdict(lambda:(0,None)); hist=collections.Counter()
for d in range(D):
    n=[]
    for s in L:
        if time.time()-t0>TL: break
        out=succ(s,box,stat=stat); M=len({(p[0],p[1]) for p in s[0]})
        for k in ('side','up'):
            shapes={relief(o[0]) for o in out[k]}
            if shapes:
                b=math.log2(len(shapes))/M
                if b>best[(k,M)][0]: best[(k,M)]=(b,relief(s[0]),len(shapes))
        for k in out:
            for o in out[k]:
                if o not in seen: seen.add(o); n.append(o)
    L=n; print(f'depth {d+1}: new states {len(n)}  t={time.time()-t0:.0f}s',flush=True)
R=collections.Counter(len({(p[0],p[1]) for p in c}) for c,g in seen); print('states by columns',dict(R),'skipped',stat['skipped'])
print('max log2(distinct successor reliefs)/columns, by kind and number of columns:')
for k in sorted(best): print(' ',k,round(best[k][0],3),'from',best[k][1],'n',best[k][2])
