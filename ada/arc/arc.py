# Ада на ARC (Abstraction and Reasoning Corpus, ARC Prize).
# Без нейросети: перебор программ из примитивов над сетками + выученные правила (карта цветов, локальное правило 3×3,
# части по разделителям). Ответ засчитывается, только если программа совпала со ВСЕМИ учебными парами задачи.
# Запуск: python3 -I arc.py <папка с задачами .json> [секунд на задачу]
import sys, os, json, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

def A(g): return np.array(g, dtype=np.int16)

def bg_color(g):
    v, c = np.unique(g, return_counts=True); return int(v[np.argmax(c)])

def bbox(g, bg=0):
    ys, xs = np.where(g != bg)
    if len(ys) == 0: return None
    return g[ys.min():ys.max()+1, xs.min():xs.max()+1]

def objects(g, bg=0, diag=True):
    H, W = g.shape; seen = np.zeros_like(g, bool); out = []
    nb = [(-1,0),(1,0),(0,-1),(0,1)] + ([(-1,-1),(-1,1),(1,-1),(1,1)] if diag else [])
    for y in range(H):
        for x in range(W):
            if seen[y,x] or g[y,x] == bg: continue
            st = [(y,x)]; seen[y,x] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a,b))
                for dy, dx in nb:
                    c, d = a+dy, b+dx
                    if 0 <= c < H and 0 <= d < W and not seen[c,d] and g[c,d] != bg:
                        seen[c,d] = True; st.append((c,d))
            ys = [c[0] for c in cells]; xs = [c[1] for c in cells]
            sub = np.full((max(ys)-min(ys)+1, max(xs)-min(xs)+1), bg, np.int16)
            for a, b in cells: sub[a-min(ys), b-min(xs)] = g[a,b]
            out.append(dict(cells=cells, sub=sub, size=len(cells), y=min(ys), x=min(xs), colors=len(set(g[a,b] for a,b in cells))))
    return out

def gravity(g, d, bg=0):
    g = g.copy()
    k = {'down':0,'left':1,'up':2,'right':3}[d]
    r = np.rot90(g, k)
    for x in range(r.shape[1]):
        col = r[:, x]; vals = col[col != bg]
        r[:, x] = np.concatenate([np.full(len(col)-len(vals), bg), vals])
    return np.rot90(r, -k)

def fill_holes(g, c, bg=0):
    H, W = g.shape; out = g.copy(); seen = np.zeros_like(g, bool); st = []
    for y in range(H):
        for x in range(W):
            if (y in (0, H-1) or x in (0, W-1)) and g[y,x] == bg: seen[y,x] = True; st.append((y,x))
    while st:
        a, b = st.pop()
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            c2, d2 = a+dy, b+dx
            if 0 <= c2 < H and 0 <= d2 < W and not seen[c2,d2] and g[c2,d2] == bg: seen[c2,d2] = True; st.append((c2,d2))
    out[(g == bg) & ~seen] = c
    return out

def sym_complete(g, hole):
    out = g.copy()
    for t in (lambda a: a[:, ::-1], lambda a: a[::-1, :], lambda a: a.T if a.shape[0]==a.shape[1] else None, lambda a: a[::-1, ::-1]):
        m = t(out)
        if m is None or m.shape != out.shape: continue
        mask = (out == hole) & (m != hole); out[mask] = m[mask]
    return None if (out == hole).any() else out

def split_parts(g):
    """Делит сетку на части по сплошным линиям одного цвета."""
    H, W = g.shape; rows = [y for y in range(H) if len(set(g[y])) == 1]; cols = [x for x in range(W) if len(set(g[:, x])) == 1]
    for lines, axis in ((rows, 0), (cols, 1)):
        if not lines: continue
        c = g[lines[0], 0] if axis == 0 else g[0, lines[0]]
        if any((g[l, 0] if axis == 0 else g[0, l]) != c for l in lines): continue
        cuts = [-1] + lines + [H if axis == 0 else W]
        parts = [(g[a+1:b] if axis == 0 else g[:, a+1:b]) for a, b in zip(cuts, cuts[1:]) if b-a > 1]
        if len(parts) >= 2 and all(p.shape == parts[0].shape for p in parts): return parts
    # без линий: пополам
    if W % 2 == 0 and W >= 2: return [g[:, :W//2], g[:, W//2:]]
    if H % 2 == 0 and H >= 2: return [g[:H//2], g[H//2:]]
    return None

# ---------- примитивы: сетка → сетка ----------
P = {
 'id': lambda g: g,
 'rot90': lambda g: np.rot90(g, -1), 'rot180': lambda g: np.rot90(g, 2), 'rot270': lambda g: np.rot90(g, 1),
 'flipH': lambda g: g[:, ::-1], 'flipV': lambda g: g[::-1, :], 'T': lambda g: g.T, 'antiT': lambda g: np.rot90(g, 2).T,
 'crop': lambda g: bbox(g, bg_color(g)) if bbox(g, bg_color(g)) is not None else None,
 'crop0': lambda g: bbox(g, 0),
 'big_obj': lambda g: max(objects(g, bg_color(g)), key=lambda o: o['size'])['sub'] if objects(g, bg_color(g)) else None,
 'small_obj': lambda g: min(objects(g, bg_color(g)), key=lambda o: o['size'])['sub'] if objects(g, bg_color(g)) else None,
 'multicolor_obj': lambda g: max(objects(g, bg_color(g)), key=lambda o: (o['colors'], o['size']))['sub'] if objects(g, bg_color(g)) else None,
 'up2': lambda g: np.kron(g, np.ones((2,2), np.int16)), 'up3': lambda g: np.kron(g, np.ones((3,3), np.int16)),
 'down2': lambda g: g[::2, ::2] if g.shape[0] % 2 == 0 and g.shape[1] % 2 == 0 else None,
 'down3': lambda g: g[::3, ::3] if g.shape[0] % 3 == 0 and g.shape[1] % 3 == 0 else None,
 'tile2': lambda g: np.tile(g, (2,2)), 'tile3': lambda g: np.tile(g, (3,3)),
 'hmirror': lambda g: np.hstack([g, g[:, ::-1]]), 'vmirror': lambda g: np.vstack([g, g[::-1]]),
 'mirror4': lambda g: np.vstack([np.hstack([g, g[:, ::-1]]), np.hstack([g[::-1], g[::-1, ::-1]])]),
 'hdouble': lambda g: np.hstack([g, g]), 'vdouble': lambda g: np.vstack([g, g]),
 'grav_down': lambda g: gravity(g, 'down', bg_color(g)), 'grav_up': lambda g: gravity(g, 'up', bg_color(g)),
 'grav_left': lambda g: gravity(g, 'left', bg_color(g)), 'grav_right': lambda g: gravity(g, 'right', bg_color(g)),
 'uniq_rows': lambda g: np.array([r for i, r in enumerate(g) if i == 0 or not np.array_equal(r, g[i-1])]),
 'uniq_cols': lambda g: np.array([c for i, c in enumerate(g.T) if i == 0 or not np.array_equal(c, g.T[i-1])]).T,
 'top_half': lambda g: g[:g.shape[0]//2], 'bottom_half': lambda g: g[(g.shape[0]+1)//2:],
 'left_half': lambda g: g[:, :g.shape[1]//2], 'right_half': lambda g: g[:, (g.shape[1]+1)//2:],
}
for hole in range(10):
    P[f'sym{hole}'] = (lambda h: lambda g: sym_complete(g, h))(hole)
for c in range(1, 10):
    P[f'fill{c}'] = (lambda c: lambda g: fill_holes(g, c, 0))(c)

def safe(f, g):
    try:
        r = f(g)
        if r is None: return None
        r = np.asarray(r, np.int16)
        if r.ndim != 2 or r.size == 0 or r.shape[0] > 30 or r.shape[1] > 30: return None
        return r
    except Exception:
        return None

def learn_colormap(pairs):
    """Карта цветов вход→выход, одна для всех пар (для одинаковых размеров)."""
    M = {}
    for a, b in pairs:
        if a is None or a.shape != b.shape: return None
        for x, y in zip(a.ravel(), b.ravel()):
            if M.setdefault(int(x), int(y)) != int(y): return None
    return M

def apply_map(g, M):
    out = g.copy()
    for x, y in M.items(): out[g == x] = y
    return out

def local_rule(pairs, test_in, r=1):
    """Клеточное правило: выход клетки = f(окрестность (2r+1)²) — выучено таблицей по учебным парам."""
    T = {}
    def keys(g):
        H, W = g.shape; p = np.pad(g, r, constant_values=-1)
        return [(y, x, tuple(p[y:y+2*r+1, x:x+2*r+1].ravel())) for y in range(H) for x in range(W)]
    for a, b in pairs:
        if a.shape != b.shape: return None
        for y, x, k in keys(a):
            v = int(b[y, x])
            if T.setdefault(k, v) != v: return None
    out = test_in.copy()
    for y, x, k in keys(test_in):
        if k not in T: return None
        out[y, x] = T[k]
    return out

def parts_logic(pairs, test_in):
    """Части сетки, совмещённые логикой (и / или / исключающее или / не-или), с цветом ответа."""
    for op in ('and', 'or', 'xor', 'nor', 'left_not_right', 'right_not_left'):
        col = None; ok = True
        for a, b in pairs:
            ps = split_parts(a)
            if ps is None or len(ps) != 2 or ps[0].shape != b.shape: ok = False; break
            m1, m2 = ps[0] != 0, ps[1] != 0
            m = {'and': m1 & m2, 'or': m1 | m2, 'xor': m1 ^ m2, 'nor': ~(m1 | m2), 'left_not_right': m1 & ~m2, 'right_not_left': m2 & ~m1}[op]
            cs = set(b[m].ravel().tolist())
            if len(cs) > 1 or (b[~m] != 0).any(): ok = False; break
            c = cs.pop() if cs else col
            if col is not None and c is not None and c != col: ok = False; break
            col = c if c is not None else col
        if ok and col is not None:
            ps = split_parts(test_in)
            if ps is None or len(ps) != 2: continue
            m1, m2 = ps[0] != 0, ps[1] != 0
            m = {'and': m1 & m2, 'or': m1 | m2, 'xor': m1 ^ m2, 'nor': ~(m1 | m2), 'left_not_right': m1 & ~m2, 'right_not_left': m2 & ~m1}[op]
            out = np.zeros(ps[0].shape, np.int16); out[m] = col
            return out, 'части: ' + op
    return None

def const_output(pairs):
    o = pairs[0][1]
    return o if all(np.array_equal(b, o) for _, b in pairs) else None

if os.environ.get('ADA_PRIM2', '0') != '0':   # проверено: на учебных задачах прироста нет, выключено
    try:
        import prim2
        P.update(prim2.EXTRA)
    except Exception:
        pass

def solve(task, budget=10.0):
    t0 = time.time()
    pairs = [(A(p['input']), A(p['output'])) for p in task['train']]
    tests = [A(p['input']) for p in task['test']]
    cands = []  # (имя, функция(тест)->сетка)
    def add(name, fn):
        if len(cands) < 2 and name not in [c[0] for c in cands]: cands.append((name, fn))
    co = const_output(pairs)
    if co is not None: add('всегда один и тот же ответ', lambda g: co)
    if os.environ.get('ADA_UROKI', '1') != '0':
        try:
            import uroki
            seen_ans = []
            for nm, fn in uroki.learn_all(pairs, tests):
                ans = [safe(fn, t) for t in tests]
                key = b''.join(x.tobytes() + bytes(x.shape) for x in ans)
                if key in seen_ans: continue
                seen_ans.append(key); add(nm, fn)
                if len(seen_ans) >= 2: break
        except Exception:
            pass
    # основы: если сохраняются места клеток, задача — перекраска; ищем, от какого свойства зависит цвет
    if len(cands) < 2 and os.environ.get('ADA_OSNOVY', '1') != '0':
        try:
            import osnovy
            seen_ans = [c[0] for c in cands]
            for nm, fn in osnovy.learn_recolor(pairs) + osnovy.learn_recolor_cells(pairs) + osnovy.learn_additions(pairs) + osnovy.learn_move(pairs) + osnovy.learn_linecolor(pairs):
                if all(safe(fn, t) is not None for t in tests): add(nm, fn); break   # одна попытка — вторая остаётся другим методам
        except Exception:
            pass
    # зрение: если фон цветной, посмотреть на задачу так, будто фон пустой, и применить уроки и основы
    if len(cands) < 2 and os.environ.get('ADA_ZRENIE', '1') != '0':
        try:
            import zrenie, uroki, osnovy
            s_ = zrenie.see(pairs, tests)
            if s_:
                P_, T_ = s_
                for nm, fn in uroki.learn_all(P_, T_) + osnovy.learn_recolor(P_) + osnovy.learn_recolor_cells(P_) + osnovy.learn_additions(P_) + osnovy.learn_move(P_):
                    g_ = zrenie.back(fn)
                    if uroki.fits(g_, pairs) and all(safe(g_, t) is not None for t in tests): add('зрение (фон = пустота) → ' + nm, g_); break
        except Exception:
            pass
    # быстрые преобразования: цепочки до трёх шагов, но одинаковые результаты считаются одним состоянием
    def chain(c):
        def f(g):
            r = g
            for n in c:
                r = safe(P[n], r)
                if r is None: return None
            return r
        return f
    def check(combo, outs):
        if all(o.shape == b.shape and np.array_equal(o, b) for o, (_, b) in zip(outs, pairs)):
            add(' → '.join(combo), chain(combo)); return
        if all(o.shape == b.shape for o, (_, b) in zip(outs, pairs)):
            M = learn_colormap([(o, b) for o, (_, b) in zip(outs, pairs)])
            if M and any(k != v for k, v in M.items()):
                add(' → '.join(combo) + ' → карта цветов', (lambda f, M: lambda g: (lambda r: apply_map(r, M) if r is not None else None)(f(g)))(chain(combo), M))
    def key(outs): return b''.join(o.tobytes() + bytes(o.shape) for o in outs)
    ins = [a for a, _ in pairs]
    seen = {key(ins)}; layer = [((), ins)]
    for depth in (1, 2, 3):
        nxt = []
        for combo0, st in layer:
            for n in P:
                if time.time()-t0 > budget * (0.5 if depth < 3 else 0.45) or len(cands) >= 2: break
                outs = [safe(P[n], s_) for s_ in st]
                if any(o is None or o.size == 0 or o.shape[0] > 30 or o.shape[1] > 30 for o in outs): continue
                k = key(outs)
                if k in seen: continue
                seen.add(k); combo = combo0 + (n,)
                check(combo, outs)
                if depth < 3: nxt.append((combo, outs))
        layer = nxt
    if len(cands) < 2:
        for r in (1, 2):
            if all(local_rule(pairs, t, r) is not None for t in tests):
                # проверка «на выброс одной пары»: правило, выученное без пары, должно предсказать её
                loo = all((lambda rest, a, b: (lambda o: o is not None and np.array_equal(o, b))(local_rule(rest, a, r)))(pairs[:i]+pairs[i+1:], *pairs[i]) for i in range(len(pairs))) if len(pairs) > 1 else False
                if loo: add(f'клеточное правило {2*r+1}×{2*r+1}', (lambda r: lambda g: local_rule(pairs, g, r))(r)); break
    if len(cands) < 2:
        try:
            from poligon import poligon
            for nm, fn in poligon(pairs, tests): add(nm, fn)
        except Exception as e:
            pass
    if len(cands) < 2:
        try:
            from sistema import sistema
            for nm, fn in sistema(pairs, tests): add(nm, fn)
        except Exception as e:
            pass
    if len(cands) < 2:
        pl = [parts_logic(pairs, t) for t in tests]
        if all(p is not None for p in pl):
            nm = pl[0][1]; add(nm, lambda g: parts_logic(pairs, g)[0])
    # композиция: сначала простое действие, потом урок или основа на результате (только в пустую попытку)
    if len(cands) < 2 and os.environ.get('ADA_KOMPOZ', '1') != '0':
        try:
            import uroki, osnovy
            t1 = time.time()
            for pn, pf in P.items():
                if time.time() - t1 > budget or len(cands) >= 2: break
                if pn == 'id': continue
                pp = [(safe(pf, a), b) for a, b in pairs]; pt = [safe(pf, x) for x in tests]
                if any(x is None for x, _ in pp) or any(x is None for x in pt): continue
                if all(np.array_equal(x, a) for (x, _), (a, _) in zip(pp, pairs)): continue
                c = uroki.learn_all(pp, pt) + [(nm, fn) for nm, fn in osnovy.learn_recolor(pp) + osnovy.learn_recolor_cells(pp) + osnovy.learn_additions(pp)
                                                if uroki.fits(fn, pp) and all(safe(fn, x) is not None for x in pt)]
                if c:
                    nm, fn = c[0]
                    add(f'{pn} → {nm}', (lambda pf, fn: lambda g: (lambda r: safe(fn, r) if r is not None else None)(safe(pf, g)))(pf, fn))
        except Exception:
            pass
    preds = []
    for name, fn in cands:
        outs = [safe(fn, t) for t in tests]
        if all(o is not None for o in outs): preds.append((name, [o.tolist() for o in outs]))
    return preds

LEARN = False
def main():
    global LEARN
    LEARN = len(sys.argv) > 3 and sys.argv[3] == 'учиться'
    folder = sys.argv[1]; budget = float(sys.argv[2]) if len(sys.argv) > 2 else 10
    files = sorted(f for f in os.listdir(folder) if f.endswith('.json'))
    s1 = s2 = 0; log = []; t0 = time.time()
    for f in files:
        task = json.load(open(os.path.join(folder, f)))
        sols = [t.get('output') for t in task['test']]
        try: preds = solve(task, budget)
        except Exception as e: preds = []
        if LEARN and preds:
            import biblioteka as BL
            nm = preds[0][0].split(' (')[0]
            BL.record(BL.LIB, [x.strip() for x in nm.split(' → ') if x.strip() and x.strip() != 'карта цветов'])
            BL.save(BL.LIB)
        ok = [all(p == s for p, s in zip(pr, sols)) for _, pr in preds]
        a1 = bool(ok[:1]) and ok[0]; a2 = any(ok[:2])
        s1 += a1; s2 += a2
        try:
            import osnovy
            rz = osnovy.razbor([(A(p['input']), A(p['output'])) for p in task['train']])
        except Exception:
            rz = []
        log.append(dict(task=f, решено_с_1=a1, решено_с_2=a2, программы=[n for n, _ in preds], разбор=rz))
    n = len(files)
    print(f'{folder}: с первой попытки {s1}/{n} = {100*s1/n:.1f}%, с двух попыток {s2}/{n} = {100*s2/n:.1f}%, время {time.time()-t0:.0f} с')
    json.dump(log, open(os.path.basename(folder.rstrip('/'))+'_result.json', 'w'), ensure_ascii=False, indent=0)

if __name__ == '__main__':
    main()
