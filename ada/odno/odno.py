# «ИЗ ОДНОГО — ВСЁ» (мысль Зафарова Мухаммада). АДА получает ОДИН кирпич — NAND («не-И»: 0 только когда оба 1).
# Круг 1: из одного NAND она сама строит другие действия логики и называет их своими буквами Ж1, Ж2, …
#         (что это за действия — «НЕ», «И», «ИЛИ»… — подписываю я, по таблице; АДА этих слов не знает).
#         Ядро проверяет каждый новый кирпич на всех входах.
# Круг 2: трудные задачи на 4 входа. Сначала только с NAND, потом с изобретёнными кирпичами.
import time, itertools
def tables(n):
    full = (1 << (1 << n)) - 1
    xs = [sum(1 << r for r in range(1 << n) if r >> i & 1) for i in range(n)]
    return full, xs
NAMES2 = {}   # для подписи человеком
def search(target, ops, n, maxcost, tlimit):
    full, xs = tables(n); t0 = time.time(); explored = 0
    level = {0: {x: f'x{i}' for i, x in enumerate(xs)}}; best = {x: 0 for x in xs}
    if target in best: return level[0][target], 0, explored
    for c in range(1, maxcost + 1):
        level[c] = {}
        for name, ar, f, oc in ops:
            if ar == 1:
                for ta, ea in list(level.get(c - oc, {}).items()):
                    explored += 1; t = f(ta) & full
                    if t not in best: best[t] = c; level[c][t] = (name, ea)
                    if t == target: return level[c][t], c, explored
            else:
                for c1 in range(0, c - oc + 1):
                    c2 = c - oc - c1
                    if c2 < c1: break
                    for ta, ea in list(level.get(c1, {}).items()):
                        for tb, eb in list(level.get(c2, {}).items()):
                            explored += 1; t = f(ta, tb) & full
                            if t not in best: best[t] = c; level[c][t] = (name, ea, eb)
                            if t == target: return level[c][t], c, explored
                        if time.time() - t0 > tlimit: return None, c, explored
    return None, maxcost, explored
def show(e):
    if isinstance(e, str): return e
    return f'{e[0]}(' + ', '.join(show(x) for x in e[1:]) + ')'
def nand_count(e, lib):
    if isinstance(e, str): return 0
    return (1 if e[0] == 'NAND' else lib[e[0]][1]) + sum(nand_count(x, lib) for x in e[1:])
def as_op(expr, ops_by):
    """Выученная схема над x0, x1 → новое действие над любыми a, b."""
    def ev(e, a, b):
        if e == 'x0': return a
        if e == 'x1': return b
        f = ops_by[e[0]]
        return f(*(ev(x, a, b) for x in e[1:]))
    return lambda a, b=0: ev(expr, a, b)
if __name__ == '__main__':
    NAND = ('NAND', 2, lambda a, b: ~(a & b), 1)
    ops = [NAND]; by = {'NAND': NAND[2]}; lib = {}
    full2, (a2, b2) = tables(2)
    TARGETS = [('НЕ x', ~a2), ('И', a2 & b2), ('ИЛИ', a2 | b2), ('ИСКЛЮЧАЮЩЕЕ ИЛИ', a2 ^ b2), ('РАВНО', ~(a2 ^ b2)), ('ЕСЛИ…ТО', ~a2 | b2), ('НИ…НИ', ~(a2 | b2))]
    print('КРУГ 1. АДА знает только NAND и сама строит из него:')
    for k, (label, tt) in enumerate(TARGETS, 1):
        tt &= full2
        e, c, ex = search(tt, ops, 2, 12, 30)
        nm = f'Ж{k}'; f = as_op(e, by)
        ok = all((f(x, y) & 1) == ((tt >> (x + 2 * y)) & 1) for x in (0, 1) for y in (0, 1))
        ar = 1 if 'x1' not in show(e) else 2
        lib[nm] = (e, nand_count(e, lib)); by[nm] = f; ops.append((nm, ar, f, 1))
        print(f'   {nm} = {show(e)}   [{lib[nm][1]} NAND; Ядро: {"верно на всех входах ✔" if ok else "ОШИБКА"}]   ← это оказалось «{label}»')
    print(f'\nКРУГ 2. Трудные задачи на 4 входа (65 536 возможных таблиц). Лимит — 25 с на задачу.')
    full4, x = tables(4)
    HARD = [('чётность 4 входов (сумматор без переноса)', x[0] ^ x[1] ^ x[2] ^ x[3]),
            ('большинство из трёх (перенос в сумматоре)', (x[0] & x[1]) | (x[1] & x[2]) | (x[0] & x[2])),
            ('два двухбитных числа равны', ~((x[0] ^ x[2]) | (x[1] ^ x[3]))),
            ('выбор: если x2, то x0, иначе x1', (x[2] & x[0]) | (~x[2] & x[1])),
            ('ровно один из четырёх', sum(1 << r for r in range(16) if bin(r).count('1') == 1))]
    for label, tt in HARD:
        tt &= full4
        e1, c1, ex1 = search(tt, [NAND], 4, 30, 25)
        e2, c2, ex2 = search(tt, ops, 4, 30, 25)
        a = f'нашла за {ex1:,} проб' if e1 else f'НЕ нашла за 25 с ({ex1:,} проб)'
        b = f'нашла за {ex2:,} проб: {show(e2)}' if e2 else f'не нашла ({ex2:,} проб)'
        print(f'   {label}\n      только NAND: {a}\n      с изобретёнными кирпичами: {b}')
