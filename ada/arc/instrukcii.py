# Чтение инструкций, нарисованных прямо в задаче.
# Инструкция — маленький мир, который отличается от остальных: уголок с образцом, столбик пар цветов, плитка-ключ.
# Ада находит её, отделяет от поля и смотрит на каждую клетку поля сразу двумя глазами:
# что в самой клетке и что про неё говорит инструкция (перевод цвета, клетка ключа в том же месте, клетка ключа в повторе).
import time
import numpy as np
from scipy import ndimage as nd
import uroki, zrenie, vzglyad as V, duma, miry, sovet_mira as M

def keys(G):
    """Где может быть инструкция: способ → (ключ, поле, где поле) для каждой картины."""
    R = {}
    def put(name, L):
        if all(q is not None for q in L): R[name] = L
    def small(way):
        def f(g):
            z = miry.WAYS[way](g)
            if z is None or not 2 <= len(z[0]) <= 12: return None
            a = [(y1-y0)*(x1-x0) for y0, y1, x0, x1 in z[0]]; i, j = int(np.argmin(a)), int(np.argmax(a))
            if a[i] * 1.5 > a[j] or a.count(a[i]) > 1 or a.count(a[j]) > 1: return None
            k, m = z[0][i], z[0][j]; return g[k[0]:k[1], k[2]:k[3]], g[m[0]:m[1], m[2]:m[3]], m
        return f
    for w in ('комнаты между линиями', 'плиты', 'плиты и углы', 'внутри рамок', 'скопления', 'плиты на фоне', 'рамки целиком'): put(f'самый маленький мир ({w})', [small(w)(g) for g in G])
    def odd(way):
        """Ключ и поле одного размера или из двух частей."""
        def f(g):
            z = miry.WAYS[way](g)
            if z is None or len(z[0]) != 2: return None
            k, m = z[0]; return g[k[0]:k[1], k[2]:k[3]], g[m[0]:m[1], m[2]:m[3]], m
        return f
    for w in ('комнаты между линиями', 'плиты', 'плиты на фоне', 'внутри рамок'):
        put(f'первый мир ({w})', [odd(w)(g) for g in G]); q = [odd(w)(g) for g in G]
        if all(x is not None for x in q): R[f'второй мир ({w})'] = [(f_, k, None) for k, f_, _ in q]
    def whole(way):
        f = small(way); return lambda g: (lambda r: None if r is None else (r[0], g, (0, g.shape[0], 0, g.shape[1])))(f(g))
    for w in ('плиты', 'плиты на фоне', 'внутри рамок', 'комнаты между линиями'): put(f'вся картина и ключ ({w})', [whole(w)(g) for g in G])
    put('вся картина сама себе ключ', [(g, g, (0, g.shape[0], 0, g.shape[1])) for g in G])
    return R

def dictionary(k):
    """Ключ как словарь цветов."""
    D = {}
    if k.shape[1] == 2 and k.shape[0] <= 12 and k.shape[0] >= 1: D['слева→справа'] = {int(a): int(b) for a, b in k}
    if k.shape[0] == 2 and k.shape[1] <= 12: D['сверху→снизу'] = {int(a): int(b) for a, b in k.T}
    for n, m in list(D.items()): D['обратно ' + n] = {b: a for a, b in m.items()}; D['обмен ' + n] = {**m, **{b: a for a, b in m.items()}}
    return D

def legend(g):
    return M.legend(g)

def layers(k, f):
    """Что инструкция говорит про каждую клетку поля."""
    h, w = k.shape; H, W = f.shape; y, x = np.mgrid[:H, :W]; L = {}
    for n, m in {**dictionary(k), **{'пары ' + a: b for a, b in legend(k).items()}}.items():
        t = np.arange(10); 
        for a, b in m.items(): t[a] = b
        L['перевод по ключу ' + n] = t[f]
    L['ключ повтором'] = k[y % h, x % w]
    if h <= H and w <= W: L['ключ растянутый'] = k[np.minimum(y * h // H, h-1), np.minimum(x * w // W, w-1)]
    v, c = np.unique(k, return_counts=True); o = v[np.lexsort((v, -c))]
    L['главный цвет ключа'] = np.full(f.shape, o[0]); L['второй цвет ключа'] = np.full(f.shape, o[1] if len(o) > 1 else o[0]); L['редкий цвет ключа'] = np.full(f.shape, o[-1])
    z = k[k != 0]; L['цвет ключа не пустота'] = np.full(f.shape, int(np.bincount(z).argmax()) if z.size else 0)
    if k.shape == f.shape:
        L['ключ в том же месте'] = k
        for n, q in (('зеркало', k[:, ::-1]), ('переворот', k[::-1]), ('пол-оборота', k[::-1, ::-1])): L['ключ ' + n] = q
    L['#есть ли цвет клетки в ключе'] = np.isin(f, k).astype(np.int16); L['#цветов в ключе'] = np.full(f.shape, len(o)); L['#клеток в ключе'] = np.full(f.shape, min(int((k != 0).sum()), 30))
    return {a: np.asarray(b, np.int16) for a, b in L.items()}

def learn(pairs, tests, P=None, budget=24):
    """Сначала понять, где фон: он бывает любого цвета. Потом думать, будто фон — пустота."""
    s = zrenie.see(pairs, tests); R = []
    if s: R = [(n.replace('[', '[фон = пустота, ', 1), zrenie.back(f), fe) for n, f, fe in attempt(s[0], s[1], None, budget)]
    if not s or not any(q[2] >= 0.95 for q in R): R += attempt(pairs, tests, None, budget if not s else budget / 3)
    box = {}
    for a, f, fe in sorted(R, key=lambda q: -q[2]):
        o = [uroki.safe(f, t) for t in tests]
        if all(x is not None for x in o): box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a, f, fe))
    return list(box.values())

def attempt(pairs, tests, P=None, budget=50):
    n = len(pairs); G = [a for a, _ in pairs] + list(tests); R = []; t0 = time.time(); K = keys(G)
    for name, L in K.items():
        if time.time() - t0 > budget: break
        for target in ('поле', 'вся картина', 'размером с ключ'):
            if target == 'поле':
                if not all(f.shape == b.shape for (_, f, _), (_, b) in zip(L, pairs)) or name.startswith('вся картина') and name != 'вся картина сама себе ключ': continue
                F = [f for _, f, _ in L]; out = lambda i, r: r
            elif target == 'вся картина':
                if not all(a.shape == b.shape for a, b in pairs) or name == 'вся картина сама себе ключ' or any(z is None for _, _, z in L): continue
                F = G; out = lambda i, r: r
            else:
                if not all(k.shape == b.shape for (k, _, _), (_, b) in zip(L, pairs)) or name == 'вся картина сама себе ключ': continue
                L2 = [(f, k, None) for k, f, _ in L]; F = [k for k, _, _ in L]
            LL = L2 if target == 'размером с ключ' else L
            if target == 'поле' and name == 'вся картина сама себе ключ' and not any(legend(g) for g in G): continue
            look = {}
            for (k, _, _), f in zip(LL, F): look.setdefault(f.tobytes() + bytes(f.shape), layers(k, f))
            names = duma.common(F) if target != 'размером с ключ' else []
            base = duma.world_lens(names) if names else None
            def lens(g, look=look, base=base):
                e = look.get(g.tobytes() + bytes(g.shape))
                if e is None: return None
                if base:
                    v = base(g)
                    if v is None: return None
                    return v[0], {**v[1], **e}
                return g, e
            common = set.intersection(*[set(v) for v in look.values()])
            for v in look.values():
                for a in set(v) - common: del v[a]
            Q = [(f, b) for f, (_, b) in zip(F, pairs)]; T = F[n:]
            if sum(b.size for _, b in Q) > 6000 or len({f.tobytes() + bytes(f.shape) for f in F}) < len(F) and name != 'x' and any(uroki.eq(F[i], F[j]) and not uroki.eq(LL[i][0], LL[j][0]) for i in range(len(F)) for j in range(i)): continue
            try: r = duma.alarm(15, lambda: V.look_through(Q, T, f'инструкция: {name} → {target}', lens, 3, remake=lambda q: lens)) or []
            except Exception:
                r = []
                if DEBUG: import traceback; traceback.print_exc()
            for q in r[:2]:
                o = [uroki.safe(q[1], t) for t in T]
                if any(x is None for x in o): continue
                used = 'ключ' in q[0].split('):', 1)[-1] or 'пары' in q[0]; R.append((q[2], used, q[4], o, q[0]))
    R.sort(key=lambda q: (-q[0], not q[1], q[2])); box = {}
    for fe, used, lv, o, s in R:
        m = {t.tobytes() + bytes(t.shape): x for t, x in zip(tests, o)}; box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (s, lambda g, m=m: m.get(g.tobytes() + bytes(g.shape)), fe if used else fe * 0.9))
    return list(box.values())

DEBUG = False
