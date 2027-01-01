# Ключ как программа: знак — это действие, порядок знаков — порядок шагов.
# 1) Ходок. Предмет идёт по картине; каждый цвет на пути — команда: сквозь, стой, налево, направо, назад, смени цвет.
#    Что какая команда значит, Ада не знает заранее: она пробует смысл на ходу и сразу бросает его, если след спорит с ответом.
#    Одна таблица «цвет → команда» обязана объяснить все примеры целиком.
# 2) Свиток. Цвета ключа читаются по порядку и раздаются: строкам, столбцам, кольцам, предметам по очереди.
import time
import numpy as np
from scipy import ndimage as nd
import uroki, zrenie, duma, vzglyad as V

D8 = [(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]; DN = ['вверх', 'вправо', 'вниз', 'влево', 'вверх-вправо', 'вниз-вправо', 'вниз-влево', 'вверх-влево']
def left(d): return (-d[1], d[0])
def right(d): return (d[1], -d[0])
ACTS = ['сквозь', 'стой', 'направо', 'налево', 'назад', 'на знаке направо', 'на знаке налево', 'сквозь и возьми цвет', 'закрась и стой', 'закрась и иди', 'возьми цвет, направо', 'возьми цвет, налево']

class World:
    def __init__(s, g, b=None):
        s.g, s.b = g, b; s.H, s.W = g.shape; l, n = nd.label(g != 0, np.ones((3, 3))); s.mix = [list(zip(*np.nonzero(l == i+1))) for i in range(min(n, 40))]; s.mono = [[(int(y), int(x)) for y, x in p] for p in uroki.comps(g, 0, True, True)] if n else []
    def bodies(s, who):
        """Кто ходит: предметы цвета c (или головы двухцветных предметов)."""
        kind, c = who
        if kind == 'предмет': return [(p, None) for p in s.mono if s.g[p[0]] == c]
        if kind == 'клетка': return [([(int(y), int(x))], None) for y, x in np.argwhere(s.g == c)]
        R = []                                                                 # голова с хвостом: направление от хвоста к голове
        for p in s.mix:
            a = [q for q in p if s.g[q] == c]; t = [q for q in p if s.g[q] != c]
            if not a or not t: continue
            ay, ax = np.mean(a, 0); ty, tx = np.mean(t, 0); dy, dx = ay - ty, ax - tx
            if max(abs(dy), abs(dx)) < 0.3: continue
            d = (int(np.sign(dy)), 0) if abs(dy) > 1.5 * abs(dx) else (0, int(np.sign(dx))) if abs(dx) > 1.5 * abs(dy) else (int(np.sign(dy)), int(np.sign(dx))); R.append(([(int(y), int(x)) for y, x in a], (d, int(s.g[t[0]]))))
        return R

def start(w, body, info, how):
    """Куда идти сначала."""
    if how[0] == 'всегда': return how[1]
    if how[0] == 'от хвоста': return info and info[0]
    if how[0] == 'к хвосту': return info and (-info[0][0], -info[0][1])
    y, x = np.mean(body, 0)
    if how[0] == 'от края':
        q = [(y, (1, 0)), (w.H-1-y, (-1, 0)), (x, (0, 1)), (w.W-1-x, (0, -1))]; q.sort(key=lambda z: z[0]); return q[0][1] if q[0][0] < q[1][0] and q[0][0] < 1.5 else None
    if how[0] == 'к цвету':
        r = [d for d in D8[:4] if any(any(w.g[a, b] == how[1] for a, b in line(w, c, d)) for c in body)]; return r[0] if len(r) == 1 else None
    if how[0] == 'от цвета':
        d = start(w, body, info, ('к цвету', how[1])); return d and (-d[0], -d[1])
def line(w, c, d):
    y, x = c[0]+d[0], c[1]+d[1]
    while 0 <= y < w.H and 0 <= x < w.W: yield y, x; y += d[0]; x += d[1]

class Need(Exception):
    def __init__(s, c): s.c = c

def walk(w, body, d, col, table, trail, bounce):
    """Пройти до конца. Возвращает {клетка: цвет}. Незнакомый знак — исключение Need."""
    g = w.g; me = set(body); paint = {}; pos = body; n = 0; cols = {c: int(g[c]) for c in body}; seen = set(); new = None
    while n < 400:
        n += 1; nx = [(y+d[0], x+d[1]) for y, x in pos]
        if any(not (0 <= y < w.H and 0 <= x < w.W) for y, x in nx):
            if bounce == 'стой' or 0 in d and bounce != 'назад': 
                if trail and bounce != 'стой' or not trail or bounce == 'стой': break
            vy = any(not 0 <= y < w.H for y, _ in nx); vx = any(not 0 <= x < w.W for _, x in nx); d = (-d[0] if vy else d[0], -d[1] if vx else d[1])
            if (pos[0], d) in seen: break
            seen.add((pos[0], d)); continue
        hit = sorted({int(g[c]) for c in nx if c not in me and g[c] != 0})
        if hit:
            c = hit[0]
            if c not in table: raise Need(c)
            a = table[c]
            if a == 'стой': break
            if a in ('направо', 'налево', 'назад', 'возьми цвет, направо', 'возьми цвет, налево'):
                if (pos[0], d) in seen: break
                seen.add((pos[0], d)); d = right(d) if a.endswith('направо') else left(d) if a.endswith('налево') else (-d[0], -d[1])
                if a.startswith('возьми'): new = c
                continue
            if a.startswith('на знаке'): d = right(d) if a.endswith('направо') else left(d)
            if a == 'сквозь и возьми цвет': new = c
            if a.startswith('закрась'):
                for q, o in zip(nx, body):
                    paint[q] = new or col or cols[o]
                pos = nx
                if a.endswith('стой'): break
                continue
            if (nx[0], d) in seen: break
            seen.add((nx[0], d))
        pos = nx
        if trail:
            for q, o in zip(pos, body):
                if g[q] == 0 or q in me: paint[q] = new or col or cols[o]
    if not trail: return {**{c: 0 for c in body}, **{q: (new or col or cols[o]) for q, o in zip(pos, body)}}
    return {q: v for q, v in paint.items() if q not in me or v != g[q]}

def perform(w, prog):
    who, how, paint, trail, bounce, gone = prog['кто'], prog['куда'], prog['цвет'], prog['след'], prog['край'], prog['исчезает']; r = w.g.copy(); L = []; B = w.bodies(who)
    if not B: return None
    for body, info in B:
        d = start(w, body, info, how)
        if d is None: return None
        L.append((body, walk(w, body, d, paint if paint != 'цвет хвоста' else info and info[1], prog['таблица'], trail, bounce)))
    if gone or not trail:
        for body, _ in L:
            for c in body: r[c] = 0
    for _, p in L:
        for c, v in p.items():
            if v or trail: r[c] = v
    return r

def good(w, r):
    """Программа может объяснить только часть, но врать не может: (не врёт, сколько исправила)."""
    d = r != w.g
    return not (d & (r != w.b)).any(), d & (r == w.b)

def crew(parts, WS, most=8):
    """Бригада: несколько программ вместе объясняют всё. Каждый цвет живёт по своей."""
    need = np.concatenate([(w.g != w.b).ravel() for w in WS]); teams = []
    for first in sorted(range(len(parts)), key=lambda i: cost(parts[i][0]) * 2 - parts[i][1].sum() ** 0.5)[:10]:
        team = [parts[first][0]]; left_ = need & ~parts[first][1]
        while left_.any() and len(team) < 5:
            i = max(range(len(parts)), key=lambda i: ((parts[i][1] & left_).sum() / left_.sum()) * 6 - cost(parts[i][0]))
            if not (parts[i][1] & left_).any(): break
            team.append(parts[i][0]); left_ &= ~parts[i][1]
        if not left_.any(): teams.append(team)
        if len(teams) >= most: break
    return teams

def together(w, team):
    """Все программы бригады идут по исходной картине; сначала исчезновения, потом краски."""
    r = w.g.copy(); L = []
    for p in team:
        if not w.bodies(p['кто']): continue
        q = perform(w, p)
        if q is None: return None
        L.append(q)
    for q in L: r[(q != w.g) & (q == 0)] = 0
    for q in L: m = (q != w.g) & (q != 0); r[m] = q[m]
    return r

def search(WS, sec=9, most=12):
    """Бригады программ, объясняющие все примеры."""
    parts = pieces(WS, sec); T = crew(parts, WS); return [t for t in T if all(uroki.eq(together(w, t), w.b) for w in WS)]

def pieces(WS, sec=9, most=400):
    """Найти программы ходока, объясняющие все примеры."""
    t0 = time.time(); w0 = WS[0]; C = set.intersection(*[set(np.unique(w.g).tolist()) for w in WS]) - {0}; out = []; newc = set.intersection(*[set(np.unique(w.b[w.g != w.b]).tolist()) for w in WS]) if all((w.g != w.b).any() for w in WS) else set()
    allc = sorted({int(c) for w in WS for c in np.unique(w.g)} - {0})
    for c in allc:
        for kind in ('клетка', 'голова', 'предмет'):
            if any(len(w.bodies((kind, c))) > 30 for w in WS) or sum(len(w.bodies((kind, c))) > 0 for w in WS) < min(2, len(WS)): continue
            if kind == 'предмет' and all(len(p) == 1 for w in WS for p, _ in w.bodies((kind, c))): continue
            hows = ([('от хвоста',), ('к хвосту',)] if kind == 'голова' else []) + [('всегда', d) for d in D8] + [('от края',)] + [(k, q) for q in allc if q != c for k in ('к цвету', 'от цвета')]
            for how in hows:
                if any(start(w, b, i, how) is None for w in WS for b, i in w.bodies((kind, c))): continue
                for trail in (True, False):
                    for paint in [None] + [int(q) for q in newc if q and q != c] + (['цвет хвоста'] if kind == 'голова' else []):
                        if not trail and paint is not None: continue
                        for bounce in ('стой', 'назад'):
                            if bounce == 'назад' and how[0] == 'всегда' and 0 in how[1]: continue
                            for gone in ((False, True) if trail else (True,)):
                                if time.time() - t0 > sec: return out
                                base = {'кто': (kind, c), 'куда': how, 'цвет': paint, 'след': trail, 'край': bounce, 'исчезает': gone}; stack = [{}]; k = 0; best = None; found = 0
                                while stack and k < 260 and found < 6:
                                    k += 1; T = stack.pop(); ok = True; cov = []
                                    for w in WS:
                                        if not w.bodies((kind, c)): cov.append(np.zeros(w.g.size, bool)); continue
                                        try: r = perform(w, {**base, 'таблица': T})
                                        except Need as e:
                                            for a in reversed(ACTS): stack.append({**T, e.c: a})
                                            ok = False; break
                                        if r is None: ok = False; break
                                        fine, m = good(w, r); cov.append(m.ravel())
                                        if not fine: ok = False; break
                                    if ok:
                                        found += 1; z = np.concatenate(cov); q = z.sum() - 0.5 * len(T)
                                        if z.any() and sum(m.any() for m in cov) >= min(2, len(WS)) and (best is None or q > best[0]): best = (q, {**base, 'таблица': T}, z)
                                if best: out.append(best[1:])
                                if len(out) >= most: return out
    return out

def cost(p): return 1 + len(p['таблица']) * 0.7 + (p['куда'][0] != 'всегда') * 0.5 + (p['цвет'] is not None) * 0.5 + (p['край'] != 'стой') * 0.7 + p['исчезает'] * p['след'] * 0.5
def say(p):
    h = p['куда']; return f"{p['кто'][0]} цвета {p['кто'][1]} идёт " + (DN[D8.index(h[1])] if h[0] == 'всегда' else ' '.join(map(str, h))) + (', со следом' if p['след'] else ', без следа') + (f", цвет {p['цвет']}" if p['цвет'] else '') + (', у края отражается' if p['край'] != 'стой' else '') + ''.join(f'; знак {c}: {a}' for c, a in p['таблица'].items())

def walker(pairs, tests):
    """Ходок с голосованием и честной проверкой."""
    if any(a.shape != b.shape or (a == b).all() for a, b in pairs) or sum(a.size for a, _ in pairs) > 3500: return []
    WS = [World(a, b) for a, b in pairs]; TS = [World(t) for t in tests]; n = len(pairs); R = search(WS)
    def vote(R, X):
        box = {}
        for p in R:
            try: o = [together(w, p) for w in X]
            except Need: continue
            if any(x is None for x in o): continue
            q = box.setdefault(b''.join(x.tobytes() for x in o), [0, o, p]); q[0] += 2.0 ** -sum(cost(z) for z in p)
        return sorted(box.values(), key=lambda q: -q[0])
    v = vote(R, TS)
    if not v: return []
    fe = 0
    for i in range(n if n > 1 else 0): q = vote(search(WS[:i] + WS[i+1:], 3, 5), [WS[i]]); fe += bool(q) and uroki.eq(q[0][1][0], pairs[i][1])
    return [(f'ходок (уверенность {fe/n:.2f}): {" + ".join(map(say, p))}', o, fe / n) for w, o, p in v[:2]]

# ================================================================ СВИТОК
def scrolls(g):
    """Списки шагов: цвета ключа, прочитанные по порядку."""
    R = {}; H, W = g.shape
    for n, v in (('верхняя строка', g[0]), ('нижняя строка', g[-1]), ('левый столбец', g[:, 0]), ('правый столбец', g[:, -1])):
        z = [int(c) for c in v if c]; 
        if len(z) > 1: R[n] = z
    P = [p for p in uroki.comps(g, 0, True, True)]
    if 1 < len(P) <= 30:
        for n, k in (('предметы слева направо', lambda p: (min(x for _, x in p), min(y for y, _ in p))), ('предметы сверху вниз', lambda p: (min(y for y, _ in p), min(x for _, x in p))), ('предметы от большого к малому', lambda p: (-len(p), min(p)))):
            R[n] = z = [int(g[p[0]]) for p in sorted(P, key=k)]
            if len(set(z)) < len(z): R[n + ', без повторов'] = list(dict.fromkeys(z))
            L = [(int(g[p[0]]), len(p)) for p in sorted(P, key=k)]
            if any(m > 1 for _, m in L) and sum(m for _, m in L) <= 400: R[n + ', каждый столько раз, сколько в нём клеток'] = [c for c, m in L for _ in range(m)]
    l, m = nd.label(g != 0, np.ones((3, 3)))
    if m and m <= 30:                                                          # самый пёстрый предмет как лента
        best = max(range(m), key=lambda i: len(np.unique(g[l == i+1]))); s = nd.find_objects(l)[best]; q = g[s]
        if len(np.unique(q[q != 0])) > 1:
            long_ = q if q.shape[1] >= q.shape[0] else q.T; z = [int(c[c != 0][0]) for c in long_.T if (c != 0).any()]; R['пёстрый предмет по порядку'] = z; u = [z[0]] + [b for a, b in zip(z, z[1:]) if a != b]; R['пёстрый предмет, без повторов'] = u
    v, k = np.unique(g[g != 0], return_counts=True)
    if len(v) > 1: R['цвета по числу клеток'] = [int(c) for c in v[np.lexsort((v, -k))]]
    return R

def scroll_layers(g, shape):
    """Свиток раздаёт цвета клеткам: по столбцам, строкам, кольцам, наискосок, от ближайшего предмета, предметам по очереди."""
    H, W = shape; y, x = np.mgrid[:H, :W]; ring = np.minimum(np.minimum(y, H-1-y), np.minimum(x, W-1-x)); I = {'столбец': x, 'столбец справа': W-1-x, 'строка': y, 'строка снизу': H-1-y, 'кольцо снаружи': ring, 'кольцо изнутри': ring.max()-ring, 'наискосок': x+y}; line_ = {'подряд по строкам': y*W+x, 'подряд по столбцам': x*H+y, 'змейкой по строкам': np.where(y % 2 == 0, y*W+x, y*W+W-1-x), 'подряд снизу': (H-1-y)*W+x, 'подряд по столбцам снизу': x*H+H-1-y}
    if g.shape == shape:
        I['расстояние до предмета'] = nd.distance_transform_cdt(g == 0, 'chessboard') - 1 if (g != 0).any() else ring; L = [p for p in uroki.comps(g, 0, True, False)]
        if len(L) <= 40:
            for n, k in (('очередь слева', lambda p: min(c for _, c in p)), ('очередь сверху', lambda p: min(c for c, _ in p)), ('очередь по размеру', lambda p: -len(p))):
                u = sorted({k(p) for p in L}); m = np.full(shape, -1); 
                for p in L:
                    for c in p: m[c] = u.index(k(p))
                I[n] = m
        for c in np.unique(g):
            if c and (g == c).sum() == 1:
                a, b = np.argwhere(g == c)[0]; I[f'кольца вокруг цвета {c}'] = np.maximum(abs(y-a), abs(x-b))
    R = {}
    for sn, z in scrolls(g).items():
        z = np.array(z)
        for n, i in I.items(): R[f'свиток «{sn}» → {n}'] = np.where(i >= 0, z[np.clip(i, 0, None) % len(z)], 0)
        for n, i in line_.items():
            if len(z) > 2 and W * H <= 400: R[f'свиток «{sn}» → {n}'] = np.where(i < len(z), z[np.minimum(i, len(z)-1)], 0)
        R[f'свиток «{sn}»: первый цвет'] = np.full(shape, z[0]); R[f'свиток «{sn}»: последний цвет'] = np.full(shape, z[-1])
    return {k: np.asarray(v, np.int16) for k, v in R.items()}

def scroll(pairs, tests):
    if any(a.shape != b.shape for a, b in pairs) or sum(b.size for _, b in pairs) > 5000: return []
    G = [a for a, _ in pairs] + list(tests); E = [scroll_layers(g, g.shape) for g in G]; names = set.intersection(*[set(e) for e in E])
    if not names: return []
    look = {g.tobytes() + bytes(g.shape): {k: e[k] for k in sorted(names)} for g, e in zip(G, E)}; base = duma.world_lens(duma.common(G))
    def lens(g):
        e, v = look.get(g.tobytes() + bytes(g.shape)), base(g); return None if e is None or v is None else (v[0], {**v[1], **e})
    R = []
    for L, nm in ((lens, 'и старые глаза'), (lambda g: (lambda e: None if e is None else (g, e))(look.get(g.tobytes() + bytes(g.shape))), 'только свиток')):
        for q in V.look_through(pairs, tests, f'свиток, {nm}', L, 3, remake=lambda q, L=L: L)[:2]:
            o = [uroki.safe(q[1], t) for t in tests]
            if all(x is not None for x in o): R.append((q[0], o, q[2] if 'свиток «' in q[0] else q[2] * 0.8))
    return R

def sheet(pairs, tests):
    """Построить новую картину по свитку: её размер тоже читается из задачи."""
    import svyazi
    G = [a for a, _ in pairs] + list(tests); n = len(pairs); sizes = []
    if all(a.shape == b.shape for a, b in pairs) or sum(b.size for _, b in pairs) > 3000: return []
    s = svyazi.size_law(pairs)
    if s and all(s[0](a) == b.shape for a, b in pairs): sizes.append((s[0], s[1], 'размер из чисел'))
    Z = [scrolls(g) for g in G]; opts = []
    for d in (0, 1):                                                           # сторона = число шагов свитка (умножить, прибавить)
        t = [b.shape[d] for _, b in pairs]; o = []
        if len(set(t)) == 1: o.append((lambda g, c=t[0]: c, f'{t[0]}'))
        else:
            for k in set.intersection(*[set(z) for z in Z]) if Z else ():
                q = [len(z[k]) for z in Z[:n]]
                for m in (1, 2, 3):
                    c = t[0] - m * q[0]
                    if abs(c) <= 3 and all(m * a + c == b for a, b in zip(q, t)) and len(set(q)) > 1: o.append((lambda g, k=k, m=m, c=c: m * len(scrolls(g).get(k, [])) + c, f'{m}·шагов «{k}»+{c}'))
        opts.append(o[:3])
    for a, na in opts[0]:
        for b, nb in opts[1]: sizes.append((lambda g, a=a, b=b: (a(g), b(g)), 1.0, f'{na} на {nb}'))
    R = []
    for f, sure, nm in sizes[:4]:
        if any(not (0 < f(g)[0] <= 30 and 0 < f(g)[1] <= 30) for g in G): continue
        base = svyazi.sheet_lens(f, svyazi.count_keys(pairs, tests)); E = {g.tobytes() + bytes(g.shape): scroll_layers(g, f(g)) for g in G}; common = set.intersection(*[set(e) for e in E.values()])
        if not common: continue
        def lens(g, base=base, E=E, common=common):
            e, v = E.get(g.tobytes() + bytes(g.shape)), base(g); return None if e is None or v is None else (v[0], {**v[1], **{k: e[k] for k in sorted(common)}})
        for q in V.look_through(pairs, tests, f'новая картина по свитку, {nm}', lens, 3, remake=lambda q: lens)[:2]:
            o = [uroki.safe(q[1], t) for t in tests]
            if all(x is not None for x in o): R.append((q[0], o, min(q[2], sure) if 'свиток «' in q[0] else q[2] * 0.8))
    return R

def learn(pairs, tests, P=None):
    s = zrenie.see(pairs, tests); R = []; bg = [zrenie.bg_of(t) for t in tests]
    for nm, Q, T, home in ([('фон = пустота, ', s[0], s[1], lambda i, r: zrenie.swap(r, bg[i]))] if s else []) + [('', pairs, tests, lambda i, r: r)]:
        for f, sec in ((scroll, 12), (sheet, 12), (walker, 14)):
            try: r = duma.alarm(sec, lambda: f(Q, T)) or []
            except Exception:
                r = []
                if DEBUG: import traceback; traceback.print_exc()
            R += [(f'программа [{nm}{a}', [home(i, x) for i, x in enumerate(o)], fe) for a, o, fe in r]
            if any(q[2] == 1 for q in R): break
        if any(q[2] == 1 for q in R): break
    box = {}
    for a, o, fe in sorted(R, key=lambda q: -q[2]):
        m = {t.tobytes() + bytes(t.shape): x for t, x in zip(tests, o)}; box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a + ']', lambda g, m=m: m.get(g.tobytes() + bytes(g.shape)), fe))
    return list(box.values())

DEBUG = False
