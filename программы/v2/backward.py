# Is searching BACKWARD (undoing actions = compressions) narrower than forward?
# Count, for many reliefs, the admissible forward actions vs the possible "undo" steps.
import random, itertools, sys
exec(open('reduce5.py').read().rsplit('from collections import Counter',1)[0])
def relief_state(h):
    C={(x,y) for x,hx in enumerate(h) for y in range(hx)}
    G=set()
    for (x,y) in C:
        for d in ((1,0),(0,1)):
            q=(x+d[0],y+d[1])
            if q in C: G.add(tuple(sorted(((x,y),q))))
    return C,G
def forward_count(h):
    st=relief_state(h); n=0
    for x in alphabet(st):
        if apply(st,x): n+=1
    return n
def undo_steps(h):
    # predecessors (as height tuples) for the letters U, D, H, HL, T, TL
    w=len(h); out=set()
    for a in range(max(h)):
        elig=[i for i in range(w) if h[i]>a]
        for f in range(2,max(h)+1):
            ok=[i for i in elig if (h[i]-a)%f==0]
            for k in range(1,len(ok)+1):
                for S in itertools.combinations(ok,k):
                    p=list(h)
                    for i in S: p[i]=a+(h[i]-a)//f
                    out.add(('U',tuple(p)))
    for a in range(w):                       # H: columns a.. are f-fold repeats
        for f in range(2,w+1):
            n=w-a
            if n%f==0 and n//f>=1 and all(h[a+j*f+i]==h[a+j*f] for j in range(n//f) for i in range(f)):
                out.add(('H',tuple(h[:a])+tuple(h[a+j*f] for j in range(n//f))))
            n=a+1
            if n%f==0 and all(h[j*f+i]==h[j*f] for j in range(n//f) for i in range(f)):
                out.add(('HL',tuple(h[j*f] for j in range(n//f))+tuple(h[a+1:])))
    for k in range(1,max(h)):                # T: lower k rows copied; copies have height min(.,k)
        for a in range(w):
            for f in range(2,w+1):
                n=w-a
                if n%f: continue
                blocks=[h[a+j*f:a+(j+1)*f] for j in range(n//f)]
                if all(all(x==min(b[0],k) for x in b[1:]) for b in blocks) and any(b[0]>k for b in blocks):
                    out.add(('T',tuple(h[:a])+tuple(b[0] for b in blocks)))
    return out
random.seed(3); F=[]; B=[]
for _ in range(200):
    h=tuple(random.randint(1,5) for _ in range(random.randint(2,4)))
    F.append(forward_count(h)); B.append(len(undo_steps(h)))
print(f'вперёд: в среднем {sum(F)/len(F):.0f} допустимых действий из фигуры (макс {max(F)})')
print(f'назад:  в среднем {sum(B)/len(B):.1f} способов отменить действие (макс {max(B)}), без отмены вообще: {B.count(0)} из {len(B)}')
