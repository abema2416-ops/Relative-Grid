# АДА на трудных задачах ДРУГОГО рода: ответ — объект или «нельзя». Каждое «нельзя» — с сертификатом DRAT,
# проверенным drat-trim; каждый найденный объект проверяется отдельной программой. Формат — четыре исхода.
import sys, os, time, itertools, subprocess, multiprocessing as mp
from pysat.solvers import Cadical153
DT = '/home/claude/dl/drat/src/drat-trim'
def run(cl, lim, tag):
    def job(q):
        s = Cadical153(bootstrap_with=cl, with_proof=True); r = s.solve()
        q.put((r, s.get_model() if r else None, None if r else s.get_proof()))
    q = mp.Queue(); p = mp.Process(target=job, args=(q,)); t = time.time(); p.start(); p.join(lim)
    if p.is_alive(): p.terminate(); p.join(); return None, None, time.time() - t
    r, model, proof = q.get(); dt = time.time() - t
    if not r:
        nv = max(abs(l) for c in cl for l in c)
        open(f'{tag}.cnf', 'w').write(f'p cnf {nv} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
        open(f'{tag}.drat', 'w').write('\n'.join(proof) + '\n')
        ok = 's VERIFIED' in subprocess.run([DT, f'{tag}.cnf', f'{tag}.drat', '-t', '1200'], capture_output=True, text=True).stdout
        os.remove(f'{tag}.cnf'); os.remove(f'{tag}.drat'); return ('нельзя', ok), None, dt
    return 'можно', model, dt
# --- Рамсей: 2-раскраска рёбер K_n без красной K_s и синей K_t ---
def ramsey(n, s, t):
    e = {}; [e.setdefault(p, len(e) + 1) for p in itertools.combinations(range(n), 2)]
    cl = [[-e[p] for p in itertools.combinations(S, 2)] for S in itertools.combinations(range(n), s)]
    cl += [[e[p] for p in itertools.combinations(S, 2)] for S in itertools.combinations(range(n), t)]
    cl.append([e[(0, 1)]])   # симметрия цветов не трогаем; закрепляем одно ребро — не теряет общности только при s=t
    if s != t: cl.pop()
    def chk(m):
        red = {p for p, v in e.items() if m[v - 1] > 0}
        return not any(all(p in red for p in itertools.combinations(S, 2)) for S in itertools.combinations(range(n), s)) and \
               not any(all(p not in red for p in itertools.combinations(S, 2)) for S in itertools.combinations(range(n), t))
    return cl, chk
# --- Эрдёш: последовательность ±1 длины n с отклонением ≤ C на всех подпоследовательностях x_d, x_2d, … ---
def erdos(n, C):
    from pysat.card import CardEnc  # не нужно: кодируем автоматом сумм
    nv = [n]; cl = []
    def new(): nv[0] += 1; return nv[0]
    for d in range(1, n + 1):
        idx = list(range(d, n + 1, d)); S = {0: None}   # состояние: частичная сумма ∈ [−C, C]
        cur = {0: None}
        st = {}
        prev = {s: None for s in range(-C, C + 1)}; prevv = {}
        # переменные u[k][s] = «после k шагов сумма равна s»
        u = [{s: new() for s in range(-C, C + 1)} for _ in range(len(idx) + 1)]
        cl.append([u[0][0]]); [cl.append([-u[0][s]]) for s in range(-C, C + 1) if s != 0]
        for k, x in enumerate(idx):
            for s in range(-C, C + 1):
                # x истина = +1
                if s + 1 <= C: cl.append([-u[k][s], -x, u[k + 1][s + 1]])
                else: cl.append([-u[k][s], -x])
                if s - 1 >= -C: cl.append([-u[k][s], x, u[k + 1][s - 1]])
                else: cl.append([-u[k][s], x])
    def chk(m):
        x = [1 if m[i] > 0 else -1 for i in range(n)]
        return all(abs(sum(x[i - 1] for i in range(d, k + 1, d))) <= C for d in range(1, n + 1) for k in range(d, n + 1, d))
    return cl, chk
# --- Пифагоровы тройки: 2-раскраска 1..n без одноцветной a²+b²=c² ---
def pyth(n):
    cl = []
    for a in range(1, n + 1):
        for b in range(a, n + 1):
            c = int((a * a + b * b) ** .5)
            if c <= n and c * c == a * a + b * b: cl += [[a, b, c], [-a, -b, -c]]
    def chk(m):
        col = [m[i] > 0 for i in range(n)]
        return all(not (col[a-1] == col[b-1] == col[int((a*a+b*b)**.5)-1]) for a in range(1, n+1) for b in range(a, n+1)
                   if int((a*a+b*b)**.5) <= n and int((a*a+b*b)**.5)**2 == a*a+b*b)
    return cl, chk
TASKS = [('Рамсей R(3,3): K5 без одноцветных треугольников', ramsey(5, 3, 3)), ('Рамсей R(3,3): K6', ramsey(6, 3, 3)),
         ('Рамсей R(3,4): K8', ramsey(8, 3, 4)), ('Рамсей R(3,4): K9', ramsey(9, 3, 4)),
         ('Рамсей R(3,5): K13', ramsey(13, 3, 5)), ('Рамсей R(3,5): K14', ramsey(14, 3, 5)),
         ('Рамсей R(4,4): K17', ramsey(17, 4, 4)), ('Рамсей R(4,4): K18', ramsey(18, 4, 4)),
         ('Эрдёш, отклонение ≤1: длина 11', erdos(11, 1)), ('Эрдёш, отклонение ≤1: длина 12', erdos(12, 1)),
         ('Эрдёш, отклонение ≤2: длина 1160', erdos(1160, 2)), ('Эрдёш, отклонение ≤2: длина 1161', erdos(1161, 2)),
         ('Пифагоровы тройки: раскраска 1..3000', pyth(3000)), ('Пифагоровы тройки: раскраска 1..7000', pyth(7000))]
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 600
for name, (cl, chk) in TASKS:
    r, model, dt = run(cl, LIM, 'tmp')
    if r is None: v = '4 НЕ НАЙДЕНО  ', f'не успела за {dt:.0f} с'
    elif r == 'можно': v = ('1 ДОКАЗАНО    ', f'объект найден, отдельная проверка: {chk(model)}') if chk(model) else ('ОШИБКА', 'объект не прошёл проверку')
    else: v = ('3 НЕТ РЕШЕНИЯ ', f'доказано, сертификат DRAT проверен: {r[1]}') if r[1] else ('2 НЕ ДОКАЗАНО ', 'решатель: нельзя, сертификат не прошёл')
    print(f'{v[0]}| {name}: {v[1]} ({dt:.1f} с)', flush=True)
