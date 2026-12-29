# Ада сама выводит формулы решения для общих случаев.
# Формула — правило вида «клетка с таким окружением становится такой», но записанное НЕ в конкретных цветах,
# а в ролях: фон / тот же цвет, что в центре / другой цвет. Поэтому одна формула годится для любых цветов
# и, с учётом поворотов и отражений, для любых направлений.
# 1) Из каждой учебной задачи Ада выводит формулу.
# 2) Каждую формулу она вставляет в болванку и проверяет на ВСЕХ остальных учебных задачах.
#    Формула, которая решает хотя бы одну чужую задачу, — общий закон; он записывается в тетрадь формул.
# 3) В новой задаче Ада сначала пробует свои законы из тетради, потом выводит новую формулу.
import json, os
import numpy as np
from arc import bg_color

def roles(win, bg):
    c = win[1, 1]
    return tuple(0 if v == bg else (1 if v == c else 2) for v in win.ravel())

def other_color(win, bg):
    c = win[1, 1]; vs = [int(v) for v in win.ravel() if v != bg and v != c and v >= 0]
    return max(set(vs), key=vs.count) if vs else None

SYM = [lambda w: w, lambda w: np.rot90(w, 1), lambda w: np.rot90(w, 2), lambda w: np.rot90(w, 3),
       lambda w: w[:, ::-1], lambda w: w[::-1, :], lambda w: w.T, lambda w: np.rot90(w, 2).T]

def windows(g):
    p = np.pad(g, 1, constant_values=-1); H, W = g.shape
    for y in range(H):
        for x in range(W):
            yield y, x, p[y:y+3, x:x+3]

def out_role(win, v, bg):
    c = int(win[1, 1])
    L = []
    if v == c: L.append('центр')
    if v == bg: L.append('фон')
    oc = other_color(win, bg)
    if oc is not None and v == oc: L.append('другой')
    L.append(('цвет', int(v)))
    return L

def learn(pairs, sym=True):
    """Вывести формулу из учебных пар одной задачи. Возвращает таблицу «роли окружения → роль выхода»."""
    T = {}
    for a, b in pairs:
        if a.shape != b.shape: return None
        bg = bg_color(a)
        for y, x, w in windows(a):
            v = int(b[y, x]); opts = out_role(w, v, bg)
            keys = {roles(s(w), bg) + (int(w[1, 1] == bg),) for s in (SYM if sym else SYM[:1])}
            for k in keys:
                if k in T:
                    T[k] = [o for o in T[k] if o in opts]
                    if not T[k]: return None
                else:
                    T[k] = list(opts)
    # выбрать самую общую роль: центр < фон < другой < конкретный цвет
    rank = lambda o: 0 if o == 'центр' else 1 if o == 'фон' else 2 if o == 'другой' else 3
    F = {k: min(v, key=rank) for k, v in T.items()}
    if all(o == 'центр' for o in F.values()): return None
    return F

def apply(F, g):
    bg = bg_color(g); r = g.copy()
    for y, x, w in windows(g):
        k = roles(w, bg) + (int(w[1, 1] == bg),)
        if k not in F: return None
        o = F[k]
        if o == 'центр': continue
        if o == 'фон': r[y, x] = bg
        elif o == 'другой':
            oc = other_color(w, bg)
            if oc is None: return None
            r[y, x] = oc
        else: r[y, x] = o[1]
    return r

def fits(F, pairs):
    for a, b in pairs:
        r = apply(F, a)
        if r is None or r.shape != b.shape or not np.array_equal(r, b): return False
    return True

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tetrad_formul.json')
def load():
    if os.path.exists(PATH):
        L = json.load(open(PATH)); return [{eval(k): (tuple(v) if isinstance(v, list) else v) for k, v in F.items()} for F in L]
    return []

def save(Fs):
    json.dump([{str(k): v for k, v in F.items()} for F in Fs], open(PATH, 'w'), ensure_ascii=False)

TETRAD = None
def hyp_formula(pairs):
    global TETRAD
    if TETRAD is None: TETRAD = load()
    out = []
    for i, F in enumerate(TETRAD):
        if fits(F, pairs): out.append((f'закон из тетради №{i+1} (выведен самой Адой)', (lambda F: lambda g: apply(F, g))(F))); break
    for sym in (True, False):
        F = learn(pairs, sym)
        if F and fits(F, pairs):
            out.append(('новая формула, выведенная из этой задачи' + (' (с поворотами)' if sym else ''), (lambda F: lambda g: apply(F, g))(F))); break
    return out
