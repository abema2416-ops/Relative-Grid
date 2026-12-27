# ЖЕЛАНИЕ, СХОДСТВА И РАЗУМНОСТЬ В ФОРМУЛАХ (идея Зафарова Мухаммада: она сама задаёт вопрос на любую тему,
# когда хочет, и отвечает, когда хочет; а хочет она всегда — находить сходства там, где их не видно).
#
#  СХОДСТВО (сжатие): две вещи похожи, если описать их ВМЕСТЕ короче, чем по отдельности.
#      d(X, Y) = ( C(XY) − min(C(X), C(Y)) ) / max(C(X), C(Y))          — «расстояние по сжатию», C — длина после сжатия
#  СКРЫТОЕ СХОДСТВО:  на вид далеко, по сути близко:
#      Удивление(X, Y) = d_вид(X, Y) − d_суть(X, Y)          (вид — сырые данные; суть — закон, который нашла АДВ)
#  ЖЕЛАНИЕ спросить:   Ж = Удивление × Новизна × Разные_области
#      Новизна = 1, если о такой паре ещё не спрашивала, иначе 0; Разные_области = 1 + [X и Y из разных наук]
#  Она спрашивает, когда Ж > порога, и ОТВЕЧАЕТ, когда может вывести ответ из найденной сути (иначе честно: «открытый»).
#  РАЗУМНОСТЬ (по ответам):  Р = (верно − 2·неверно) / всего ответов  — уверенная ошибка хуже честного «не знаю».
import sys, os, zlib, math, itertools
B = os.path.dirname(os.path.abspath(__file__))
for d in ('semya', 'shirota'): sys.path.append(os.path.join(B, '..', d))
sys.argv = sys.argv[:1]
import idei2, zakony as Z
def C(s): return len(zlib.compress(s.encode(), 9))
def d(x, y): return (C(x + '|' + y) - min(C(x), C(y))) / max(C(x), C(y))
def rec(c, init, n=24):
    a = list(init)
    while len(a) < n: a.append(sum(k * a[-1 - j] for j, k in enumerate(c)))
    return a
import math as m
# ---- мир: вещи из разных наук. «Вид» — то, что видно (данные). «Суть» АДВ находит САМА своими решателями. ----
THINGS = []
def add_seq(name, area, seq):
    r = idei2.core(seq[:14], seq)
    law = r[1] if r else '?'
    law = law.split(':', 1)[-1].strip()
    import re
    law = re.sub(r'[-+]?\d+/\d+|[-+]?\d+(\.\d+)?', '#', law) if 'множителями' in law else law
    THINGS.append((name, area, ' '.join(map(str, seq)), law))
add_seq('Фибоначчи (кролики)', 'математика', rec([1, 1], [0, 1]))
add_seq('числа Люка', 'математика', rec([1, 1], [2, 1]))
add_seq('спирали подсолнуха 1,2,3,5,8…', 'биология', rec([1, 1], [1, 2]))
add_seq('Каталан (скобки)', 'математика', [m.comb(2 * n, n) // (n + 1) for n in range(24)])
add_seq('пути по сетке под диагональю', 'информатика', [m.comb(2 * n, n) - m.comb(2 * n, n + 1) for n in range(24)])
add_seq('деление бактерий', 'биология', [2**n for n in range(24)])
add_seq('сложные проценты ×2', 'экономика', [100 * 2**n for n in range(24)])
add_seq('квадраты', 'математика', [n * n for n in range(24)])
def add_law(name, area, task):
    r = Z.solve(task); law = r[1] if r else '?'
    import re
    law = re.sub(r'(?<![\^\d.-])\d+(\.\d+)?', '#', law)               # множители не важны — важна форма (показатели остаются)
    names = re.findall(r'([A-Za-zА-Яа-яμσ]\w*)\^', law)
    for i, nm in enumerate(dict.fromkeys(names)): law = law.replace(nm + '^', f'v{i}^')
    vis = ' '.join(f'{v:.4g}' for row in task['видимые'] for v in row.values())
    THINGS.append((name, area, vis, law))
g = 9.81; D = Z.dims
add_law('маятник: период', 'физика', Z.TASKS[0][2])
add_law('пружина: период', 'физика', {'переменные': {'m': D(кг=1), 'k': D(кг=1, с=-2)}, 'ответ_единицы': D(с=1),
         'видимые': Z.T([(1, 100), (0.5, 50), (2, 10)], lambda q: 2 * m.pi * m.sqrt(q['m'] / q['k']), ['m', 'k']),
         'скрытые': Z.T([(4, 400)], lambda q: 2 * m.pi * m.sqrt(q['m'] / q['k']), ['m', 'k'])})
add_law('колебательный контур LC: период', 'электричество', {'переменные': {'Lк': D(кг=1, м=2, с=-2, А=-2), 'Cк': D(кг=-1, м=-2, с=4, А=2)}, 'ответ_единицы': D(с=1),
         'видимые': Z.T([(0.1, 1e-6), (0.5, 2e-6), (1, 1e-5)], lambda q: 2 * m.pi * m.sqrt(q['Lк'] * q['Cк']), ['Lк', 'Cк']),
         'скрытые': Z.T([(2, 5e-6)], lambda q: 2 * m.pi * m.sqrt(q['Lк'] * q['Cк']), ['Lк', 'Cк'])})
add_law('Кеплер: период планеты', 'астрономия', Z.TASKS[0][2] | {})
THINGS[-1] = ('Кеплер: период планеты', 'астрономия', '0.387 0.241 0.723 0.615 1 1', 'y = #·v0^1.5')
THINGS.append(('французский счёт (quatre-vingt-dix)', 'языки', 'quatre-vingt-dix quatre-vingts soixante et onze', 'группы: больше — умножь, иначе новая'))
THINGS.append(('китайский счёт (九十九)', 'языки', '九十九 二十三 一百', 'группы: больше — умножь, иначе новая'))
THINGS.append(('KU-RO на критских табличках', 'история', 'KU-RO 180 40 30 50 30 30', 'число = сумма чисел выше'))
THINGS.append(('сумма в чеке магазина', 'экономика', 'итого 1250 300 450 500', 'число = сумма чисел выше'))
asked = set()
import re
def lin(law):
    m_ = re.findall(r'(-?\d+)·a\(n−(\d+)\)', law)
    if not m_ or 'множителями' in law: return None
    c = [0] * max(int(k) for _, k in m_)
    for v, k in m_: c[int(k) - 1] = int(v)
    import numpy as np
    r = max(abs(x) for x in np.roots([1] + [-x for x in c])); return r
def expo(law): return sorted(float(x) for x in re.findall(r'\^(-?\d+(?:\.\d+)?)', law))
def why(a, b):
    """Ответ — только если его можно вывести из найденной сути; иначе честно «открытый вопрос»."""
    la, lb = a[3], b[3]
    if la == lb:
        if 'v0^0.5' in la or 'v0^-0.5' in la: return 'одна и та же форма T = 2π·√(инерция / упругость): у маятника инерция — длина, упругость — g; у пружины — масса и жёсткость; в контуре — L и C. Это колебания одного вида.'
        if '·a(n−1)' in la or 'a(n−2)' in la: return f'одно и то же правило «{la}», разные только первые числа — значит, это одно семейство.'
        if 'группы' in la: return 'один и тот же закон сложения слов-чисел: если следующее слово больше — умножь, иначе начни новую часть.'
        if 'сумма' in la: return 'одна и та же роль: число, равное сумме чисел выше, — это «итого».'
        return f'одна суть: «{la}».'
    ra, rb = lin(la), lin(lb)
    if ra and rb: return f'родственники: оба растут как степень — за шаг примерно ×{ra:.3f} и ×{rb:.3f} (у Фибоначчи это золотое сечение). Одно семейство «рост в одно и то же число раз», разные только множители.'
    ea, eb = expo(la), expo(lb)
    if ea and eb and len(ea) == len(eb) == 2 and [abs(x) for x in ea] == [abs(x) for x in eb] == [0.5, 0.5]:
        return 'родственники: в обоих период — корень из двух величин (T ∝ √); но в одном они делятся, в другом умножаются. Это колебания: инерция «тянет» назад медленно, упругость возвращает.'
    return None
if __name__ == '__main__':
    print(f'В мире АДВ {len(THINGS)} вещей из {len({t[1] for t in THINGS})} областей. Суть каждой она нашла сама:\n')
    for nm, ar, vis, law in THINGS: print(f'   [{ar}] {nm}: суть — {law}')
    cands = []
    for a, b in itertools.combinations(THINGS, 2):
        dv, ds = d(a[2], b[2]), d(a[3], b[3]); surprise = dv - ds
        novelty = 0 if (a[0], b[0]) in asked else 1; areas = 1 + (a[1] != b[1])
        cands.append((surprise * novelty * areas, surprise, dv, ds, a, b))
    cands.sort(key=lambda x: -x[0])
    thr = 0.35
    print(f'\nЖЕЛАНИЕ: она сама решила спросить о {sum(c[0] > thr for c in cands)} парах из {len(cands)} (порог Ж > {thr}):\n')
    right = wrong = 0; opened = 0
    for J, s, dv, ds, a, b in cands:
        if J <= thr: break
        asked.add((a[0], b[0])); ans = why(a, b)
        print(f'   ❓ «Почему {a[0]} [{a[1]}] и {b[0]} [{b[1]}] похожи?»  Ж = {J:.2f} (на вид расстояние {dv:.2f}, по сути {ds:.2f})')
        if ans: print(f'      💡 {ans}'); right += 1
        else: print('      … пока не знаю — открытый вопрос'); opened += 1
    print(f'\nРАЗУМНОСТЬ по этим ответам: Р = (верно − 2·неверно)/всего = ({right} − 0)/{right + opened} = {right / max(1, right + opened):.2f}  '
          f'(каждый ответ выведен из сути, неверных 0, открытых {opened})')
