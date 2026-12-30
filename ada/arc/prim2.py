# Дополнительные базовые действия Ады: простые операции с цветом, кусками и частями картинки.
import numpy as np

def _comps(g, diag=True):
    H, W = g.shape; seen = np.zeros(g.shape, bool); out = []
    nb = [(-1,0),(1,0),(0,-1),(0,1)] + ([(-1,-1),(-1,1),(1,-1),(1,1)] if diag else [])
    for y in range(H):
        for x in range(W):
            if seen[y, x] or g[y, x] == 0: continue
            st = [(y, x)]; seen[y, x] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a, b))
                for dy, dx in nb:
                    c, d = a+dy, b+dx
                    if 0 <= c < H and 0 <= d < W and not seen[c, d] and g[c, d] != 0: seen[c, d] = True; st.append((c, d))
            out.append(cells)
    return out

def remove_color(c): return lambda g: np.where(g == c, 0, g).astype(g.dtype) if (g == c).any() else None
def keep_color(c): return lambda g: np.where(g == c, g, 0).astype(g.dtype) if (g == c).any() else None

def denoise(g):
    r = g.copy(); hit = False
    for p in _comps(g, True):
        if len(p) == 1: r[p[0]] = 0; hit = True
    return r if hit else None

def keep_big(g):
    ps = _comps(g, True)
    if len(ps) < 2: return None
    m = max(len(p) for p in ps); big = [p for p in ps if len(p) == m]
    if len(big) != 1: return None
    r = np.zeros_like(g)
    for c in big[0]: r[c] = g[c]
    return r

def keep_small(g):
    ps = _comps(g, True)
    if len(ps) < 2: return None
    m = min(len(p) for p in ps); sm = [p for p in ps if len(p) == m]
    if len(sm) != 1: return None
    r = np.zeros_like(g)
    for c in sm[0]: r[c] = g[c]
    return r

def outline(g):
    H, W = g.shape; r = g.copy(); hit = False
    for y in range(H):
        for x in range(W):
            if g[y, x] and all(0 <= y+dy < H and 0 <= x+dx < W and g[y+dy, x+dx] for dy, dx in ((1,0),(-1,0),(0,1),(0,-1))):
                r[y, x] = 0; hit = True
    return r if hit else None

def interior(g):
    H, W = g.shape; r = np.zeros_like(g); hit = False
    for y in range(H):
        for x in range(W):
            if g[y, x] and all(0 <= y+dy < H and 0 <= x+dx < W and g[y+dy, x+dx] for dy, dx in ((1,0),(-1,0),(0,1),(0,-1))):
                r[y, x] = g[y, x]; hit = True
    return r if hit else None

def bbox_fill(g):
    r = g.copy(); hit = False
    for p in _comps(g, True):
        cols = {int(g[c]) for c in p}
        if len(cols) != 1: continue
        ys = [c[0] for c in p]; xs = [c[1] for c in p]; sub = r[min(ys):max(ys)+1, min(xs):max(xs)+1]
        if (sub == 0).any(): sub[sub == 0] = cols.pop(); hit = True
    return r if hit else None

def invert(g):
    cs = set(np.unique(g).tolist()) - {0}
    if len(cs) != 1: return None
    c = cs.pop(); return np.where(g == 0, c, 0).astype(g.dtype)

def majority(g):
    v, n = np.unique(g[g != 0], return_counts=True)
    if not len(v): return None
    return np.where(g != 0, v[np.argmax(n)], 0).astype(g.dtype)

def third(i, axis):
    def f(g):
        n = g.shape[axis]
        if n % 3: return None
        m = n // 3
        return g[i*m:(i+1)*m] if axis == 0 else g[:, i*m:(i+1)*m]
    return f

def dedup_all(g):
    r = [row for i, row in enumerate(g) if i == 0 or not np.array_equal(row, g[i-1])]
    r = np.array(r); c = [j for j in range(r.shape[1]) if j == 0 or not np.array_equal(r[:, j], r[:, j-1])]
    out = r[:, c]
    return out if out.shape != g.shape else None

EXTRA = {'denoise': denoise, 'keep_big': keep_big, 'keep_small': keep_small, 'outline': outline, 'interior': interior,
         'bbox_fill': bbox_fill, 'invert': invert, 'majority': majority, 'dedup_all': dedup_all}
for c in range(1, 10):
    EXTRA[f'del{c}'] = remove_color(c); EXTRA[f'keep{c}'] = keep_color(c)
for i in range(3):
    EXTRA[f'third_r{i}'] = third(i, 0); EXTRA[f'third_c{i}'] = third(i, 1)
