# Детектор законов внутри задачи ARC. Ничего не зная о решении, он смотрит на учебные пары и находит,
# что в них ВСЕГДА выполняется: что сохраняется, что меняется и как. Найденное он сообщает всем:
# помощнику (какие идеи пробовать первыми, какие можно не пробовать) и единой системе.
import numpy as np
from arc import bg_color, objects

def detect(pairs):
    L = {}
    same = all(a.shape == b.shape for a, b in pairs)
    L['размер выхода = размер входа'] = same
    if not same:
        rs = {(b.shape[0]/a.shape[0], b.shape[1]/a.shape[1]) for a, b in pairs}
        if len(rs) == 1: L['размер выхода = размер входа × k'] = rs.pop()
        if len({b.shape for _, b in pairs}) == 1: L['размер выхода постоянный'] = pairs[0][1].shape
        def sub_of(a, b):
            H, W = b.shape
            return any(np.array_equal(a[y:y+H, x:x+W], b) for y in range(a.shape[0]-H+1) for x in range(a.shape[1]-W+1))
        L['выход — кусок входа'] = all(b.shape[0] <= a.shape[0] and b.shape[1] <= a.shape[1] and sub_of(a, b) for a, b in pairs)
    L['новых цветов нет'] = all(set(np.unique(b)) <= set(np.unique(a)) for a, b in pairs)
    if same:
        L['меняются только фоновые клетки'] = all(((a != b) <= (a == bg_color(a))).all() for a, b in pairs)
        L['фоновые клетки не меняются'] = all(((a != b) <= (a != bg_color(a))).all() for a, b in pairs)
        L['число клеток каждого цвета сохраняется'] = all(sorted(np.unique(a, return_counts=True)[1]) == sorted(np.unique(b, return_counts=True)[1]) and set(np.unique(a)) == set(np.unique(b)) for a, b in pairs)
        L['число объектов сохраняется'] = all(len(objects(a, bg_color(a))) == len(objects(b, bg_color(b))) for a, b in pairs)
    L['выход симметричен'] = all(np.array_equal(b, b[:, ::-1]) or np.array_equal(b, b[::-1, :]) for _, b in pairs)
    return {k: v for k, v in L.items() if v not in (False, None)}

def advice(L):
    """Что из законов следует для поиска: какие идеи первыми, какие пропустить."""
    first, skip = [], []
    if L.get('выход — кусок входа'): first += ['выбрать', 'вырезать', 'crop', 'big_obj', 'small_obj', 'часть']
    if L.get('число клеток каждого цвета сохраняется'): first += ['сдвиг', 'падают', 'притянуть', 'grav', 'отразить']; skip += ['залить', 'обвести', 'луч', 'линия', 'соединить']
    if L.get('меняются только фоновые клетки'): first += ['залить', 'обвести', 'луч', 'линия', 'соединить', 'достроить', 'fill', 'sym', 'восстановить']; skip += ['убрать', 'перекрасить', 'сдвиг', 'падают']
    if L.get('фоновые клетки не меняются'): first += ['перекрасить', 'для каждого', 'карта цветов', 'поменять цвета']; skip += ['залить', 'обвести', 'луч', 'линия', 'соединить']
    if L.get('новых цветов нет'): skip += []
    return first, skip

def order_by_laws(L, ops):
    first, skip = advice(L)
    def score(name):
        n = name.lower()
        if any(s in n for s in skip) and not any(f in n for f in first): return 2
        return 0 if any(f in n for f in first) else 1
    return sorted(ops, key=lambda o: score(o[0]))
