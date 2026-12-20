# Simplified model (no glues): state = sorted tuple of column heights.
# Actions: H) copy any subset of columns f times (f>=2);
#          V) anchored vertical stretch: subset S, anchor a>=0, factor f: h -> a+f(h-a) for h>a in S.
import itertools, sys
TARGET={2,3,7,13,19}
def acts(st):
    n=len(st); vals=sorted(set(st))
    out=set()
    if n<6:
        for k in range(1,n+1):
            for S in itertools.combinations(range(n),k):
                for kcut in range(1,max(st[i] for i in S)+1):
                  for f in (2,3):
                    new=list(st)+[min(st[i],kcut) for i in S for _ in range(f-1)]
                    if len(new)<=6: out.add((tuple(sorted(new)),('H',tuple(st[i] for i in S),kcut,f)))
    for k in range(1,n+1):
      for Si in itertools.combinations(range(n),k):
        Sv=[st[i] for i in Si]
        for a in range(0,max(Sv)):
            for f in range(2,20):
                new=[a+f*(h-a) if (i in Si and h>a) else h for i,h in enumerate(st)]
                if max(new)<=19: out.add((tuple(sorted(new)),('V',tuple(Sv),a,f)))
    return out
layer={(1,):[]}
for d in range(1,5):
    nl={}
    for st,p in layer.items():
        for ns,mv in acts(st):
            if ns not in nl: nl[ns]=p+[(mv,ns)]
    layer=nl
    hits=[(s,p) for s,p in layer.items() if set(s)-{1}==TARGET]
    print('depth',d,len(layer),'hits',len(hits))
    for s,p in hits[:3]:
        print(s); [print('  ',m,'->',ns) for m,ns in p]
    if hits: break
