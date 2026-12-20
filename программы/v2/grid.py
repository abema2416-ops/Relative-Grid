# Faithful port of doStretch / pieces from rbt.cpp (the grid model of the theory)
import itertools
def adj(a,b): return abs(a[0]-b[0])+abs(a[1]-b[1])==1
def do_stretch(cells, glues, G, ax, sg, f):
    a=min(sg*(p[1] if ax else p[0]) for p in G)
    R=set(cells)-set(G); nc=set(R); ng=set(); img={}
    for p in G:
        t=sg*(p[1] if ax else p[0])-a; L=[]
        for j in range(f):
            q=sg*(a+f*t+j); P=(p[0],q) if ax else (q,p[1])
            if P in R: return None
            L.append(P)
        for j in range(f-1): ng.add(tuple(sorted((L[j],L[j+1]))))
        nc.update(L); img[p]=L
    for (e1,e2) in glues:
        P=img.get(e1,[e1]); Q=img.get(e2,[e2]); anyg=False
        for x in P:
            for y in Q:
                if adj(x,y): ng.add(tuple(sorted((x,y)))); anyg=True
        if not anyg: return None
    return nc, ng
def pieces(cells, glues, ax, sg):
    lines={}
    for p in cells:
        ln=p[0] if ax else p[1]; pos=p[1] if ax else p[0]
        lines.setdefault(ln,[]).append(pos)
    out=[]
    for ln in sorted(lines):
        v=sorted(lines[ln]); cell=(lambda pos:(ln,pos)) if ax else (lambda pos:(pos,ln))
        cur=[v[0]]
        def flush(cur):
            a1,a2=sg*cur[0],sg*cur[-1]; out.append((ln,[cell(q) for q in cur],min(a1,a2),max(a1,a2)))
        for i in range(1,len(v)):
            A,B=cell(cur[-1]),cell(v[i])
            if v[i]==cur[-1]+1 and tuple(sorted((A,B))) in glues: cur.append(v[i])
            else: flush(cur); cur=[v[i]]
        flush(cur)
    return out
def options(cells,glues,ax,sg,a):
    """per piece: the cell set it contributes for anchor a (tail or whole), like rbt"""
    res=[]
    for ln,cs,u,v in pieces(cells,glues,ax,sg):
        if u<=a<=v: res.append((ln,frozenset(c for c in cs if sg*(c[1] if ax else c[0])>=a)))
        elif u>a: res.append((ln,frozenset(cs)))
    return res
def heights(cells):
    xs=sorted({p[0] for p in cells}); mx=xs[0]
    col={}
    for p in cells: col.setdefault(p[0],[]).append(p[1])
    h=[]
    for x in range(mx,max(xs)+1):
        if x not in col: return None
        ys=sorted(col[x])
        if ys!=list(range(min(ys),min(ys)+len(ys))) or min(ys)!=min(p[1] for p in cells): return None
        h.append(len(ys))
    return h
