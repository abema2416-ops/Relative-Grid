# АДА: поколения задач для Kaggle (Run All). Каждое поколение труднее; ответы АДА проверяются ядром потом.
#   Поколение 1: домино m×n, m до 12 — АДА ищет закон для каждой ширины, охота проверяет.
#   Поколение 2: пути без самопересечений в 3D (кубическая решётка) — есть ли простой закон, оценка роста.
#   Поколение 3: Шур, 5 цветов — РАЗНООБРАЗНАЯ выборка решений (много процессов, каждый со своими случайными
#                закреплениями), кенты «общая часть» на ней, проверка: ускоряют ли поиск на N=135..160.
# Итог пишется в ada_generations.json.
import os, sys, time, json, random, subprocess, multiprocessing as mp
from fractions import Fraction
from functools import lru_cache
from collections import Counter
try:
    from pysat.solvers import Cadical153
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'python-sat']); from pysat.solvers import Cadical153
CORES = max(1, os.cpu_count() or 1); OUT = {}
QUICK = os.environ.get('ADA_QUICK') == '1'      # короткий прогон для проверки
def bm(s):
    s = [Fraction(x) for x in s]; C, B = [Fraction(1)], [Fraction(1)]; L, m, b = 0, 1, Fraction(1)
    for i in range(len(s)):
        d = s[i] + sum(C[j] * s[i - j] for j in range(1, L + 1))
        if d == 0: m += 1; continue
        T = C[:]; coef = d / b; C = C + [Fraction(0)] * (len(B) + m - len(C))
        for j in range(len(B)): C[j + m] -= coef * B[j]
        if 2 * L <= i: L, B, b, m = i + 1 - L, T, d, 1
        else: m += 1
    return [-c for c in C[1:L + 1]]
def law(seq, learn, hunt):
    while True:
        rec = bm(seq[:learn]); L = len(rec)
        ok = all(seq[i] == sum(rec[j] * seq[i-1-j] for j in range(L)) for i in range(L, min(len(seq), learn + hunt)))
        if ok or 2 * learn + hunt > len(seq): return rec, ok, learn
        learn *= 2
# ---------- поколение 1 ----------
def tilings(m, n):
    @lru_cache(None)
    def go(col, mask):
        if col == n: return 1 if mask == 0 else 0
        res = 0
        def fill(r, cur, nxt):
            nonlocal res
            if r == m: res += go(col + 1, nxt); return
            if cur >> r & 1: fill(r + 1, cur, nxt); return
            fill(r + 1, cur, nxt | 1 << r)
            if r + 1 < m and not cur >> (r + 1) & 1: fill(r + 2, cur, nxt)
        fill(0, mask, 0); return res
    return go(0, 0)
def gen1():
    res = {}; M = 8 if QUICK else 12
    for m in range(2, M + 1):
        t = time.time(); seq = [tilings(m, n) for n in range(0, 16 * 2 ** max(0, (m - 5) // 2) + 20)]
        rec, ok, learn = law(seq, 16, 14)
        res[m] = {'order': len(rec), 'survived': ok, 'learned_on': learn, 'integer': all(c.denominator == 1 for c in rec), 'sec': round(time.time() - t, 1)}
        print(f'[1] домино {m}×n: закон порядка {len(rec)}, выжил={ok}, целые={res[m]["integer"]}, учёба {learn} членов, {res[m]["sec"]} с', flush=True)
    return res
# ---------- поколение 2 ----------
SAW3 = r'''
#include <stdio.h>
#include <stdlib.h>
#define S 48
static char v[S][S][S]; static long long c[40]; static int N;
static void go(int x,int y,int z,int d){c[d]++; if(d==N)return;
 static const int D[6][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
 for(int k=0;k<6;k++){int a=x+D[k][0],b=y+D[k][1],e=z+D[k][2]; if(!v[a][b][e]){v[a][b][e]=1;go(a,b,e,d+1);v[a][b][e]=0;}}}
int main(int q,char**w){N=atoi(w[1]);int m=S/2;v[m][m][m]=1;v[m+1][m][m]=1;go(m+1,m,m,1);for(int d=1;d<=N;d++)printf("%lld\n",c[d]*6);}
'''
def gen2():
    open('saw3.c', 'w').write(SAW3); subprocess.run(['gcc', '-O3', '-march=native', '-o', 'saw3', 'saw3.c'], check=True)
    n = 10 if QUICK else 15; t = time.time()
    c = [1] + [int(x) for x in subprocess.run(['./saw3', str(n)], capture_output=True, text=True).stdout.split()]
    rec, ok, learn = law(c, max(6, len(c) // 2), 99)
    mu = [(c[k] / c[k - 2]) ** 0.5 for k in range(6, len(c))]
    print(f'[2] пути в 3D до n={n} ({time.time()-t:.0f} с): {c}; закон выжил={ok}; рост по отношениям: {[round(x,4) for x in mu[-4:]]}', flush=True)
    return {'counts': c, 'law_survived': ok, 'mu_ratio': mu[-4:]}
# ---------- поколение 3 ----------
def base(N, k):
    v = lambda x, c: (x - 1) * k + c + 1; cl = []
    for x in range(1, N + 1):
        cl.append([v(x, c) for c in range(k)])
        for a in range(k):
            for b in range(a + 1, k): cl.append([-v(x, a), -v(x, b)])
    for a in range(1, N + 1):
        for b in range(a, N + 1 - a):
            for c in range(k): cl.append([-v(a, c), -v(b, c), -v(a + b, c)])
    for x in range(1, N + 1):
        for c in range(1, k): cl.append([-v(x, c)] + [v(y, c - 1) for y in range(1, x)])
    return v, cl
def sample_worker(args):
    N, seed = args; rng = random.Random(seed); v, cl = base(N, 5)
    ass = [v(x, rng.randrange(5)) for x in rng.sample(range(15, N + 1), 2)]
    s = Cadical153(bootstrap_with=cl)
    if not s.solve(assumptions=ass): return None
    m = set(l for l in s.get_model() if l > 0); return tuple(next(c for c in range(5) if v(x, c) in m) for x in range(1, N + 1))
def timed_solve(N, fixed, lim):
    def job(q):
        v, cl = base(N, 5); cl += [[v(x, c)] for x, c in fixed.items() if x <= N]; q.put(Cadical153(bootstrap_with=cl).solve())
    q = mp.Queue(); p = mp.Process(target=job, args=(q,)); t = time.time(); p.start(); p.join(lim)
    if p.is_alive(): p.terminate(); p.join(); return 'не успел', time.time() - t
    return ('найдено' if q.get() else 'нет'), time.time() - t
def gen3():
    NL = 120; NS = 60 if QUICK else 600; per = 20 if QUICK else 60; lim = 30 if QUICK else 900
    sols = set(); t = time.time()
    with mp.Pool(CORES) as pool:
        it = pool.imap_unordered(sample_worker, [(NL, s) for s in range(NS)])
        while True:
            try: r = it.next(timeout=per)
            except StopIteration: break
            except mp.TimeoutError: break
            if r: sols.add(r)
    sols = list(sols); print(f'[3] разнообразная выборка N={NL}: {len(sols)} разных решений за {time.time()-t:.0f} с', flush=True)
    if not sols: return {'samples': 0}
    cnt = [Counter(s[x] for s in sols) for x in range(NL)]
    fixed = {x + 1: c.most_common(1)[0][0] for x, c in enumerate(cnt) if c.most_common(1)[0][1] == len(sols)}
    pre = 0
    while pre + 1 in fixed: pre += 1
    print(f'    общая часть во всех решениях: {len(fixed)} чисел; сплошное начало 1..{pre}', flush=True)
    res = {'samples': len(sols), 'common': len(fixed), 'prefix': pre, 'tests': {}}
    for N in ((135,) if QUICK else (135, 145, 160)):
        for name, K in (('без кентов', {}), (f'начало 1..{pre}', {x: fixed[x] for x in range(1, pre + 1)}), ('вся общая часть', fixed)):
            r, tt = timed_solve(N, K, lim); res['tests'][f'{N} {name}'] = (r, round(tt))
            print(f'    N={N}, {name:16s}: {r:9s} {tt:6.0f} с', flush=True)
    return res
if __name__ == '__main__':
    print('ядер:', CORES, '| быстрый режим' if QUICK else '', flush=True)
    for name, f in (('поколение 1', gen1), ('поколение 2', gen2), ('поколение 3', gen3)):
        try: OUT[name] = f()
        except Exception as e: OUT[name] = {'error': repr(e)}; print(name, 'ошибка:', e, flush=True)
        json.dump(OUT, open('ada_generations.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print('готово: ada_generations.json')
