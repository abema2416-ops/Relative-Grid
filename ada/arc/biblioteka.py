# Постоянная библиотека Ады: одна и та же модель, которая после каждой задачи становится опытнее.
# 1) Кирпичи: сотни готовых действий над сеткой (примитивы + параметрические: перекраска пары цветов, сдвиги,
#    рамки, удаление и выделение цвета, линии сетки...).
# 2) После каждой задачи, где Ада нашла программу, верную на всех учебных парах (ответы теста она НЕ видит),
#    она записывает: какие кирпичи сработали (растёт их приоритет) и саму цепочку как новый кирпич-«приём».
# 3) В следующих задачах приёмы идут как готовые кирпичи, а частые кирпичи пробуются первыми.
import json, os
import numpy as np
from arc import P as GP

PATH = os.environ.get('ADA_LIB') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'biblioteka.json')

def _shift(g, dy, dx, bg=0):
    r = np.full_like(g, bg); H, W = g.shape
    ys, ye = max(0, dy), min(H, H+dy); xs, xe = max(0, dx), min(W, W+dx)
    r[ys:ye, xs:xe] = g[ys-dy:ye-dy, xs-dx:xe-dx]; return r

BRICKS = dict(GP)
for a in range(10):
    for b in range(10):
        if a < b:
            BRICKS[f'поменять цвета {a}↔{b}'] = (lambda a, b: lambda g: np.where(g == a, b, np.where(g == b, a, g)).astype(np.int16))(a, b)
for c in range(10):
    BRICKS[f'убрать цвет {c}'] = (lambda c: lambda g: np.where(g == c, 0, g).astype(np.int16))(c)
    BRICKS[f'оставить только цвет {c}'] = (lambda c: lambda g: np.where(g == c, g, 0).astype(np.int16))(c)
    BRICKS[f'рамка цвета {c}'] = (lambda c: lambda g: (lambda r: (r.__setitem__((slice(None), 0), c), r.__setitem__((slice(None), -1), c), r.__setitem__((0, slice(None)), c), r.__setitem__((-1, slice(None)), c), r)[-1])(g.copy()))(c)
    BRICKS[f'обрамить снаружи цветом {c}'] = (lambda c: lambda g: np.pad(g, 1, constant_values=c))(c)
    BRICKS[f'всё цветное → {c}'] = (lambda c: lambda g: np.where(g != 0, c, 0).astype(np.int16))(c)
for dy, dx in [(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2),(1,1),(-1,-1),(1,-1),(-1,1)]:
    BRICKS[f'сдвиг {dy},{dx}'] = (lambda dy, dx: lambda g: _shift(g, dy, dx))(dy, dx)
for k in (2, 3, 4):
    BRICKS[f'плитка {k}×1'] = (lambda k: lambda g: np.tile(g, (k, 1)))(k)
    BRICKS[f'плитка 1×{k}'] = (lambda k: lambda g: np.tile(g, (1, k)))(k)
BRICKS['убрать рамку'] = lambda g: g[1:-1, 1:-1] if min(g.shape) > 2 else None
BRICKS['уникальные строки и столбцы'] = lambda g: GP['uniq_cols'](GP['uniq_rows'](g))
BRICKS['транспонировать и отразить'] = lambda g: g.T[:, ::-1]

def load():
    if os.path.exists(PATH):
        try: return json.load(open(PATH))
        except Exception: pass
    return {'приоритет': {}, 'приёмы': [], 'решено_задач': 0}

def save(L):
    json.dump(L, open(PATH, 'w'), ensure_ascii=False, indent=0)

def key(step):
    return step.split(' (')[0].split(':')[0].strip()

def record(L, steps):
    """Записать удачную программу: шаги — имена кирпичей или идей."""
    L['решено_задач'] += 1
    for s in steps:
        k = key(s); L['приоритет'][k] = L['приоритет'].get(k, 0) + 1
    if 2 <= len(steps) <= 4 and all(s in BRICKS for s in steps) and steps not in L['приёмы']:
        L['приёмы'].append(steps)

def macro_ops(L):
    ops = []
    for steps in L['приёмы']:
        def f(g, steps=steps):
            for s in steps:
                g = BRICKS[s](g)
                if g is None: return None
            return g
        ops.append(('приём: ' + ' → '.join(steps), f))
    return ops

def ordered(L, ops):
    pr = L['приоритет']
    return sorted(ops, key=lambda o: -pr.get(key(o[0]), 0))

LIB = load()
