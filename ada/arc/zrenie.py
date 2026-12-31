# Зрение и чутьё Ады.
# Зрение: человек сразу видит, что фон, а что фигуры, какого бы цвета ни был фон.
#   Ада находит фон каждой картинки (самый частый цвет) и смотрит на задачу так, будто фон чёрный (0):
#   меняет местами цвет фона и 0, решает своими уроками и основами, потом меняет обратно.
# Чутьё: по решённым задачам Ада помнит, «как выглядела» задача и какой метод тогда сработал;
#   на новой задаче сначала пробует методы, которые сработали на самых похожих задачах.
import json, os
import numpy as np

def bg_of(g):
    return int(np.bincount(g.ravel()).argmax())

def swap(g, c):
    if c == 0: return g
    r = g.copy(); r[g == c] = 0; r[g == 0] = c
    return r

def see(pairs, tests):
    """Вернуть задачу «глазами»: фон каждой входной картинки стал 0 (ответ пересчитан тем же обменом)."""
    bgs = [bg_of(a) for a, _ in pairs] + [bg_of(t) for t in tests]
    if all(b == 0 for b in bgs): return None
    P = [(swap(a, bg_of(a)), swap(b, bg_of(a))) for a, b in pairs]
    T = [swap(t, bg_of(t)) for t in tests]
    return P, T

def back(fn):
    """Решение, найденное «глазами», применить к настоящей картинке."""
    def f(g):
        c = bg_of(g); r = fn(swap(g, c))
        return None if r is None else swap(r, c)
    return f

# ---------------------------------------------------------------- чутьё
HERE = os.path.dirname(os.path.abspath(__file__))
OPYT = os.path.join(HERE, 'chutyo.json')

def look(pairs):
    """Как задача выглядит: инварианты + грубые числа (размеры, цвета, куски)."""
    import osnovy
    A = osnovy.anatomy(pairs)
    v = [float(bool(A.get(k))) for k in sorted(osnovy.VYVODY)]
    a, b = pairs[0]
    v += [min(b.shape[0] / a.shape[0], 3) / 3, min(b.shape[1] / a.shape[1], 3) / 3,
          len(np.unique(a)) / 10, len(np.unique(b)) / 10, float(bg_of(a) != 0)]
    return np.array(v)

def stamp(pairs):
    """Отпечаток задачи — чтобы не вспоминать её же саму (это была бы подсказка, а не чутьё)."""
    import hashlib
    return hashlib.md5(b''.join(a.astype(np.int16).tobytes() + b.astype(np.int16).tobytes() for a, b in pairs)).hexdigest()

def family(prog):
    if 'урок «' in prog: return prog.split('урок «')[1].split('»')[0]
    for k in ('перекраска', 'дорисовка', 'движение', 'клетки цвета'):
        if prog.startswith(k): return 'основы'
    return 'перебор'

def build(results_path, data_dir):
    """Записать опыт: для каждой решённой учебной задачи — её вид и семейство сработавшего метода."""
    import arc
    R = json.load(open(results_path)); opyt = []
    for x in R:
        if not x['решено_с_2'] or not x['программы']: continue
        t = json.load(open(os.path.join(data_dir, x['task'])))
        pairs = [(arc.A(p['input']), arc.A(p['output'])) for p in t['train']]
        prog = x['программы'][0] if x['решено_с_1'] else x['программы'][1]
        opyt.append({'задача': x['task'], 'отпечаток': stamp(pairs), 'вид': look(pairs).tolist(), 'семейство': family(prog)})
    json.dump(opyt, open(OPYT, 'w'), ensure_ascii=False)
    return len(opyt)

_O = None
def hunch(pairs, k=7):
    """Чутьё: какие семейства методов сработали на k самых похожих решённых задачах (по порядку голосов)."""
    global _O
    if _O is None:
        _O = json.load(open(OPYT)) if os.path.exists(OPYT) else []
    if not _O: return []
    v = look(pairs); me = stamp(pairs)
    d = sorted((float(np.abs(np.array(o['вид']) - v).sum()), o['семейство']) for o in _O if o['отпечаток'] != me)[:k]
    votes = {}
    for dist, fam in d: votes[fam] = votes.get(fam, 0) + 1.0 / (1 + dist)
    return [f for f, _ in sorted(votes.items(), key=lambda kv: -kv[1])]
