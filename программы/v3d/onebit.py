# Lemma 4 check: for every state, axis, direction, anchor a, factor f:
#   number of admissible groups <= 2^(number of cells in the anchor layer).
# Also: components of the graph (cells x>=a, glues with an endpoint beyond the layer) each contain a layer cell.
from g3 import *
box=(3,3,4); one=(frozenset({(0,0,0)}),frozenset()); L=[one]; seen={one}
for d in range(3):
    n=[]
    for s in L:
        for k,v in succ(s,box).items():
            for o in v:
                if o not in seen: seen.add(o); n.append(o)
    L=n
print('states',len(seen),flush=True)
worst=0; checked=0; bad=0; compbad=0
import random; random.seed(1); S=list(seen); random.shuffle(S)
for s in S[:150]:
    c,g=s
    for ax in range(3):
        for sg in (1,-1):
            for a in sorted({sg*p[ax] for p in c}):
                layer=[p for p in c if sg*p[ax]==a]
                # component check
                beyond=[p for p in c if sg*p[ax]>=a]; par={p:p for p in beyond}
                def F(x):
                    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                    return x
                for e1,e2 in g:
                    if e1 in par and e2 in par and (sg*e1[ax]>a or sg*e2[ax]>a): par[F(e1)]=F(e2)
                roots={F(p) for p in beyond}; lr={F(p) for p in layer}
                if roots-lr: compbad+=1
                op=options(c,g,ax,sg,a); anch=[o for t,o in op if t]; rest=[o for t,o in op if not t]
                if not anch or len(anch)+len(rest)>11: continue
                for f in range(2,box[ax]+1):
                    groups=0
                    for ma in range(1,1<<len(anch)):
                        A=frozenset().union(*[anch[i] for i in range(len(anch)) if ma>>i&1])
                        for mr in range(1<<len(rest)):
                            G=A.union(*[rest[i] for i in range(len(rest)) if mr>>i&1])
                            if do_stretch(c,g,G,ax,sg,f) is not None: groups+=1
                    checked+=1
                    if groups>2**len(layer): bad+=1
                    if groups: worst=max(worst,math.log2(groups)/len(layer))
print('states tested',len(S[:150]));print('checked (state,axis,dir,anchor,f):',checked,'groups > 2^layer:',bad,'max log2(groups)/layer:',round(worst,3),'components without a layer cell:',compbad)
