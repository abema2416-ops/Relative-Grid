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
