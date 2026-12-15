import itertools
CYC = {0: (1, 2), 1: (2, 0), 2: (0, 1)}
def rot(points, p0, d, k):
    ax = [i for i in range(3) if d[i]][0]
    if d[ax] < 0: k = -k
    k %= 4; u, w = CYC[ax]; out = []
    for p in points:
        q = [p[i]-p0[i] for i in range(3)]
        for _ in range(k):
            q[u], q[w] = -q[w], q[u]
        out.append(tuple(q[i]+p0[i] for i in range(3)))
    return out
def build(path, folds):
    sq = [[(x, y, 0), (x+1, y, 0), (x+1, y+1, 0), (x, y+1, 0)] for (x, y) in path]
    for k, th in enumerate(folds):
        if th == 0: continue
        E = sorted(set(sq[k]) & set(sq[k+1])); p, q = E
        d = tuple(q[i]-p[i] for i in range(3))
        for j in range(k+1, len(sq)): sq[j] = rot(sq[j], p, d, th)
    return sq
def edges(s): return [frozenset((s[i], s[(i+1) % 4])) for i in range(4)]
def check(sq):
    n = len(sq)
    if len({frozenset(s) for s in sq}) != n: return None
    glue = {}
    for i in range(n):
        j = (i+1) % n; E = set(edges(sq[i])) & set(edges(sq[j]))
        if len(E) != 1: return None
        glue[(i, j)] = E.pop()
    gl = set(glue.values())
    if len(gl) != n: return None
    cnt = {}
    for s in sq:
        for E in edges(s): cnt[E] = cnt.get(E, 0)+1
    for E, c in cnt.items():
        if c > 2 or (c == 2 and E not in gl): return None
    pts = {}
    for i, s in enumerate(sq):
        for p in s: pts.setdefault(p, []).append(i)
    for p, ss in pts.items():
        par = {s: s for s in ss}
        def f(x):
            while par[x] != x: x = par[x]
            return x
        for (a, b), E in glue.items():
            if p in E: par[f(a)] = f(b)
        if len({f(s) for s in ss}) != 1: return None
    V = len(pts); chi = V - 3*n + n
    def de(vs): return {(vs[i], vs[(i+1) % 4]) for i in range(4)}
    o = [None]*n; o[0] = sq[0]
    for i in range(n):
        j = (i+1) % n; E = tuple(glue[(i, j)])
        x, y = (E if (E[0], E[1]) in de(o[i]) else (E[1], E[0]))
        ob = sq[j] if (y, x) in de(sq[j]) else sq[j][::-1]
        if j == 0: return chi, de(ob) == de(o[0])
        o[j] = ob
def saws(L):
    # self-avoiding paths starting (0,0)->(1,0), no non-consecutive edge-adjacency
    res = []
    def rec(p):
        if len(p) == L: res.append(list(p)); return
        x, y = p[-1]
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q = (x+dx, y+dy)
            if q in p: continue
            if any(abs(q[0]-r[0])+abs(q[1]-r[1]) == 1 for r in p[:-1]): continue
            p.append(q); rec(p); p.pop()
    rec([(0,0),(1,0)]); return res
if __name__ == '__main__':
    import sys
    Lmax = int(sys.argv[1])
    for L in range(5, Lmax+1):
        found = {}
        for path in saws(L):
            for folds in itertools.product((0, 1, -1), repeat=L-1):
                r = check(build(path, folds))
                if r and r[0] == 0 and r[1] is False:
                    nf = sum(1 for f in folds if f)
                    found.setdefault(nf, []).append((path, folds))
        print(L, {k: len(v) for k, v in sorted(found.items())})
        for k in sorted(found)[:1]:
            for path, folds in found[k][:3]: print('  ', path, folds)
