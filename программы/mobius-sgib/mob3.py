import itertools, subprocess, sys
from mob2 import build, check, saws
cache = {}
def ell(path):
    xs = [p[0] for p in path]; ys = [p[1] for p in path]
    mx, my = min(xs), min(ys); W = max(xs)-mx+1; H = max(ys)-my+1; M = max(W, H)
    cells = {(x-mx, y-my) for x, y in path}
    rows = '/'.join(''.join('#' if (x, y) in cells else '.' for x in range(M)) for y in range(M-1, -1, -1))
    if rows in cache: return cache[rows]
    out = subprocess.run(['./ell', str(M), str(M), rows], capture_output=True, text=True).stdout
    v = int(out.strip().split('=')[1]); cache[rows] = v; return v
Lmax = int(sys.argv[1]); maxf = int(sys.argv[2])
best = []
for L in range(7, Lmax+1):
    for path in saws(L):
        e = None
        for nf in range(1, maxf+1):
            for pos in itertools.combinations(range(L-1), nf):
                for sg in itertools.product((1, -1), repeat=nf):
                    folds = [0]*(L-1)
                    for p_, s_ in zip(pos, sg): folds[p_] = s_
                    r = check(build(path, folds))
                    if r and r[0] == 0 and r[1] is False:
                        if e is None: e = ell(path)
                        best.append((e+nf+1, e, nf, L, path, tuple(folds)))
best.sort()
from collections import Counter
print(Counter(b[0] for b in best))
for b in best[:8]: print(b)
