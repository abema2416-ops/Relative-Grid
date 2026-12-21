# Search from both ends: forward from one cell (faithful model), backward from the target by undoing actions
# (on heights), meet in the middle; every meeting is replayed forward in the faithful model (P3, P5).
import time, itertools, random
exec(open('backward.py').read().split('random.seed(3)')[0])
def shortest(target_cells, maxd):
    start=({(0,0)},set()); lvl=[start]; seen={key(start)}
    for d in range(1,maxd+1):
        nl=[]
        for st in lvl:
            for x in alphabet(st):
                r=apply(st,x)
                if not r: continue
                k=key(r)
                if k in seen: continue
                seen.add(k)
                if frozenset(r[0])==target_cells: return d
                nl.append(r)
        lvl=nl
    return None
def undo_with_letters(h):
    w=len(h); out=[]
    for a in range(max(h)):
        elig=[i for i in range(w) if h[i]>a]
        for f in range(2,max(h)+1):
            ok=[i for i in elig if (h[i]-a)%f==0]
            for k in range(1,len(ok)+1):
                for S in itertools.combinations(ok,k):
                    p=list(h)
                    for i in S: p[i]=a+(h[i]-a)//f
                    if any(p[i]>a for i in S): out.append((tuple(p),('U',frozenset(S),a,f)))
    for a in range(w):
        for f in range(2,w+1):
            n=w-a
            if n%f==0 and all(h[a+j*f+i]==h[a+j*f] for j in range(n//f) for i in range(f)):
                out.append((tuple(h[:a])+tuple(h[a+j*f] for j in range(n//f)),('H',a,f)))
            n=a+1
            if n%f==0 and all(h[j*f+i]==h[j*f] for j in range(n//f) for i in range(f)):
                p=tuple(h[j*f] for j in range(n//f))+tuple(h[a+1:]); out.append((p,('HL',n//f-1,f)))
    for k in range(1,max(h)):
        for a in range(w):
            for f in range(2,w+1):
                n=w-a
                if n%f: continue
                blocks=[h[a+j*f:a+(j+1)*f] for j in range(n//f)]
                if all(all(x==min(b[0],k) for x in b[1:]) for b in blocks) and any(b[0]>k for b in blocks):
                    out.append((tuple(h[:a])+tuple(b[0] for b in blocks),('T',a,k,f)))
    return out

_undo_base=undo_with_letters
def undo_with_letters(h):
    out=list(_undo_base(h)); w=len(h)
    # TL: mirror of T
    rh=tuple(reversed(h))
    for p,letter in _undo_base(rh):
        if letter[0]=='T':
            _,a,k,f=letter; pr=tuple(reversed(p)); n=w-a           # block count n//f; anchor in predecessor
            out.append((pr,('TL',len(pr)-1-a,k,f)))
    # D: whole relief downward, h' = f*min(h,m) + max(h-m,0)
    for m in range(1,max(h)+1):
        for f in range(2,max(h)+1):
            p=[]
            for x in h:
                if x<=f*m:
                    if x%f: p=None; break
                    p.append(x//f)
                else: p.append(x-(f-1)*m)
            if p and tuple(p)!=h and max(p)>=m:
                out.append((tuple(p),('D',frozenset(range(w)),m-1,f)))
    return out

def bidir(target_h, maxL=7):
    tcells=frozenset((x,y) for x,hx in enumerate(target_h) for y in range(hx))
    start=({(0,0)},set())
    F=[{(1,):[(start,[])]}]                      # forward layers: heights -> list of (state, word)
    B=[{tuple(target_h):[[]]}]                   # backward layers: heights -> list of words (to replay forward)
    seenF={key(start)}; seenB={tuple(target_h)}
    def grow_F():
        nl={}
        for hs,lst in F[-1].items():
            for st,wd in lst:
                for x in alphabet(st):
                    r=apply(st,x)
                    if not r: continue
                    k=key(r)
                    if k in seenF: continue
                    seenF.add(k); hh=heights(r[0])
                    if hh is None: continue
                    nl.setdefault(tuple(hh),[]).append((r,wd+[x]))
        F.append(nl)
    def grow_B():
        nl={}
        for hs,wds in B[-1].items():
            for p,letter in undo_with_letters(hs):
                if p in seenB: continue
                seenB.add(p); nl.setdefault(p,[]).extend([[letter]+wd for wd in wds[:3]])
        B.append(nl)
    for L in range(1,maxL+1):
      for d1 in range(0,L+1):
        d2=L-d1
        while len(F)<=d1: grow_F()
        while len(B)<=d2: grow_B()
        for hs,wds in B[d2].items():
              for st,wf in F[d1].get(hs,[]):
                  for wb in wds:
                      s=st
                      for x in wb:
                          s=apply(s,x)
                          if s is None: break
                      if s and frozenset(s[0])==tcells: return L, wf+wb
    return None,None
random.seed(7); n=0; rows=[]
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    n+=1
    l=exact[tuple(hs)]
    t0=time.time(); d,_=bidir(hs); t1=time.time()-t0
    t0=time.time(); g=shortest(frozenset(st[0]),l); t2=time.time()-t0
    rows.append((hs,l,d,t1,g,t2)); print(f'{hs}: ℓ={l}  с двух концов {d} за {t1:.2f} с;  большое окно {g} за {t2:.2f} с', flush=True)
ok=sum(1 for r in rows if r[2]==r[1]); print(f'с двух концов нашёл точное ℓ: {ok} из {len(rows)}; суммарно {sum(r[3] for r in rows):.1f} с против {sum(r[5] for r in rows):.1f} с')
