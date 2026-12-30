# Основы для Ады: математические понятия, которые нужны, чтобы ПОНЯТЬ задачу, а не угадывать.
# Каждое понятие = объяснение простыми словами + проверка в коде + что из этого следует для решения.
# Главная идея: сначала найти, что в задаче СОХРАНЯЕТСЯ (инварианты). Сохранённое сужает поиск:
# если места закрашенных клеток не изменились, ответ — это перекраска, и искать надо только правило цвета.
import itertools
import numpy as np

# ---------------------------------------------------------------- справочник основ
OSNOVY = [
    ('функция (отображение)',
     'Задача — это функция: каждой входной картинке ставится в соответствие ровно один ответ. '
     'Примеры — это несколько точек функции; надо найти саму функцию, чтобы посчитать её в новой точке.',
     'Одно и то же правило должно подходить ко ВСЕМ примерам. Правило, верное для двух примеров из трёх, неверно.'),
    ('инвариант (что сохраняется)',
     'Инвариант — то, что не меняется при преобразовании: размер, набор цветов, число клеток, места закрашенных клеток. '
     'Как в физике сохраняются энергия и импульс.',
     'Каждый найденный инвариант отсекает целые классы решений и подсказывает тип задачи.'),
    ('композиция',
     'Сложное преобразование часто — это несколько простых подряд: сначала отразить, потом перекрасить. '
     'Записывается f(g(x)).',
     'Искать цепочки из простых шагов; но разные цепочки, дающие одно и то же, считать одной.'),
    ('обратная операция и «пустые» цепочки',
     'Некоторые шаги отменяют друг друга: отразить дважды = ничего не делать; повернуть 4 раза по 90° = ничего.',
     'Такие цепочки не проверять: это экономия перебора.'),
    ('группа симметрий квадрата',
     'Повороты на 0, 90, 180, 270° и 4 отражения — всего 8 преобразований. Любая их цепочка снова одно из этих восьми.',
     'Цепочку поворотов и отражений любой длины можно заменить одним шагом из восьми.'),
    ('остатки и период',
     'Если узор повторяется через p клеток, цвет клетки зависит только от остатка номера при делении на p.',
     'Достаточно найти шаг и один «кирпичик»; остальное получается делением с остатком.'),
    ('множества и логика',
     'Закрашенные клетки — множество. Пересечение (И), объединение (ИЛИ), разность, симметрическая разность (ровно одно).',
     'Если выход — подмножество входа, что-то только стирали; если вход — подмножество выхода, только дорисовывали.'),
    ('связность и «внутри/снаружи»',
     'Кусок — клетки, связанные соседством (по сторонам или ещё и по углам). Дыра — пустота, до которой нельзя '
     'дойти от края, не пересекая фигуру.',
     'Объекты задачи — это куски; правило часто говорит про каждый кусок отдельно.'),
    ('расстояние',
     'Сколько шагов между клетками: по сторонам (|dy|+|dx|) или с диагоналями (max(|dy|,|dx|)).',
     'Ближайший, дальний, касается — всё это про расстояние.'),
    ('порядок и ранг',
     'Куски можно упорядочить: по размеру, по высоте, по цвету. Самый большой, второй, самый маленький.',
     'Правило «самый большой — красный» переносится на любые размеры, а правило «размер 6 — красный» — нет.'),
    ('подсчёт',
     'Сколько кусков, цветов, клеток. Число часто становится размером ответа или выбирает ответ.',
     'Если размер ответа меняется от примера к примеру, проверь, не равен ли он какому-то числу из входа.'),
    ('бритва Оккама',
     'Из нескольких объяснений, подходящих ко всем примерам, выбирай самое простое: меньше исключений, '
     'меньше запомненных значений, грубые признаки раньше точных.',
     'Правило, которое ВЫЧИСЛЯЕТ ответ, лучше таблицы, которая вспоминает виденный ответ.'),
]

# ---------------------------------------------------------------- разбор задачи: инварианты
def _nz(g): return g != 0

def anatomy(pairs):
    """Какие свойства сохраняются во ВСЕХ примерах — и что из этого следует."""
    P = {}
    same = all(a.shape == b.shape for a, b in pairs)
    P['размер тот же'] = same
    P['ответ меньше'] = all(b.shape[0] <= a.shape[0] and b.shape[1] <= a.shape[1] and b.shape != a.shape for a, b in pairs)
    P['ответ больше'] = all(b.shape[0] >= a.shape[0] and b.shape[1] >= a.shape[1] and b.shape != a.shape for a, b in pairs)
    P['размер ответа постоянный'] = len({b.shape for _, b in pairs}) == 1 and len({a.shape for a, _ in pairs}) > 1
    ca = [set(np.unique(a).tolist()) for a, _ in pairs]; cb = [set(np.unique(b).tolist()) for _, b in pairs]
    P['новых цветов нет'] = all(y <= x for x, y in zip(ca, cb))
    P['цвета те же'] = all(x == y for x, y in zip(ca, cb))
    if same:
        P['места закрашенных клеток те же'] = all(np.array_equal(_nz(a), _nz(b)) for a, b in pairs)
        P['только дорисовано'] = all(np.all(b[_nz(a)] == a[_nz(a)]) for a, b in pairs) and any((a != b).any() for a, b in pairs)
        P['только стёрто'] = all(np.all((b == a) | (b == 0)) for a, b in pairs) and any((a != b).any() for a, b in pairs)
        P['число клеток каждого цвета то же'] = all(sorted(np.unique(a, return_counts=True)[1].tolist()) == sorted(np.unique(b, return_counts=True)[1].tolist())
                                                    and np.array_equal(np.unique(a), np.unique(b)) for a, b in pairs)
        P['перекраска'] = P['места закрашенных клеток те же'] and any((a != b).any() for a, b in pairs)
        P['движение'] = P['число клеток каждого цвета то же'] and not P['места закрашенных клеток те же']
    P['ответ — кусок входа'] = (not same) and all(_is_sub(b, a) for a, b in pairs)
    P['ответ симметричен'] = all(np.array_equal(b, b[:, ::-1]) or np.array_equal(b, b[::-1]) for _, b in pairs)
    return P

def _is_sub(b, a):
    h, w = b.shape; H, W = a.shape
    if h > H or w > W: return False
    return any(np.array_equal(a[y:y+h, x:x+w], b) for y in range(H-h+1) for x in range(W-w+1))

VYVODY = {
    'размер тот же': 'клетки ответа стоят на тех же местах — ищи, что случилось с каждой клеткой или куском',
    'ответ меньше': 'что-то выбрали или сжали — ищи, какую часть берут или как считают',
    'ответ больше': 'что-то размножили — ищи, из каких копий собран ответ',
    'размер ответа постоянный': 'ответ не зависит от размера входа — это выбор, подсчёт или признак',
    'новых цветов нет': 'краски берутся из самого входа',
    'места закрашенных клеток те же': 'фигуры не двигались и не рисовались — ищи только правило цвета',
    'перекраска': 'задача сводится к вопросу «от какого свойства куска зависит его новый цвет»',
    'только дорисовано': 'вход не трогали, только добавили — ищи, где и почему появились новые клетки',
    'только стёрто': 'ничего не добавили — ищи, по какому признаку оставляют или стирают',
    'движение': 'клетки сохранились, но переехали — ищи, куда и почему двигается каждый кусок',
    'ответ — кусок входа': 'ответ вырезан из входа — ищи, какое место вырезают',
    'ответ симметричен': 'в ответе есть симметрия — возможно, её надо достроить',
}

def razbor(pairs):
    """Разбор задачи словами: какие свойства найдены и что из них следует."""
    P = anatomy(pairs)
    return [f'{k}: {VYVODY[k]}' for k, v in P.items() if v and k in VYVODY]

# ---------------------------------------------------------------- общий решатель «перекраска»
def _comps(g, diag):
    H, W = g.shape; seen = np.zeros(g.shape, bool); out = []
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if diag else [])
    for y in range(H):
        for x in range(W):
            if seen[y, x] or g[y, x] == 0: continue
            c0 = g[y, x]; st = [(y, x)]; seen[y, x] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a, b))
                for dy, dx in nb:
                    c, d = a+dy, b+dx
                    if 0 <= c < H and 0 <= d < W and not seen[c, d] and g[c, d] == c0:
                        seen[c, d] = True; st.append((c, d))
            out.append(cells)
    return out

def _holes_in(cells):
    ys = [c[0] for c in cells]; xs = [c[1] for c in cells]; y0, x0 = min(ys), min(xs)
    m = np.zeros((max(ys)-y0+3, max(xs)-x0+3), bool)
    for a, b in cells: m[a-y0+1, b-x0+1] = True
    H, W = m.shape; seen = m.copy(); st = [(0, 0)]; seen[0, 0] = True
    while st:
        a, b = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c, d = a+dy, b+dx
            if 0 <= c < H and 0 <= d < W and not seen[c, d]: seen[c, d] = True; st.append((c, d))
    return int((~seen).sum())

def unit_feats(g, diag):
    """Свойства каждого куска — то, от чего может зависеть его новый цвет."""
    ps = _comps(g, diag); H, W = g.shape
    sizes = [len(p) for p in ps]; srt = sorted(set(sizes), reverse=True)
    masks = []
    for p in ps:
        ys = [c[0] for c in p]; xs = [c[1] for c in p]; m = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1), bool)
        for a, b in p: m[a-min(ys), b-min(xs)] = True
        masks.append((m.shape, m.tobytes()))
    colcount = {}
    for p in ps: colcount[int(g[p[0]])] = colcount.get(int(g[p[0]]), 0) + 1
    out = []
    for p, sz, mk in zip(ps, sizes, masks):
        ys = [c[0] for c in p]; xs = [c[1] for c in p]; h, w = max(ys)-min(ys)+1, max(xs)-min(xs)+1
        c = int(g[p[0]])
        out.append((p, {
            'цвет': c, 'одиночная клетка': sz == 1, 'самый большой': sz == srt[0], 'самый маленький': sz == srt[-1],
            'ранг по размеру': srt.index(sz), 'касается края': min(ys) == 0 or min(xs) == 0 or max(ys) == H-1 or max(xs) == W-1,
            'прямоугольник': h*w == sz, 'квадрат': h == w and h*w == sz, 'лежит/стоит': 'лежит' if w > h else ('стоит' if h > w else 'ровный'),
            'есть дыра': _holes_in(p) > 0, 'сколько дыр': _holes_in(p), 'размер': sz, 'высота': h, 'ширина': w,
            'единственный своего цвета': colcount[c] == 1, 'форма повторяется': masks.count(mk) > 1,
        }))
    return out

def cell_feats(g, diag):
    """Свойства каждой клетки внутри её куска: роль (угол, край, середина), соседи, чётность места."""
    out = []
    for p, pf in unit_feats(g, diag):
        S = set(p); ys = [c[0] for c in p]; xs = [c[1] for c in p]; y0, x0 = min(ys), min(xs)
        for (a, b) in p:
            n4 = sum((a+dy, b+dx) in S for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            n8 = n4 + sum((a+dy, b+dx) in S for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)))
            vert = ((a-1, b) in S) + ((a+1, b) in S); hor = ((a, b-1) in S) + ((a, b+1) in S)
            role = 'середина' if n8 == 8 else ('угол' if vert <= 1 and hor <= 1 and n4 >= 1 else ('край' if n4 >= 1 else 'одна'))
            out.append(((a, b), {'цвет': pf['цвет'], 'роль клетки': role, 'соседей по сторонам': n4, 'соседей всего': n8,
                                 'чётность (строка+столбец)': (a + b) % 2, 'чётность строки в куске': (a - y0) % 2,
                                 'чётность столбца в куске': (b - x0) % 2, 'чётность строки': a % 2, 'чётность столбца': b % 2,
                                 'самый большой кусок': pf['самый большой'], 'размер куска': pf['размер'],
                                 'нижняя половина куска': (a - y0) >= pf['высота'] - pf['высота'] // 2,
                                 'правая половина куска': (b - x0) >= pf['ширина'] - pf['ширина'] // 2}))
    return out

def _induce(targets, keyfn_names, min_rep=True):
    names = list(targets[0][0]); combos = [(n,) for n in names] + list(itertools.combinations(names, 2))
    found = []
    for combo in combos:
        table = {}; good = True
        for f, y in targets:
            key = tuple(f[n] for n in combo); t = 'не меняется' if y == f['цвет'] else y
            if table.get(key, t) != t: good = False; break
            table[key] = t
        if not good or all(v == 'не меняется' for v in table.values()): continue
        if min_rep and len(table) >= len(targets): continue
        found.append((len(combo), len(table), combo, table))
    found.sort(key=lambda x: (x[0], x[1]))
    return found

def learn_recolor_cells(pairs):
    """Второй уровень: кусок перекрашен не целиком — цвет зависит от роли клетки внутри куска."""
    if not anatomy(pairs).get('перекраска'): return []
    out = []
    for diag in (False, True):
        targets = [(f, int(b[c])) for a, b in pairs for c, f in cell_feats(a, diag)]
        if not targets: continue
        for _, _, combo, table in _induce(targets, None)[:6]:
            def f(g, combo=combo, table=table, diag=diag):
                r = g.copy()
                for c, ft in cell_feats(g, diag):
                    key = tuple(ft[n] for n in combo)
                    if key not in table: return None
                    if table[key] != 'не меняется': r[c] = table[key]
                return r
            out.append((f'перекраска клеток: цвет зависит от «{" + ".join(combo)}»' + (' (с диагоналями)' if diag else ''), f))
        if out: return out
    return out

def learn_recolor(pairs):
    """Если места закрашенных клеток сохраняются, задача = найти, от каких свойств куска зависит новый цвет.
    Сначала одно свойство, потом пара свойств (бритва Оккама). Значение признака в тесте должно встречаться в примерах."""
    if not anatomy(pairs).get('перекраска'): return []
    out = []
    for diag in (False, True):
        U = [(unit_feats(a, diag), b) for a, b in pairs]
        targets = []; ok = True
        for us, b in U:
            for p, f in us:
                ys = {int(b[c]) for c in p}
                if len(ys) != 1: ok = False; break
                targets.append((f, ys.pop()))
            if not ok: break
        if not ok or not targets: continue
        byy = {}
        for f, y in targets: byy.setdefault(y, set()).add(f['размер'])
        sizes = sorted({next(iter(v)) for v in byy.values() if len(v) == 1})   # цвет, который всегда у одного размера
        if sizes:
            for f, y in targets:
                for v in sizes: f[f'размер = {v}'] = f['размер'] == v
        names = list(targets[0][0])
        combos = [(n,) for n in names] + list(itertools.combinations(names, 2))
        found = []
        for combo in combos:
            table = {}; good = True
            for f, y in targets:
                key = tuple(f[n] for n in combo)
                t = 'не меняется' if y == f['цвет'] else y
                if table.get(key, t) != t: good = False; break
                table[key] = t
            if not good or all(v == 'не меняется' for v in table.values()): continue
            if len(table) >= len(targets): continue          # каждое значение видели один раз — это зубрёжка, не правило
            found.append((len(table), len(combo), combo, table))
        found.sort(key=lambda x: (x[1], x[0]))
        for _, _, combo, table in found[:6]:
            def f(g, combo=combo, table=table, diag=diag, sizes=sizes):
                r = g.copy()
                for p, ft in unit_feats(g, diag):
                    for v in sizes: ft[f'размер = {v}'] = ft['размер'] == v
                    key = tuple(ft[n] for n in combo)
                    if key not in table: return None
                    if table[key] != 'не меняется':
                        for c in p: r[c] = table[key]
                return r
            out.append((f'перекраска: новый цвет зависит от «{" + ".join(combo)}»' + (' (с диагоналями)' if diag else ''), f))
        if out: return out
    return out

# ---------------------------------------------------------------- быстрые преобразования
def state_key(outs):
    return b''.join(o.tobytes() + bytes(o.shape) for o in outs)

def unique_states(P, inputs, safe):
    """Перебор без повторов: если два разных действия дают на всех примерах одно и то же, оставить одно.
    Так «отразить дважды» и «ничего не делать» считаются одним состоянием."""
    seen = {}
    for n, f in P.items():
        outs = [safe(f, a) for a in inputs]
        if any(o is None for o in outs): continue
        k = state_key(outs)
        if k not in seen: seen[k] = (n, outs)
    return list(seen.values())

# ---------------------------------------------------------------- суть каждого урока: какие основы и шаги как код
SUT = {
    'панели и логика': (['множества и логика', 'инвариант (что сохраняется)'],
        'панели = разрезать(вход); для каждой клетки: ответ = цвет, если ОПЕРАЦИЯ(закрашено в панели1, закрашено в панели2)'),
    'выбрать панель': (['порядок и ранг', 'подсчёт'],
        'панели = разрезать(вход); ответ = та панель, у которой признак особый (единственная, max, min)'),
    'признак → ответ': (['функция (отображение)', 'подсчёт', 'бритва Оккама'],
        'v = признак(вход); если v уже встречался в примерах дважды — ответ тот, что был при v'),
    'строка за строкой': (['функция (отображение)', 'композиция'],
        'для каждой строки r: строка_ответа = таблица[признак(r)]'),
    'роли цветов': (['инвариант (что сохраняется)', 'порядок и ранг'],
        'роли = цвета по частоте; для каждой клетки: новый цвет = роли[правило[номер роли]]'),
    'куски по свойству': (['связность и «внутри/снаружи»', 'бритва Оккама'],
        'для каждого куска k: цвет(k) = таблица[свойство(k)]; грубые свойства «да/нет» пробуются первыми'),
    'мозаика из поворотов': (['группа симметрий квадрата', 'композиция'],
        'ответ = сетка из копий T(вход), где T — один из 8 поворотов/отражений для каждого места'),
    'узор и лучи': (['остатки и период', 'расстояние'],
        'цвет(y, x) = кирпичик[(y + x) mod p]   или   из каждой метки шагать в сторону d до края'),
    'штамп по цвету': (['функция (отображение)', 'расстояние'],
        'для каждой метки m: нарисовать штамп[цвет(m)] вокруг m'),
    'ближайший цвет': (['расстояние', 'порядок и ранг'],
        'для каждой метки m: цвет(m) = цвет того большого куска, до которого min расстояние'),
    'цвет-признак → заливка': (['порядок и ранг', 'подсчёт'],
        'c = цвет с особой ролью (самого большого куска, ...); ответ = картинка постоянного размера цвета c'),
    'продолжить период': (['остатки и период'],
        'p, q = самый короткий шаг повтора; ответ(y, x) = вход(y mod p, x mod q) на новом размере'),
    'выделить особенное': (['порядок и ранг', 'связность и «внутри/снаружи»'],
        'куски = связные части; особый = единственный по цвету/форме или max/min; ответ = только он'),
    'выровнять по образцу': (['инвариант (что сохраняется)', 'расстояние'],
        'для каждого куска k: сдвинуть k на (край образца − край k) по одной оси; форма и цвет сохраняются'),
    'узор от метки': (['остатки и период', 'композиция'],
        'для каждой метки: повторять кирпичик через шаг p в сторону d, пока не край'),
    'дорисовать симметрию': (['группа симметрий квадрата', 'множества и логика'],
        'T = симметрия; добавить = T(фигура) без фигуры; закрасить добавленное'),
    'заливка дыр': (['связность и «внутри/снаружи»', 'порядок и ранг'],
        'дыры = пустые куски, не достающие до края; цвет(дыра) = таблица[свойство(дыра)]'),
    'ячейки сетки': (['подсчёт', 'функция (отображение)'],
        'ячейки = разрезать линиями; ответ[i][j] = таблица[признак(ячейка i, j)]'),
    'замена фигуры шаблоном': (['функция (отображение)', 'бритва Оккама'],
        'для каждой фигуры f, виденной хотя бы дважды: заменить f её картинкой-превращением'),
    'лучи по цвету': (['расстояние', 'функция (отображение)'],
        'для каждого куска k: луч из крайней клетки в сторону направление[цвет(k)] до края'),
    'такая же фигура': (['группа симметрий квадрата', 'инвариант (что сохраняется)'],
        'форма = форма(образец); для каждого куска k: если форма(k) == форма — перекрасить k'),
    'перекраска (основы)': (['инвариант (что сохраняется)', 'бритва Оккама', 'связность и «внутри/снаружи»'],
        'если места клеток сохраняются: найти 1 или 2 свойства куска (или роли клетки внутри куска), '
        'от которых цвет зависит одинаково во всех примерах'),
}

def write_md(path):
    L = ['# Основы для Ады', '', 'Математические понятия, которые Ада использует, чтобы понять задачу, а не угадывать.', '']
    for name, what, use in OSNOVY:
        L += [f'## {name}', '', what, '', f'Что это даёт: {use}', '']
    L += ['# Суть каждого урока', '', 'Какие основы использует урок и его шаги в виде псевдокода.', '']
    for k, (bases, code) in SUT.items():
        L += [f'## {k}', '', 'Основы: ' + ', '.join(bases) + '.', '', '```', code, '```', '']
    L += ['# Разбор задачи', '', 'Перед решением Ада проверяет, что сохраняется во всех примерах, и делает вывод:', '']
    L += [f'- **{k}** → {v}' for k, v in VYVODY.items()]
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    import os
    write_md(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ОСНОВЫ.md'))

# ---------------------------------------------------------------- общий решатель «только дорисовано»
# Основа: новые клетки — это геометрическая конструкция из клеток-источников (строка, столбец, луч, отрезок,
# рамка, проекция на край, пересечение). Для каждого нового цвета ищем: из каких источников и какой конструкцией.
DIR8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def _src(g, s):
    return list(zip(*np.nonzero(g == s))) if s != 'любой' else list(zip(*np.nonzero(g != 0)))

def k_row(g, s):
    m = np.zeros(g.shape, bool)
    for y, x in _src(g, s): m[y, :] = True
    return m
def k_col(g, s):
    m = np.zeros(g.shape, bool)
    for y, x in _src(g, s): m[:, x] = True
    return m
def k_cross(g, s): return k_row(g, s) | k_col(g, s)
def k_ray(d, stop):
    def k(g, s):
        H, W = g.shape; m = np.zeros(g.shape, bool)
        for y, x in _src(g, s):
            a, b = y + d[0], x + d[1]
            while 0 <= a < H and 0 <= b < W:
                if stop and g[a, b] != 0: break
                m[a, b] = True; a += d[0]; b += d[1]
        return m
    return k
def k_segment(g, s):
    m = np.zeros(g.shape, bool); pts = _src(g, s)
    for (y1, x1), (y2, x2) in itertools.combinations(pts, 2):
        if y1 == y2 and abs(x1-x2) > 1: m[y1, min(x1, x2)+1:max(x1, x2)] = True
        if x1 == x2 and abs(y1-y2) > 1: m[min(y1, y2)+1:max(y1, y2), x1] = True
    return m
def k_ring(diag):
    def k(g, s):
        H, W = g.shape; m = np.zeros(g.shape, bool)
        nb = DIR8 if diag else DIR8[:4]
        for y, x in _src(g, s):
            for dy, dx in nb:
                if 0 <= y+dy < H and 0 <= x+dx < W: m[y+dy, x+dx] = True
        return m
    return k
def k_bbox(g, s):
    m = np.zeros(g.shape, bool)
    for p in _comps(g, True) if s == 'любой' else [p for p in _comps(g, True) if g[p[0]] == s]:
        ys = [c[0] for c in p]; xs = [c[1] for c in p]; m[min(ys):max(ys)+1, min(xs):max(xs)+1] = True
    return m
def k_project(d):
    """Из каждого куска-источника — метка на краю картинки, куда он «смотрит» в сторону d (под его серединой)."""
    def k(g, s):
        H, W = g.shape; m = np.zeros(g.shape, bool)
        for p in [p for p in _comps(g, True) if s == 'любой' or g[p[0]] == s]:
            ys = [c[0] for c in p]; xs = [c[1] for c in p]
            if d[0]:
                if (min(xs) + max(xs)) % 2: continue
                m[H-1 if d[0] > 0 else 0, (min(xs)+max(xs))//2] = True
            else:
                if (min(ys) + max(ys)) % 2: continue
                m[(min(ys)+max(ys))//2, W-1 if d[1] > 0 else 0] = True
        return m
    return k
def k_meet(g, s):
    """Пересечение: строки меток у левого/правого края × столбцы меток у верхнего/нижнего края."""
    H, W = g.shape; pts = _src(g, s); m = np.zeros(g.shape, bool)
    rows = {y for y, x in pts if x in (0, W-1)}; cols = {x for y, x in pts if y in (0, H-1)}
    for y in rows:
        for x in cols: m[y, x] = True
    return m

def k_hseg(g, s):
    m = k_segment(g, s); v = np.zeros(g.shape, bool)
    for (y1, x1), (y2, x2) in itertools.combinations(_src(g, s), 2):
        if y1 == y2 and abs(x1-x2) > 1: v[y1, min(x1, x2)+1:max(x1, x2)] = True
    return v
def k_vseg(g, s):
    v = np.zeros(g.shape, bool)
    for (y1, x1), (y2, x2) in itertools.combinations(_src(g, s), 2):
        if x1 == x2 and abs(y1-y2) > 1: v[min(y1, y2)+1:max(y1, y2), x1] = True
    return v

KONSTR = {'строка через метку': k_row, 'отрезок по горизонтали': k_hseg, 'отрезок по вертикали': k_vseg, 'столбец через метку': k_col, 'крест через метку': k_cross,
          'отрезок между метками': k_segment, 'рамка вокруг (по сторонам)': k_ring(False), 'рамка вокруг (со всеми соседями)': k_ring(True),
          'прямоугольник вокруг куска': k_bbox, 'пересечение линий от краёв': k_meet}
for d in DIR8:
    KONSTR[f'луч {d} до края'] = k_ray(d, False); KONSTR[f'луч {d} до препятствия'] = k_ray(d, True)
KONSTR['обе диагонали через метку'] = lambda g, s: np.logical_or.reduce([k_ray(d, False)(g, s) for d in DIR8[4:]])
KONSTR['все 8 лучей через метку'] = lambda g, s: np.logical_or.reduce([k_ray(d, False)(g, s) for d in DIR8])
for d in DIR8[:4]:
    KONSTR[f'метка на краю в сторону {d}'] = k_project(d)

def learn_additions_own(pairs):
    """Цвет меняется от примера к примеру: во входе один цвет, и дорисовано тем же цветом — конструкция от него."""
    out = []
    for a, b in pairs:
        if len(set(np.unique(a).tolist()) - {0}) != 1 or not set(np.unique(b[(a == 0) & (b != 0)]).tolist()) <= set(np.unique(a).tolist()): return []
    for kn, K in KONSTR.items():
        def f(g, K=K):
            cs = set(np.unique(g).tolist()) - {0}
            if len(cs) != 1: return None
            c = cs.pop(); r = g.copy(); r[K(g, c) & (g == 0)] = c
            return r
        if all(np.array_equal(f(a), b) for a, b in pairs): out.append((f'дорисовка своим цветом: {kn}', f)); break
    return out

def learn_additions(pairs):
    """Если вход не тронут и только добавлены клетки: для каждого нового цвета найти конструкцию и источник."""
    if not anatomy(pairs).get('только дорисовано'): return []
    own = learn_additions_own(pairs)
    if own: return own
    newc = sorted(set().union(*[set(np.unique(b[(a == 0) & (b != 0)]).tolist()) for a, b in pairs]))
    if not newc or len(newc) > 3: return []
    incol = sorted(set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0})
    added_any = [(a == 0) & (b != 0) for a, b in pairs]
    per = {}
    for y in newc:
        opts = []
        srcs = (['тот же цвет'] if y in incol else []) + incol + ['любой']
        for s in srcs:
            sc = y if s == 'тот же цвет' else s
            for kn, K in KONSTR.items():
                good = True
                for (a, b), anyadd in zip(pairs, added_any):
                    Ay = (a == 0) & (b == y); Km = K(a, sc) & (a == 0)
                    if not np.all(Km[Ay]) or np.any(Km & ~anyadd): good = False; break   # покрыть всё, лишнее — только под другими новыми
                if good: opts.append((kn, sc, K))
        per[y] = opts[:3]
    for y in newc:
        for A_, B_ in itertools.permutations(incol, 2):
            K = (lambda A_, B_: lambda g, sc: k_row(g, A_) & k_col(g, B_))(A_, B_)
            if all(np.all(K(a, None)[(a == 0) & (b == y)]) and not np.any(K(a, None) & (a == 0) & ~((a == 0) & (b != 0))) for a, b in pairs):
                per[y] = [(f'пересечение строк цвета {A_} и столбцов цвета {B_}', None, K)] + per.get(y, [])
        for A_, B_ in itertools.permutations(incol, 2):
            for vf in (True, False):
                K = k_lpath(A_, B_, vf)
                if all(np.all(K(a, None)[(a == 0) & (b == y)]) and not np.any(K(a, None) & (a == 0) & ~((a == 0) & (b != 0))) for a, b in pairs):
                    per[y] = [(f'уголок от {A_} к {B_} ({"сначала вертикаль" if vf else "сначала горизонталь"})', None, K)] + per.get(y, [])
    if any(not per.get(y) for y in newc): return []
    out = []
    cols = list(per)
    for choice in itertools.product(*[per[y] for y in cols]):
        for order in itertools.permutations(range(len(cols))):
            def f(g, choice=choice, order=order, cols=cols):
                r = g.copy()
                for i in order:
                    kn, sc, K = choice[i]; m = K(g, sc) & (g == 0); r[m] = cols[i]
                return r
            if all(np.array_equal(f(a), b) for a, b in pairs):
                desc = '; '.join(f'цвет {cols[i]}: {choice[i][0]} от {choice[i][1]}' for i in order)
                out.append((f'дорисовка: {desc}', f)); break
        if len(out) >= 2: break
    return out

# ---------------------------------------------------------------- общий решатель «движение»
# Основа: если число клеток каждого цвета сохраняется, куски — те же объекты, только сдвинутые.
# Найти пару «кусок во входе — кусок в ответе» (тот же цвет и форма) и правило сдвига.
def _pieces(g):
    out = []
    for p in _comps(g, True):
        ys = [c[0] for c in p]; xs = [c[1] for c in p]; y0, x0 = min(ys), min(xs)
        m = np.zeros((max(ys)-y0+1, max(xs)-x0+1), np.int16)
        for a, b in p: m[a-y0, b-x0] = g[a, b]
        out.append((p, y0, x0, m))
    return out

def _slide(g, p, d, others, stop):
    """Сдвигать кусок шагами в сторону d, пока следующий шаг не упрётся в край или в другой кусок."""
    H, W = g.shape; S = set(p); k = 0
    while True:
        nxt = [(a + d[0]*(k+1), b + d[1]*(k+1)) for a, b in p]
        if any(not (0 <= a < H and 0 <= b < W) for a, b in nxt): break
        if stop and any(c in others for c in nxt): break
        k += 1
        if k > 30: break
    return k

def move_rule(kind, d=None, ref=None):
    def f(g):
        ps = _pieces(g); r = np.zeros_like(g); occ = set()
        if kind == 'к образцу':
            R = [q for q in ps if q[3].max() == ref and len(np.unique(q[3])) <= 2]
            if len(R) != 1: return None
        for p, y0, x0, m in ps:
            c = int(m.max())
            if kind == 'постоянный шаг': dy, dx = d
            elif kind == 'по цвету':
                if c not in d: return None
                dy, dx = d[c]
            elif kind in ('до препятствия', 'до края'):
                others = {q for pp, *_ in ps if pp is not p for q in pp}
                k = _slide(g, p, d, others, kind == 'до препятствия'); dy, dx = d[0]*k, d[1]*k
            elif kind == 'к образцу':
                if p is R[0][0]: dy, dx = 0, 0
                else:
                    rp = R[0][0]; ry = [a for a, _ in rp]; rx = [b for _, b in rp]; py = [a for a, _ in p]; px = [b for _, b in p]
                    if max(px) < min(rx): dd = (0, 1)
                    elif min(px) > max(rx): dd = (0, -1)
                    elif max(py) < min(ry): dd = (1, 0)
                    elif min(py) > max(ry): dd = (-1, 0)
                    else: dd = (0, 0)
                    if dd == (0, 0): dy, dx = 0, 0
                    else:
                        k = _slide(g, p, dd, set(rp), True); dy, dx = dd[0]*k, dd[1]*k
            for a, b in p:
                y, x = a+dy, b+dx
                if not (0 <= y < g.shape[0] and 0 <= x < g.shape[1]): return None
                r[y, x] = g[a, b]
        return r
    return f

def learn_move(pairs):
    if not anatomy(pairs).get('движение'): return []
    # сдвиг каждого куска, если его можно однозначно найти в ответе
    shifts = []
    for a, b in pairs:
        PB = _pieces(b); used = set()
        for p, y0, x0, m in _pieces(a):
            cand = [i for i, q in enumerate(PB) if i not in used and q[3].shape == m.shape and np.array_equal(q[3], m)]
            if len(cand) != 1: shifts = None; break
            used.add(cand[0]); shifts.append((int(m.max()), (PB[cand[0]][1]-y0, PB[cand[0]][2]-x0)))
        if shifts is None: break
    rules = []
    if shifts:
        ds = {s for _, s in shifts}
        if len(ds) == 1: rules.append(('все куски сдвигаются на один шаг', move_rule('постоянный шаг', ds.pop())))
        bycol = {}
        if all(bycol.setdefault(c, s) == s for c, s in shifts): rules.append((f'сдвиг зависит от цвета', move_rule('по цвету', dict(bycol))))
    for d in DIR8[:4]:
        rules.append((f'все куски едут в сторону {d} до препятствия', move_rule('до препятствия', d)))
        rules.append((f'все куски едут в сторону {d} до края', move_rule('до края', d)))
    common = sorted(set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0})
    for ref in common: rules.append((f'куски подъезжают вплотную к образцу цвета {ref}', move_rule('к образцу', ref=ref)))
    for ref in common:
        rules.append((f'куски подъезжают к образцу цвета {ref} (и по диагонали)', move_toward(ref, 'вплотную')))
        rules.append((f'куски делают один шаг к образцу цвета {ref}', move_toward(ref, 'шаг')))
    rules.append(('полоски складываются стопкой внизу, по длине, вправо', stack_bars('право')))
    rules.append(('полоски складываются стопкой внизу, по длине, влево', stack_bars('лево')))
    for k in common: rules.append((f'фигура переезжает внутрь рамки из угловых меток цвета {k}', into_corners(k)))
    out = []
    for nm, f in rules:
        try:
            if all(np.array_equal(f(a), b) for a, b in pairs): out.append((f'движение: {nm}', f))
        except Exception: pass
    return out

def move_toward(ref, how):
    """Расстояние: кусок идёт к образцу по прямой или диагонали (знак разницы координат)."""
    def f(g):
        ps = _pieces(g); R = [q for q in ps if int(q[3].max()) == ref]
        if len(R) != 1: return None
        rp = set(R[0][0]); r = np.zeros_like(g)
        ry = np.mean([a for a, _ in rp]); rx = np.mean([b for _, b in rp])
        for p, y0, x0, m in ps:
            dy = dx = 0
            if p is not R[0][0]:
                py = np.mean([a for a, _ in p]); px = np.mean([b for _, b in p])
                d = (int(np.sign(round(ry - py, 6))), int(np.sign(round(rx - px, 6))))
                if how == 'шаг': dy, dx = d
                else:
                    k = 0
                    while k < 30:
                        cur = [(a + d[0]*k, b + d[1]*k) for a, b in p]
                        if any(max(abs(a-c), abs(b-e)) <= 1 for a, b in cur for c, e in rp): break
                        k += 1
                    if k == 30: return None
                    dy, dx = d[0]*k, d[1]*k
            for a, b in p:
                y, x = a+dy, b+dx
                if not (0 <= y < g.shape[0] and 0 <= x < g.shape[1]): return None
                r[y, x] = g[a, b]
        return r
    return f

def stack_bars(side):
    """Порядок: горизонтальные полоски сортируются по длине и складываются стопкой снизу."""
    def f(g):
        H, W = g.shape; ps = _pieces(g)
        if not ps or any(m.shape[0] != 1 for _, _, _, m in ps): return None
        ps.sort(key=lambda q: -q[3].shape[1]); r = np.zeros_like(g); y = H - 1
        for p, y0, x0, m in ps:
            w = m.shape[1]
            if y < 0: return None
            r[y, W-w:] = m[0] if side == 'право' else 0
            if side == 'лево': r[y, :w] = m[0]
            y -= 1
        return r
    return f

def into_corners(k):
    """Четыре метки задают рамку; фигура переезжает так, чтобы встать внутри неё у левого верхнего угла."""
    def f(g):
        ys, xs = np.nonzero(g == k)
        if len(ys) != 4: return None
        y0, x0 = ys.min(), xs.min()
        ps = [q for q in _pieces(g) if int(q[3].max()) != k]
        if len(ps) != 1: return None
        p, py, px, m = ps[0]; r = g.copy()
        for a, b in p: r[a, b] = 0
        ty, tx = y0 + 1, x0 + 1
        h, w = m.shape
        if ty + h > g.shape[0] or tx + w > g.shape[1]: return None
        sub = r[ty:ty+h, tx:tx+w]; sub[m != 0] = m[m != 0]
        return r
    return f

# ---------------------------------------------------------------- цвет с линии
def learn_linecolor(pairs):
    """Перекраска: клетка берёт цвет первой цветной клетки своей строки (или столбца) — «проекция цвета»."""
    if not anatomy(pairs).get('перекраска'): return []
    out = []
    for axis in (0, 1):
        for side in ('начало', 'конец'):
            for src in sorted(set.intersection(*[set(np.unique(a[a != b]).tolist()) for a, b in pairs])):
                def f(g, axis=axis, side=side, src=src):
                    G = g if axis == 0 else g.T; r = G.copy()
                    for i, row in enumerate(G):
                        nz = [v for v in (row if side == 'начало' else row[::-1]) if v != 0 and v != src]
                        if not nz: continue
                        r[i][row == src] = nz[0]
                    return r if axis == 0 else r.T
                if all(np.array_equal(f(a), b) for a, b in pairs):
                    out.append((f'клетки цвета {src} берут цвет метки в {side} своей {"строки" if axis == 0 else "столбца"}', f))
    return out

def k_lpath(A, B, vfirst):
    """Уголок: от каждой метки A до метки B — сначала по вертикали, потом по горизонтали (или наоборот)."""
    def k(g, sc):
        m = np.zeros(g.shape, bool); pa = _src(g, A); pb = _src(g, B)
        if len(pa) != 1 or len(pb) != 1: return m
        (y1, x1), (y2, x2) = pa[0], pb[0]
        if vfirst:
            m[min(y1, y2):max(y1, y2)+1, x1] = True; m[y2, min(x1, x2):max(x1, x2)+1] = True
        else:
            m[y1, min(x1, x2):max(x1, x2)+1] = True; m[min(y1, y2):max(y1, y2)+1, x2] = True
        return m
    return k
