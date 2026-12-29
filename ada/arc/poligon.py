# Полигон Ады для ARC: наблюдатель → помощник с идеями → проверка на мини-мире (учебные пары и их варианты).
# Наблюдатель смотрит, что изменилось между входом и выходом. Помощник по наблюдениям предлагает гипотезы
# про объекты (выбрать, перекрасить, сдвинуть, дорисовать лучи, убрать шум...). Гипотеза принимается, только если
# она верна на всех учебных парах; из нескольких верных первой идёт та, что устойчива на вариантах мира
# (повёрнутых и отражённых копиях пар) — так отсеивается случайное совпадение.
import numpy as np
from arc import A, bg_color, objects, safe

def observe(pairs):
    O = {}
    O['same_shape'] = all(a.shape == b.shape for a, b in pairs)
    O['smaller'] = all(b.size < a.size for a, b in pairs)
    O['bg'] = bg_color(pairs[0][0])
    O['new_colors'] = set().union(*[set(np.unique(b)) - set(np.unique(a)) for a, b in pairs])
    if O['same_shape']:
        O['only_recolor'] = all(((a != O['bg']) == (b != O['bg'])).all() for a, b in pairs)
        O['only_added'] = all(((a != b) <= (a == O['bg'])).all() for a, b in pairs)
        O['only_removed'] = all(((a != b) <= (b == O['bg'])).all() for a, b in pairs)
    return O

# ---------- признаки объекта ----------
def shape_key(o):
    return tuple(map(tuple, (o['sub'] != -999) & (o['sub'] != o.get('bgc', 0))))

def obj_props(o, g, objs):
    H, W = g.shape; ys = [c[0] for c in o['cells']]; xs = [c[1] for c in o['cells']]
    sizes = sorted(set(p['size'] for p in objs))
    cols = [int(g[c]) for c in o['cells']]; main = max(set(cols), key=cols.count)
    same_shape = sum(1 for p in objs if p['sub'].shape == o['sub'].shape and ((p['sub'] != 0) == (o['sub'] != 0)).all())
    same_col = sum(1 for p in objs if max(set(int(g[c]) for c in p['cells']), key=[int(g[c]) for c in p['cells']].count) == main)
    return {
        'size': o['size'], 'size_rank': sizes.index(o['size']), 'size_rank_desc': len(sizes)-1-sizes.index(o['size']),
        'is_largest': o['size'] == sizes[-1], 'is_smallest': o['size'] == sizes[0],
        'color': main, 'touch_border': min(ys) == 0 or min(xs) == 0 or max(ys) == H-1 or max(xs) == W-1,
        'unique_shape': same_shape == 1, 'unique_color': same_col == 1, 'is_rect': o['size'] == o['sub'].size,
        'height': o['sub'].shape[0], 'width': o['sub'].shape[1], 'n_colors': o['colors'],
        'has_hole': bool(((o['sub'] == 0)).any()) and o['sub'].shape[0] > 2 and o['sub'].shape[1] > 2,
    }

SELECT = ['is_largest', 'is_smallest', 'unique_shape', 'unique_color', 'touch_border', 'is_rect', 'has_hole']

# ---------- гипотезы ----------
def hyp_select(pairs):
    """Выход = вырезанный объект, выбранный по признаку."""
    out = []
    for diag in (True, False):
        for crit in SELECT + ['not_' + s for s in SELECT] + ['max_colors']:
            def f(g, crit=crit, diag=diag):
                bg = bg_color(g); objs = objects(g, bg, diag)
                if not objs: return None
                P = [obj_props(o, g, objs) for o in objs]
                if crit == 'max_colors':
                    m = max(p['n_colors'] for p in P); c = [o for o, p in zip(objs, P) if p['n_colors'] == m]
                elif crit.startswith('not_'):
                    c = [o for o, p in zip(objs, P) if not p[crit[4:]]]
                else:
                    c = [o for o, p in zip(objs, P) if p[crit]]
                return c[0]['sub'] if len(c) == 1 else None
            out.append((f'выбрать объект: {crit}' + ('' if diag else ' (без диагоналей)'), f))
    return out

def hyp_recolor(pairs):
    """Каждый объект перекрашивается в цвет, который зависит от его признака (выучено по парам)."""
    out = []
    for prop in ['size', 'size_rank', 'size_rank_desc', 'is_largest', 'is_smallest', 'touch_border', 'unique_shape', 'is_rect', 'height', 'width', 'has_hole', 'color']:
        M = {}; ok = True
        for a, b in pairs:
            if a.shape != b.shape: ok = False; break
            bg = bg_color(a); objs = objects(a, bg, True)
            for o in objs:
                p = obj_props(o, a, objs)[prop]; cs = set(int(b[c]) for c in o['cells'])
                if len(cs) != 1: ok = False; break
                c = cs.pop()
                if M.setdefault(p, c) != c: ok = False; break
            if not ok: break
            # всё вне объектов не меняется
            mask = np.zeros(a.shape, bool)
            for o in objs:
                for c in o['cells']: mask[c] = True
            if (a[~mask] != b[~mask]).any(): ok = False; break
        if not ok or len(set(M.values())) < 2 and all(k == v for k, v in M.items()): continue
        def f(g, prop=prop, M=dict(M)):
            bg = bg_color(g); objs = objects(g, bg, True); r = g.copy()
            for o in objs:
                p = obj_props(o, g, objs)[prop]
                if p not in M: return None
                for c in o['cells']: r[c] = M[p]
            return r
        out.append((f'перекрасить объекты по признаку «{prop}»', f))
    return out

def hyp_denoise(pairs):
    out = []
    for k in (1, 2, 3):
        def f(g, k=k):
            bg = bg_color(g); r = g.copy()
            for o in objects(g, bg, False):
                if o['size'] <= k:
                    for c in o['cells']: r[c] = bg
            return r
        out.append((f'убрать шум: объекты до {k} клеток', f))
    return out

def hyp_rays(pairs):
    """Из каждой точки цвета c — луч до края в направлении d."""
    out = []
    dirs = {'вверх': (-1, 0), 'вниз': (1, 0), 'влево': (0, -1), 'вправо': (0, 1)}
    for combo in [('вверх',), ('вниз',), ('влево',), ('вправо',), ('вверх', 'вниз'), ('влево', 'вправо'), ('вверх', 'вниз', 'влево', 'вправо')]:
        for stop in (False, True):
            def f(g, combo=combo, stop=stop):
                bg = bg_color(g); r = g.copy(); H, W = g.shape
                for y in range(H):
                    for x in range(W):
                        if g[y, x] == bg: continue
                        for d in combo:
                            dy, dx = dirs[d]; a, b = y+dy, x+dx
                            while 0 <= a < H and 0 <= b < W:
                                if g[a, b] != bg:
                                    if stop: break
                                else: r[a, b] = g[y, x]
                                a += dy; b += dx
                return r
            out.append((f'лучи {"+".join(combo)}' + (' до препятствия' if stop else ''), f))
    return out

def hyp_move(pairs):
    """Объекты сдвигаются целиком (по одному вектору или до стены)."""
    out = []
    for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
        def f(g, dy=dy, dx=dx):
            bg = bg_color(g); H, W = g.shape; objs = objects(g, bg, True); r = np.full_like(g, bg)
            occ = np.zeros(g.shape, bool)
            order = sorted(objs, key=lambda o: -(max(c[0] for c in o['cells'])*dy + max(c[1] for c in o['cells'])*dx))
            for o in order:
                cells = o['cells']; k = 0
                while all(0 <= c[0]+(k+1)*dy < H and 0 <= c[1]+(k+1)*dx < W and not occ[c[0]+(k+1)*dy, c[1]+(k+1)*dx] for c in cells): k += 1
                for c in cells: r[c[0]+k*dy, c[1]+k*dx] = g[c]; occ[c[0]+k*dy, c[1]+k*dx] = True
            return r
        out.append((f'объекты падают {(dy,dx)} до стены', f))
    return out

def hyp_bbox_fill(pairs):
    out = []
    for c in range(10):
        def f(g, c=c):
            bg = bg_color(g); r = g.copy()
            for o in objects(g, bg, True):
                ys = [p[0] for p in o['cells']]; xs = [p[1] for p in o['cells']]
                sub = r[min(ys):max(ys)+1, min(xs):max(xs)+1]; sub[sub == bg] = c
            return r
        out.append((f'залить рамку объекта цветом {c}', f))
        def g2(g, c=c):
            bg = bg_color(g); r = g.copy()
            for o in objects(g, bg, True):
                S = set(o['cells'])
                for (y, x) in o['cells']:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            a, b = y+dy, x+dx
                            if 0 <= a < g.shape[0] and 0 <= b < g.shape[1] and g[a, b] == bg: r[a, b] = c
            return r
        out.append((f'обвести объекты цветом {c}', g2))
    return out

def hyp_count(pairs):
    """Выход — полоска или квадрат, размер которого = число объектов."""
    out = []
    for kind in ('row', 'col'):
        def f(g, kind=kind):
            bg = bg_color(g); objs = objects(g, bg, True)
            if not objs: return None
            cols = [max(set(int(g[c]) for c in o['cells']), key=[int(g[c]) for c in o['cells']].count) for o in objs]
            c = max(set(cols), key=cols.count); n = len(objs)
            return np.full((1, n) if kind == 'row' else (n, 1), c, np.int16)
        out.append((f'посчитать объекты ({kind})', f))
    return out

IDEAS = [hyp_select, hyp_recolor, hyp_denoise, hyp_rays, hyp_move, hyp_bbox_fill, hyp_count]

def variants(pairs):
    """Мини-мир: те же пары, повёрнутые и отражённые."""
    T = [lambda g: np.rot90(g, 1), lambda g: g[:, ::-1], lambda g: g[::-1, :], lambda g: g.T]
    return [[(t(a), t(b)) for a, b in pairs] for t in T]

def poligon(pairs, tests):
    O = observe(pairs); found = []
    for idea in IDEAS:
        if idea in (hyp_recolor, hyp_denoise, hyp_rays, hyp_move, hyp_bbox_fill) and not O['same_shape']: continue
        if idea in (hyp_select, hyp_count) and O['same_shape']: continue
        for name, f in idea(pairs):
            outs = [safe(f, a) for a, _ in pairs]
            if all(o is not None and o.shape == b.shape and np.array_equal(o, b) for o, (_, b) in zip(outs, pairs)):
                # устойчивость на вариантах мира: сколько повёрнутых миров гипотеза тоже объясняет
                rob = sum(all((lambda o: o is not None and o.shape == b.shape and np.array_equal(o, b))(safe(f, a)) for a, b in V) for V in variants(pairs))
                if all(safe(f, t) is not None for t in tests): found.append((rob, name, f))
    found.sort(key=lambda x: -x[0])
    return [(f'{n} (полигон: устойчива в {r}/4 вариантах мира)', f) for r, n, f in found[:2]]

# ======== РАСШИРЕНИЕ: больше идей и цепочки идей (абстрактное мышление) ========
from arc import P as GP, split_parts, learn_colormap, apply_map

def hyp_period(pairs):
    """Узор повторяется; испорченные клетки (одного «шумового» цвета) восстанавливаются по периоду."""
    out = []
    for noise in range(10):
        def f(g, noise=noise):
            H, W = g.shape
            if not (g == noise).any(): return None
            for py in range(1, H+1):
                for px in range(1, W+1):
                    if py*px >= H*W or (py == H and px == W): continue
                    T = {}; ok = True
                    for y in range(H):
                        for x in range(W):
                            v = g[y, x]
                            if v == noise: continue
                            k = (y % py, x % px)
                            if T.setdefault(k, v) != v: ok = False; break
                        if not ok: break
                    if ok and len(T) == py*px:
                        r = g.copy()
                        for y in range(H):
                            for x in range(W):
                                if r[y, x] == noise: r[y, x] = T[(y % py, x % px)]
                        return r
            return None
        out.append((f'восстановить повторяющийся узор (шум — цвет {noise})', f))
        def f2(g, noise=noise):
            r = f(g)
            if r is None: return None
            ys, xs = np.where(g == noise)
            return r[ys.min():ys.max()+1, xs.min():xs.max()+1]
        out.append((f'что спрятано под цветом {noise} в узоре', f2))
    return out

def hyp_frame(pairs):
    """Вырезать то, что внутри рамки одного цвета."""
    out = []
    for c in range(10):
        def f(g, c=c):
            ys, xs = np.where(g == c)
            if len(ys) < 4: return None
            sub = g[ys.min():ys.max()+1, xs.min():xs.max()+1]
            if sub.shape[0] < 3 or sub.shape[1] < 3: return None
            if not ((sub[0] == c).all() and (sub[-1] == c).all() and (sub[:, 0] == c).all() and (sub[:, -1] == c).all()): return None
            return sub[1:-1, 1:-1]
        out.append((f'вырезать внутренность рамки цвета {c}', f))
    return out

def hyp_parts(pairs):
    """Сетка делится на части: выбрать особенную часть или наложить части друг на друга."""
    out = []
    def pick(crit):
        def f(g):
            ps = split_parts(g)
            if not ps or len(ps) < 2: return None
            if crit == 'уникальная':
                keys = [p.tobytes() for p in ps]; u = [p for p, k in zip(ps, keys) if keys.count(k) == 1]
                return u[0] if len(u) == 1 else None
            score = {'больше всего цветных клеток': lambda p: (p != 0).sum(), 'меньше всего цветных клеток': lambda p: -(p != 0).sum(),
                     'больше всего цветов': lambda p: len(np.unique(p))}[crit]
            s = [score(p) for p in ps]; m = max(s)
            return ps[s.index(m)] if s.count(m) == 1 else None
        return f
    for crit in ('уникальная', 'больше всего цветных клеток', 'меньше всего цветных клеток', 'больше всего цветов'):
        out.append((f'выбрать часть: {crit}', pick(crit)))
    for rev in (False, True):
        def ov(g, rev=rev):
            ps = split_parts(g)
            if not ps or len(ps) < 2: return None
            r = np.zeros(ps[0].shape, np.int16)
            for p in (ps[::-1] if rev else ps):
                r[p != 0] = p[p != 0]
            return r
        out.append(('наложить части друг на друга' + (' (в обратном порядке)' if rev else ''), ov))
    return out

def hyp_colors(pairs):
    """Выход — цвета, упорядоченные по частоте (столбик или строка)."""
    out = []
    for orient in ('col', 'row'):
        for asc in (False, True):
            def f(g, orient=orient, asc=asc):
                bg = bg_color(g); v, c = np.unique(g[g != bg], return_counts=True)
                if len(v) == 0: return None
                order = [int(x) for _, x in sorted(zip(c, v), reverse=not asc)]
                a = np.array(order, np.int16)
                return a.reshape(-1, 1) if orient == 'col' else a.reshape(1, -1)
            out.append((f'цвета по частоте ({orient}{", по возрастанию" if asc else ""})', f))
    return out

def hyp_stamp(pairs):
    """Объект-образец копируется на место каждой одиночной клетки-метки."""
    out = []
    def f(g):
        bg = bg_color(g); objs = objects(g, bg, True)
        big = [o for o in objs if o['size'] > 1]; marks = [o for o in objs if o['size'] == 1]
        if len(big) != 1 or not marks: return None
        S = big[0]['sub']; h, w = S.shape; r = g.copy()
        # метка — центр образца, если он нечётный, иначе левый верхний угол
        cy, cx = (h//2, w//2) if h % 2 and w % 2 else (0, 0)
        for m in marks:
            y, x = m['cells'][0]
            for a in range(h):
                for b in range(w):
                    Y, X = y-cy+a, x-cx+b
                    if 0 <= Y < g.shape[0] and 0 <= X < g.shape[1] and S[a, b] != bg: r[Y, X] = S[a, b]
        return r
    out.append(('скопировать образец на каждую метку', f))
    return out

from dlya_kazhdogo import hyp_foreach
IDEAS += [hyp_period, hyp_frame, hyp_parts, hyp_colors, hyp_stamp, hyp_foreach]
SAME = {hyp_foreach, hyp_recolor, hyp_denoise, hyp_rays, hyp_move, hyp_bbox_fill, hyp_period, hyp_stamp}

def fits(f, pairs):
    outs = [safe(f, a) for a, _ in pairs]
    return all(o is not None and o.shape == b.shape and np.array_equal(o, b) for o, (_, b) in zip(outs, pairs)), outs

POST = ['rot90', 'rot180', 'rot270', 'flipH', 'flipV', 'T', 'up2', 'up3', 'tile2', 'tile3', 'hmirror', 'vmirror', 'mirror4', 'crop', 'down2', 'down3']

def poligon(pairs, tests, budget_t=None):
    import time
    t0 = time.time(); O = observe(pairs); found = []
    def accept(name, f, simp):
        if not all(safe(f, t) is not None for t in tests): return
        rob = sum(all((lambda o: o is not None and o.shape == b.shape and np.array_equal(o, b))(safe(f, a)) for a, b in V) for V in variants(pairs))
        found.append((rob, -simp, name, f))
    H = []
    for idea in IDEAS:
        if idea in SAME and not O['same_shape']: continue
        if idea in (hyp_select, hyp_count, hyp_frame, hyp_parts, hyp_colors) and O['same_shape']: continue
        H += [(n, f) for n, f in idea(pairs)]
    try:
        import detektor_arc as DA
        H = DA.order_by_laws(DA.detect(pairs), H)
    except Exception: pass
    for name, f in H:
        ok, outs = fits(f, pairs)
        if ok: accept(name, f, 1); continue
        # цепочка 1: та же идея + карта цветов
        if all(o is not None and o.shape == b.shape for o, (_, b) in zip(outs, pairs)):
            M = learn_colormap([(o, b) for o, (_, b) in zip(outs, pairs)])
            if M and any(k != v for k, v in M.items()):
                g2 = (lambda f, M: lambda g: (lambda r: apply_map(r, M) if r is not None else None)(safe(f, g)))(f, M)
                accept(name + ' → карта цветов', g2, 2)
        # цепочка 2: идея → преобразование сетки
        if any(o is not None for o in outs) and time.time()-t0 < 3:
            for p in POST:
                g2 = (lambda f, p: lambda g: (lambda r: safe(GP[p], r) if r is not None else None)(safe(f, g)))(f, p)
                if fits(g2, pairs)[0]: accept(name + ' → ' + p, g2, 2)
    # цепочка 3: преобразование сетки → идея (например, сначала обрезать, потом перекрасить)
    if not found and time.time()-t0 < 3:
        for p in ['crop', 'big_obj', 'flipH', 'flipV', 'rot90', 'T']:
            pre = [safe(GP[p], a) for a, _ in pairs]
            if any(x is None for x in pre): continue
            P2 = list(zip(pre, [b for _, b in pairs])); O2 = observe(P2)
            for idea in IDEAS:
                if idea in SAME and not O2['same_shape']: continue
                if idea in (hyp_select, hyp_count, hyp_frame, hyp_parts, hyp_colors) and O2['same_shape']: continue
                for n, f in idea(P2):
                    g2 = (lambda f, p: lambda g: (lambda r: safe(f, r) if r is not None else None)(safe(GP[p], g)))(f, p)
                    if fits(g2, pairs)[0]: accept(p + ' → ' + n, g2, 2)
            if time.time()-t0 > 4: break
    found.sort(key=lambda x: (-x[0], -x[1]))
    seen = set(); res = []
    for r, s, n, f in found:
        k = tuple(tuple(map(tuple, safe(f, t))) for t in tests)
        if k in seen: continue
        seen.add(k); res.append((f'{n} (полигон: устойчива в {r}/4 вариантах мира)', f))
        if len(res) == 2: break
    return res

def hyp_connect(pairs):
    """Соединить одинаковые по цвету клетки линией (по строке, столбцу, диагонали)."""
    out = []
    cols = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]))
    for dirs_name, dirs in (('строки', [(0, 1)]), ('столбцы', [(1, 0)]), ('строки и столбцы', [(0, 1), (1, 0)]), ('диагонали', [(1, 1), (1, -1)]), ('все', [(0, 1), (1, 0), (1, 1), (1, -1)])):
        for lc in [None] + cols:
            for over in (False, True):
                def f(g, dirs=dirs, lc=lc, over=over):
                    bg = bg_color(g); H, W = g.shape; r = g.copy()
                    pts = {}
                    for y in range(H):
                        for x in range(W):
                            if g[y, x] != bg: pts.setdefault(int(g[y, x]), []).append((y, x))
                    for c, P_ in pts.items():
                        if len(P_) > 30: continue
                        S = set(P_)
                        for (y, x) in P_:
                            for dy, dx in dirs:
                                a, b2 = y+dy, x+dx; path = []
                                while 0 <= a < H and 0 <= b2 < W and (a, b2) not in S:
                                    if g[a, b2] != bg and not over: path = None; break
                                    path.append((a, b2)); a += dy; b2 += dx
                                if path and 0 <= a < H and 0 <= b2 < W and (a, b2) in S:
                                    for q in path:
                                        if g[q] == bg or over: r[q] = c if lc is None else lc
                    return r
                out.append((f'соединить одинаковые клетки линией: {dirs_name}' + ('' if lc is None else f', цветом {lc}') + (' (поверх)' if over else ''), f))
    return out

IDEAS.append(hyp_connect); SAME.add(hyp_connect)

def hyp_keep(pairs):
    """Оставить на месте только объект(ы) с признаком — или, наоборот, убрать их."""
    out = []
    for diag in (True, False):
        for crit in SELECT + ['max_colors']:
            for keep in (True, False):
                def f(g, crit=crit, diag=diag, keep=keep):
                    bg = bg_color(g); objs = objects(g, bg, diag)
                    if len(objs) < 2: return None
                    P_ = [obj_props(o, g, objs) for o in objs]
                    if crit == 'max_colors':
                        m = max(p['n_colors'] for p in P_); sel = [p['n_colors'] == m for p in P_]
                    else: sel = [bool(p[crit]) for p in P_]
                    if all(sel) or not any(sel): return None
                    r = np.full_like(g, bg) if keep else g.copy()
                    for o, s in zip(objs, sel):
                        if s == keep:
                            for c in o['cells']: r[c] = g[c] if keep else bg
                    return r
                out.append((('оставить только' if keep else 'убрать') + f' объекты: {crit}' + ('' if diag else ' (без диагоналей)'), f))
    return out

IDEAS.append(hyp_keep); SAME.add(hyp_keep)

# ======== КИРПИЧИ «МЕЖДУ ОБЪЕКТАМИ» ========
def hyp_connect2(pairs):
    """Линия от клетки цвета c1 до клетки цвета c2 по строке/столбцу; цвет линии выучен."""
    out = []
    cols = sorted(set().union(*[set(np.unique(a).tolist()) for a, _ in pairs]))
    lcs = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]))
    for c1 in cols:
        for c2 in cols:
            if c1 == c2: continue
            for lc in lcs:
                def f(g, c1=c1, c2=c2, lc=lc):
                    bg = bg_color(g)
                    if c1 == bg or c2 == bg: return None
                    H, W = g.shape; r = g.copy(); A1 = list(zip(*np.where(g == c1))); hit = False
                    for (y, x) in A1:
                        for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
                            a, b2 = y+dy, x+dx; path = []
                            while 0 <= a < H and 0 <= b2 < W and g[a, b2] == bg: path.append((a, b2)); a += dy; b2 += dx
                            if path and 0 <= a < H and 0 <= b2 < W and g[a, b2] == c2:
                                hit = True
                                for q in path: r[q] = lc
                    return r if hit else None
                out.append((f'линия от цвета {c1} до цвета {c2} цветом {lc}', f))
    return out

def hyp_attract(pairs):
    """Объекты притягиваются к опоре (самому большому объекту или объекту цвета k) до касания."""
    out = []
    cols = sorted(set().union(*[set(np.unique(a).tolist()) for a, _ in pairs]))
    for anchor in ['самый большой'] + [f'цвет {c}' for c in cols]:
        def f(g, anchor=anchor):
            bg = bg_color(g); H, W = g.shape; objs = objects(g, bg, True)
            if len(objs) < 2: return None
            if anchor == 'самый большой':
                A_ = max(objs, key=lambda o: o['size']); anc = [A_]
            else:
                c = int(anchor.split()[-1]); anc = [o for o in objs if all(g[q] == c for q in o['cells'])]
            if not anc: return None
            ac = set(q for o in anc for q in o['cells'])
            ys = [q[0] for q in ac]; xs = [q[1] for q in ac]; y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
            r = g.copy(); occ = set(ac); movers = [o for o in objs if not set(o['cells']) & ac]
            for o in movers:
                for q in o['cells']: r[q] = bg
            for o in movers:
                oy = [q[0] for q in o['cells']]; ox = [q[1] for q in o['cells']]
                if max(oy) < y0: d = (1, 0)
                elif min(oy) > y1: d = (-1, 0)
                elif max(ox) < x0: d = (0, 1)
                elif min(ox) > x1: d = (0, -1)
                else: d = (0, 0)
                k = 0; cells = o['cells']
                if d != (0, 0):
                    while all(0 <= y+(k+1)*d[0] < H and 0 <= x+(k+1)*d[1] < W and (y+(k+1)*d[0], x+(k+1)*d[1]) not in occ for y, x in cells): k += 1
                for (y, x) in cells:
                    r[y+k*d[0], x+k*d[1]] = g[y, x]; occ.add((y+k*d[0], x+k*d[1]))
            return r
        out.append((f'притянуть объекты к опоре ({anchor}) до касания', f))
    return out

def hyp_stamp2(pairs):
    """Образец копируется на каждую клетку-метку так, что метка совпадает с клеткой образца того же цвета."""
    def f(g):
        bg = bg_color(g); objs = objects(g, bg, True)
        big = [o for o in objs if o['size'] > 1]; marks = [o for o in objs if o['size'] == 1]
        if not big or not marks: return None
        T = max(big, key=lambda o: o['size']); S = T['sub']; ty = T['y']; tx = T['x']; r = g.copy(); done = False
        for m in marks:
            (y, x) = m['cells'][0]; c = g[y, x]
            pos = list(zip(*np.where(S == c)))
            if len(pos) != 1: continue
            py, px = pos[0]
            for a in range(S.shape[0]):
                for b2 in range(S.shape[1]):
                    Y, X = y-py+a, x-px+b2
                    if S[a, b2] != bg and 0 <= Y < g.shape[0] and 0 <= X < g.shape[1]: r[Y, X] = S[a, b2]; done = True
        return r if done else None
    return [('скопировать образец на метки (метка = клетка образца того же цвета)', f)]

def hyp_between(pairs):
    """Залить промежуток между двумя объектами одного цвета, стоящими на одной строке или столбце."""
    out = []
    lcs = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]))
    for lc in lcs:
        def f(g, lc=lc):
            bg = bg_color(g); objs = objects(g, bg, True); r = g.copy(); hit = False
            for i, A_ in enumerate(objs):
                for B_ in objs[i+1:]:
                    ay = [q[0] for q in A_['cells']]; ax = [q[1] for q in A_['cells']]; by = [q[0] for q in B_['cells']]; bx = [q[1] for q in B_['cells']]
                    y0, y1 = max(min(ay), min(by)), min(max(ay), max(by)); x0, x1 = max(min(ax), min(bx)), min(max(ax), max(bx))
                    if y0 <= y1 and (max(ax) < min(bx) or max(bx) < min(ax)):
                        xa, xb = (max(ax)+1, min(bx)) if max(ax) < min(bx) else (max(bx)+1, min(ax))
                        sub = r[y0:y1+1, xa:xb]; gs = g[y0:y1+1, xa:xb]
                        if (gs == bg).all() and sub.size: sub[...] = lc; hit = True
                    if x0 <= x1 and (max(ay) < min(by) or max(by) < min(ay)):
                        ya, yb = (max(ay)+1, min(by)) if max(ay) < min(by) else (max(by)+1, min(ay))
                        sub = r[ya:yb, x0:x1+1]; gs = g[ya:yb, x0:x1+1]
                        if (gs == bg).all() and sub.size: sub[...] = lc; hit = True
            return r if hit else None
        out.append((f'залить промежуток между объектами цветом {lc}', f))
    return out

for _h in (hyp_connect2, hyp_attract, hyp_stamp2, hyp_between):
    IDEAS.append(_h); SAME.add(_h)

def hyp_local_sym(pairs):
    """Каждый объект достраивается до симметричного (по горизонтали, вертикали, обеим, повороту)."""
    out = []
    for kind in ('H', 'V', 'HV', 'R4'):
        for diag in (True, False):
            def f(g, kind=kind, diag=diag):
                bg = bg_color(g); r = g.copy(); hit = False
                for o in objects(g, bg, diag):
                    ys = [q[0] for q in o['cells']]; xs = [q[1] for q in o['cells']]
                    y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
                    if kind == 'R4':
                        s = max(y1-y0, x1-x0); cy, cx = (y0+y1)/2, (x0+x1)/2
                    sub = r[y0:y1+1, x0:x1+1]
                    for _ in range(2):
                        cand = [sub[:, ::-1]] if kind == 'H' else [sub[::-1, :]] if kind == 'V' else [sub[:, ::-1], sub[::-1, :], sub[::-1, ::-1]] if kind == 'HV' else ([np.rot90(sub, 1), np.rot90(sub, 2), np.rot90(sub, 3)] if sub.shape[0] == sub.shape[1] else [])
                        for m in cand:
                            mask = (sub == bg) & (m != bg)
                            if mask.any(): sub[mask] = m[mask]; hit = True
                return r if hit else None
            out.append((f'достроить каждый объект до симметрии {kind}' + ('' if diag else ' (без диагоналей)'), f))
    return out

def hyp_color_bbox(pairs):
    """Для каждого цвета: залить прямоугольник, натянутый на все его клетки."""
    def f(g):
        bg = bg_color(g); r = g.copy(); hit = False
        for c in np.unique(g):
            if c == bg: continue
            ys, xs = np.where(g == c)
            if len(ys) < 2: continue
            sub = r[ys.min():ys.max()+1, xs.min():xs.max()+1]; m = g[ys.min():ys.max()+1, xs.min():xs.max()+1] == bg
            if m.any(): sub[m] = c; hit = True
        return r if hit else None
    return [('залить прямоугольник, натянутый на клетки каждого цвета', f)]

def hyp_template_replace(pairs):
    """Многоцветный образец заменяет каждый объект той же формы/размера."""
    out = []
    for by in ('форма', 'размер рамки'):
        def f(g, by=by):
            bg = bg_color(g); objs = objects(g, bg, True)
            T = [o for o in objs if o['colors'] > 1]
            if len(T) != 1: return None
            T = T[0]; S = T['sub']; r = g.copy(); hit = False
            for o in objs:
                if o is T: continue
                ok = o['sub'].shape == S.shape and (by == 'размер рамки' or ((o['sub'] != bg) == (S != bg)).all())
                if not ok: continue
                for a in range(S.shape[0]):
                    for b2 in range(S.shape[1]):
                        if S[a, b2] != bg: r[o['y']+a, o['x']+b2] = S[a, b2]
                hit = True
            return r if hit else None
        out.append((f'заменить объекты образцом (совпадает {by})', f))
        def f2(g, by=by):
            r = f(g)
            if r is None: return None
            bg = bg_color(g); T = [o for o in objects(g, bg, True) if o['colors'] > 1][0]
            for q in T['cells']: r[q] = bg
            return r
        out.append((f'заменить объекты образцом (совпадает {by}), образец убрать', f2))
    return out

def hyp_project(pairs):
    """Метка (одиночная клетка) бросает луч к объекту и перекрашивает клетку, куда попала."""
    def f(g):
        bg = bg_color(g); H, W = g.shape; objs = objects(g, bg, False)
        marks = [o for o in objs if o['size'] == 1]; r = g.copy(); hit = False
        if not marks or len(marks) == len(objs): return None
        for m in marks:
            (y, x) = m['cells'][0]
            for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
                a, b2 = y+dy, x+dx
                while 0 <= a < H and 0 <= b2 < W and g[a, b2] == bg: a += dy; b2 += dx
                if 0 <= a < H and 0 <= b2 < W: r[a, b2] = g[y, x]; hit = True
        return r if hit else None
    return [('метки перекрашивают клетку объекта, в которую бьёт их луч', f)]

def hyp_cross(pairs):
    """Метки на краях задают строки и столбцы; на пересечениях ставится цвет."""
    out = []
    lcs = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]))
    for lc in lcs:
        def f(g, lc=lc):
            bg = bg_color(g); H, W = g.shape
            rows = [y for y in range(H) if g[y, 0] != bg or g[y, W-1] != bg]
            cols = [x for x in range(W) if g[0, x] != bg or g[H-1, x] != bg]
            if not rows or not cols: return None
            r = g.copy(); hit = False
            for y in rows:
                for x in cols:
                    if r[y, x] == bg: r[y, x] = lc; hit = True
            return r if hit else None
        out.append((f'пересечения отмеченных строк и столбцов цветом {lc}', f))
    return out

for _h in (hyp_local_sym, hyp_color_bbox, hyp_template_replace, hyp_project, hyp_cross):
    IDEAS.append(_h); SAME.add(_h)

from avtoformula import hyp_formula
IDEAS.append(hyp_formula); SAME.add(hyp_formula)
