# Lemma 3 check: every crack after a sideways step (axis x, +direction) is (A) a "roof": column a<x'<a+f at level = its old height,
# or inherited (B) from the old column x' or (C) from the source column x0 = a+(x'-a)//f.
from g3 import *
box=(3,3,4); one=(frozenset({(0,0,0)}),frozenset()); L=[one]; seen={one}
def cracks(c,g): return {(x,y,z+1) for x,y,z in c if (x,y,z+1) in c and ((x,y,z),(x,y,z+1)) not in g}
def H(c): 
    h={}
    for x,y,z in c: h[(x,y)]=h.get((x,y),0)+1
    return h
tot=roof=inh=bad=0; badex=[]
for d in range(3):
    n=[]
    for s in L:
        for k,v in succ(s,box).items():
            for o in v:
                if o not in seen: seen.add(o); n.append(o)
    L=n
print('states',len(seen),flush=True)
for s in list(seen)[:2500]:
    c,g=s; oc=cracks(c,g); h=H(c)
    for a in sorted({p[0] for p in c}):
        op=options(c,g,0,1,a); anch=[o for t,o in op if t]; rest=[o for t,o in op if not t]
        if not anch or len(anch)+len(rest)>14: continue
        for ma in range(1,1<<len(anch)):
            A=frozenset().union(*[anch[i] for i in range(len(anch)) if ma>>i&1])
            for mr in range(1<<len(rest)):
                G=A.union(*[rest[i] for i in range(len(rest)) if mr>>i&1])
                for f in range(2,box[0]+1):
                    o=do_stretch(c,g,G,0,1,f)
                    if o is None: continue
                    if max(p[0] for p in o[0])>=box[0] or relief(o[0]) is None: continue
                    for (x,y,z) in cracks(*o):
                        tot+=1; x0=a+(x-a)//f if x>a else x
                        if a<x<a+f and z==h.get((x,y),-1): roof+=1
                        elif (x,y,z) in oc or (x0,y,z) in oc: inh+=1
                        else:
                            bad+=1
                            if len(badex)<3: badex.append((relief(c),a,f,(x,y,z)))
print('cracks after sideways steps',tot,'roofs',roof,'inherited',inh,'other',bad,badex)
