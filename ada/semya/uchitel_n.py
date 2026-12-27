# УЧИТЕЛЬ НА n ШАГОВ. Подсказка-остаток повторяется сколько угодно раз:
#   r0 = a,  r1(n) = r0(n) − k1·r0(n−1),  r2(n) = r1(n) − k2·r1(n−1), …  (k = 1, 2, 3, −1, −2)
# пока остаток не станет простой формулой от одного n (или нулём). Тогда цепочка сворачивается обратно
# в одну формулу для a(n): (1 − k1·E)(1 − k2·E)…(1 − kd·E) a = R(n), E — «шаг назад».
# Глубина d не задана заранее: Учитель идёт вглубь, пока хватает видимых чисел (каждый шаг съедает одно число).
import sys, time, json, itertools
sys.argv = sys.argv[:1]
import obuchenie as O
KS = (1, 2, 3, -1, -2)
def explicit_exprs(maxsize=5):
    """Все маленькие формулы только от n и чисел 1, 2, 3 (без предыдущих членов)."""
    level = {1: ['n', '0', '1', '2', '3']}
    for s in range(3, maxsize + 1, 2):
        level[s] = [(op, x, y) for ls in range(1, s - 1, 2) for x in level[ls] for y in level[s - 1 - ls] for op in O.OPS]
    return [e for s in sorted(level) for e in level[s]]
EXPL = explicit_exprs()
def ev(e, n):
    return O.evaluate(e, n, [], {}) if e != '0' else 0
def fit_explicit(r, pts):
    for e in EXPL:
        try:
            if all(ev(e, p) == r[p] for p in pts): return e
        except Exception: continue
    return None
def poly(ks):   # коэффициенты (1 − k1 E)…(1 − kd E): c[0] = 1, c[1], …, c[d]
    c = [1]
    for k in ks: c = [a - k * b for a, b in zip(c + [0], [0] + c)]
    return c
def build(ks, R):   # a(n) = −c1·A1 − c2·A2 − … + R(n)
    c = poly(ks); e = R if R != '0' else None
    for j in range(1, len(c)):
        if c[j] == 0: continue
        term = (('·', f'A{j}', str(-c[j])) if -c[j] not in (1,) else f'A{j}')
        if -c[j] < 0: term = ('·', f'A{j}', ('−', '0', str(c[j]))) if c[j] != 1 else ('−', '0', f'A{j}')
        e = term if e is None else ('+', e, term)
    return e if e is not None else '0'
def teach(seq, seen, maxdepth=6):
    for d in range(0, maxdepth + 1):          # сначала самые короткие цепочки
        if seen - d < 3: return None, d, 'мало видимых чисел для такой глубины'
        for ks in itertools.product(KS, repeat=d):
            if d and any(ks[i] > ks[i + 1] for i in range(d - 1)): continue   # порядок шагов не важен
            r = list(seq[:seen]); start = 0
            for k in ks:
                r = [None] * (start + 1) + [r[i] - k * r[i - 1] for i in range(start + 1, seen)]; start += 1
            pts = list(range(d, seen))
            R = fit_explicit(r, pts)
            if R is None: continue
            e = build(ks, R)
            O.SEEN = seen
            try:
                if O.holds(e, seq, {}): return (e, ks, R), d, None
            except Exception: pass
    return None, maxdepth, 'не нашёл за 6 шагов'
TEST = {
 'n·2ⁿ+1': lambda n: n * 2**n + 1, 'n²·2ⁿ': lambda n: n * n * 2**n, 'n³': lambda n: n**3, 'n⁴+n': lambda n: n**4 + n,
 '2ⁿ+3ⁿ+n': lambda n: 2**n + 3**n + n, 'n²·3ⁿ+1': lambda n: n * n * 3**n + 1, '(−1)ⁿ·n²': lambda n: (-1)**n * n * n,
 'n³·2ⁿ': lambda n: n**3 * 2**n, 'n⁵': lambda n: n**5, 'Фибоначчи': None,
}
if __name__ == '__main__':
    fib = O.rec_seq(lambda a: a[-1] + a[-2], [0, 1], 20)
    out = {}
    for name, f in TEST.items():
        seq = fib if f is None else [f(n) for n in range(20)]
        t0 = time.time(); res = None
        for seen in range(6, 13):            # сколько чисел пришлось показать
            res, d, why = teach(seq, seen)
            if res: break
        if res:
            e, ks, R = res
            steps = ' → '.join(f'вычти {k}·пред.' for k in ks) or 'без шагов'
            print(f'{name}: {d} шагов ({steps}), остаток R(n) = {O.show(R)}; видел {seen} чисел; проверено на {20 - seen} невиданных ✔  ({time.time()-t0:.1f} с)')
            out[name] = {'шагов': d, 'шаги_k': ks, 'остаток': O.show(R), 'видел': seen, 'формула': O.show(e)}
        else:
            print(f'{name}: не решил ({why})'); out[name] = None
    json.dump(out, open('учитель_n.json', 'w'), ensure_ascii=False, indent=1)
