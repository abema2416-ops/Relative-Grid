# Кент-срезка «симметрия» для Рамсея (урок: без неё K9 для R(3,4) не решается за 15 минут — решатель
# перебирает одни и те же раскраски, отличающиеся только номерами вершин).
# Срезка: строки смежности соседних вершин упорядочены лексикографически (строка i ≥ строки i+1 без столбцов i, i+1).
# Она верна: любую раскраску можно перенумеровать так, чтобы это выполнялось, — значит, решений не теряем.
import sys
exec(open('hard.py').read().split("TASKS = [")[0])
def lex_ge(A, B, nv):   # A ≥ B лексикографически; A, B — списки переменных; возвращает правила и новый счётчик
    cl = []; eq = None
    for a, b in zip(A, B):
        nv += 1; e = nv          # e = «до этого места равны»
        if eq is None: cl.append([e])
        # если равны до сих пор, то a ≥ b: (¬eq ∨ a ∨ ¬b)
        prev = eq if eq is not None else None
        if prev is None: cl.append([a, -b])
        else: cl.append([-prev, a, -b])
        # eq_next = prev ∧ (a ↔ b)
        nv += 1; nx = nv
        if prev is None: cl += [[-nx, a, -b], [-nx, -a, b], [nx, -a, -b], [nx, a, b]]
        else: cl += [[-nx, prev], [-nx, a, -b], [-nx, -a, b], [nx, -prev, -a, -b], [nx, -prev, a, b]]
        eq = nx
    return cl, nv
def ramsey_sym(n, s, t):
    cl, chk = ramsey(n, s, t)
    E = lambda i, j: (min(i, j) * (2 * n - min(i, j) - 1)) // 2 + (max(i, j) - min(i, j))   # номер ребра как в ramsey()
    nv = n * (n - 1) // 2
    for i in range(n - 1):
        cols = [k for k in range(n) if k not in (i, i + 1)]
        c2, nv = lex_ge([E(i, k) for k in cols], [E(i + 1, k) for k in cols], nv); cl += c2
    return cl, chk
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 900
for name, (n, s, t) in [('R(3,4): K9', (9, 3, 4)), ('R(3,5): K14', (14, 3, 5)), ('R(4,4): K18', (18, 4, 4))]:
    r, model, dt = run(ramsey_sym(n, s, t)[0], LIM, 'tmp_sym')
    print(f'{name} с кентом симметрии: {r if r else "не успела"} ({dt:.1f} с)', flush=True)
