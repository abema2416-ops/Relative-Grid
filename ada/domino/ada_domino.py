# АДА на задаче из памяти: число замощений прямоугольника m×n домино 1×2.
# Ядро L: точный счёт (профильная динамика — перебор с памятью).  Правило r: АДА ищет закон сама —
# минимальную линейную рекуррентность (алгоритм Берлекэмпа–Мэсси по точным дробям) по первым членам,
# потом ОХОТА: проверка закона на следующих членах, которых она не видела.
from fractions import Fraction
from functools import lru_cache
import math, sys
def tilings(m, n):
    @lru_cache(None)
    def go(col, mask):
        if col == n: return 1 if mask == 0 else 0
        res = 0
        def fill(r, cur, nxt):
            nonlocal res
            if r == m: res += go(col + 1, nxt); return
            if cur >> r & 1: fill(r + 1, cur, nxt); return
            fill(r + 1, cur, nxt | 1 << r)                           # лежит горизонтально (выступает в след. столбец)
            if r + 1 < m and not cur >> (r + 1) & 1: fill(r + 2, cur, nxt)  # стоит вертикально
        fill(0, mask, 0); return res
    return go(0, 0)
def bm(s):   # Берлекэмп–Мэсси: наименьшая рекуррентность s[i] = c1 s[i-1] + … + cL s[i-L]
    s = [Fraction(x) for x in s]; C, B = [Fraction(1)], [Fraction(1)]; L, m, b = 0, 1, Fraction(1)
    for i in range(len(s)):
        d = s[i] + sum(C[j] * s[i - j] for j in range(1, L + 1))
        if d == 0: m += 1; continue
        T = C[:]; coef = d / b; C = C + [Fraction(0)] * (len(B) + m - len(C))
        for j in range(len(B)): C[j + m] -= coef * B[j]
        if 2 * L <= i: L, B, b, m = i + 1 - L, T, d, 1
        else: m += 1
    return [-c for c in C[1:L + 1]]
def kasteleyn(m, n):
    p = 1.0
    for j in range(1, math.ceil(m / 2) + 1):
        for k in range(1, math.ceil(n / 2) + 1):
            p *= 4 * math.cos(math.pi * j / (m + 1)) ** 2 + 4 * math.cos(math.pi * k / (n + 1)) ** 2
    return round(p)
if __name__ == '__main__':
    LEARN, HUNT = 16, 14
    for m in range(1, 11):
        learn = LEARN
        while True:   # журнал: если охота убила закон — учиться на вдвое большем числе членов
            seq = [tilings(m, n) for n in range(0, learn + HUNT)]
            rec = bm(seq[:learn])
            L = len(rec); ok = all(seq[i] == sum(rec[j] * seq[i - 1 - j] for j in range(L)) for i in range(L, len(seq)))
            if ok or learn >= 128: break
            print(f'   m={m}: закон по {learn} членам убит охотой → учусь на {2*learn}', flush=True); learn *= 2
        txt = ' + '.join(f'{c}·a(n−{j+1})' for j, c in enumerate(rec) if c != 0)
        print(f'm={m}: первые {seq[:9]} …  закон АДА: a(n) = {txt}   (порядок {L}); охота на n={LEARN}..{LEARN+HUNT-1}: {"выжил" if ok else "УБИТ"}', flush=True)
    bad = [(m, n) for m in range(1, 9) for n in range(1, 13) if tilings(m, n) != kasteleyn(m, n)]
    print('сверка с формулой Кастелейна (1961) для всех m≤8, n≤12:', 'совпало везде' if not bad else bad)
