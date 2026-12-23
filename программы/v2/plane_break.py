# 2D: more than 2^(l-1) distinct column lengths. Two rails patterned at once, then one is lifted and spread over the other.
import sys, itertools
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch
def prods(j):
    m=[2,3,5,7,11,13,17,19][:j]; out=[]
    for i in range(1<<j):
        v=1
        for s in range(j):
            if i>>s&1: v*=m[s]
        out.append(v)
    return m,out
def params(j):
    m,v=prods(j); p=1<<j; return m,v,p,2*p+1,2*p,max(v)+1          # X (second leg), g (block width), f (lift)
def cells(j):
    m,v,p,X,g,f=params(j); wA=2*p; wB=g*wA-X; n=0
    def st(s,G,ax,k):
        nonlocal n; r=do_stretch(s[0],s[1],G,ax,1,k); assert r is not None,('шаг недопустим',n+1); n+=1; return r
    s=st(({(0,0)},set()),{(0,0)},0,X+1)                             # 1 base row
    s=st(s,{(0,0),(X,0)},1,2)                                       # 2 two legs
    s=st(s,{(X,1)},0,wB); s=st(s,{(0,1)},0,wA)                      # 3,4 two rails at level 1
    idx={}                                                          # tooth number of a rail column (odd positions carry teeth)
    for i in range(p): idx[2*i+1]=i
    for x in range(X,X+wB):
        if (x%g)%2==1: idx[x]=(x%g)//2
    for b in range(j):                                              # j pattern steps, both rails at once
        s=st(s,{(x,y) for x,y in s[0] if y>=1 and x in idx and idx[x]>>b&1},1,m[b])
    A={(x,y) for x,y in s[0] if x<wA and (y>=1 or x==0)}
    s=st(s,A,1,f)                                                   # lift rail A through its leg
    s=st(s,{(x,y) for x,y in s[0] if x<wA and y>=f},0,g)            # spread A over B
    col={}
    for x,y in s[0]: col[x]=col.get(x,0)+1
    return n,len(set(col.values())),len(s[0])
def formula(j):                                                     # same chain, lengths column by column (no cells)
    m,v,p,X,g,f=params(j); wA=2*p; S=set()
    for x in range(X+1,g*wA):
        a=x//g; A=v[a//2] if a%2 else 1; B=v[(x%g)//2] if (x%g)%2 else 1; S.add(f*A+B)
    return j+6,len(S)
for j in (1,2): print('по клеткам: j =',j,'(действий, разных длин, клеток) =',cells(j),'| по формуле',formula(j))
for j in range(1,9):
    l,c=formula(j); print(f'действий {l}: разных длин не меньше {c}, предел гипотезы {2**(l-1)}','<-- ПРОБИТ' if c>2**(l-1) else '')
