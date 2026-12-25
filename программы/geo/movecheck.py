# Move-level check (exact when every body uses one of its shortest routes and nothing else).
# Each body: start cell, home set, chosen shortest route = list of moves (each move: new shape, swept cells).
# Rules: move m of body i sweeps
#   - j's START (and that cell is gone after j's first move)  ->  j.move1 before m
#   - j's HOME                                               ->  m before j.last
#   - j's middle shape                                       ->  not allowed in a design (reported)
# Feasible order exists  <=>  the move graph (plus each body's own order) has no cycle.
import itertools
from body3 import routes
def route_moves(start,home,box):
    d,rs=routes(start,home,box)
    out=[]
    for path,_ in rs:
        prev=frozenset({start}); mv=[]
        for sh in path:
            # swept cells of this single move = union over cells of the segment between old and new places
            sw=set()
            for c in prev|sh: sw.add(c)
            # fill straight segments along the axis that changed
            ax=[k for k in range(3) if len({c[k] for c in prev|sh})>len({c[k] for c in prev})][0] if len(sh)!=len(prev) or True else 0
            rows={}
            for c in prev|sh:
                key=tuple(c[k] for k in range(3) if k!=ax); rows.setdefault(key,[]).append(c[ax])
            for key,v in rows.items():
                for p in range(min(v),max(v)+1):
                    cc=list(key); cc.insert(ax,p); sw.add(tuple(cc))
            mv.append((sh,frozenset(sw))); prev=sh
        out.append(mv)
    return out
def feasible(bodies,choice):
    # bodies: list of (start, home, routes); choice: index of route per body
    nodes=[(i,k) for i,b in enumerate(bodies) for k in range(len(b[2][choice[i]]))]
    E=[((i,k),(i,k+1)) for i,b in enumerate(bodies) for k in range(len(b[2][choice[i]])-1)]
    bad=[]
    for i,(s,h,R) in enumerate(bodies):
        for k,(sh,sw) in enumerate(R[choice[i]]):
            for j,(s2,h2,R2) in enumerate(bodies):
                if j==i: continue
                mids=[m[0] for m in R2[choice[j]][:-1]]
                last=len(R2[choice[j]])-1
                if s2 in sw: E.append(((j,0),(i,k)))
                if sw & h2: E.append(((i,k),(j,last)))
                if any(sw & m for m in mids): bad.append((i,k,j))
    g={}
    for a,b in E: g.setdefault(a,[]).append(b)
    col={}
    def cyc(u):
        col[u]=1
        for w in g.get(u,[]):
            if col.get(w)==1 or (col.get(w) is None and cyc(w)): return True
        col[u]=2; return False
    return (not any(col.get(u) is None and cyc(u) for u in nodes)), bad
