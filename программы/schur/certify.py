# Логическое ядро сильнее: каждое «нельзя» получает ДОКАЗАТЕЛЬСТВО-ФАЙЛ (DRAT), которое проверяет
# независимая программа drat-trim (М. Хёле). Тогда «доказано» — не слово решателя, а проверенный сертификат.
import sys, os, subprocess, time
exec(open('gschur.py').read().split("if __name__")[0])
from pysat.solvers import Cadical153
DT = '/home/claude/dl/drat/src/drat-trim'; os.makedirs('certs', exist_ok=True)
def certify(N, ts):
    a, cl = build(N, ts); nv = max(abs(l) for c in cl for l in c)
    tag = f'{"_".join(map(str, ts))}_N{N}'; cnf, prf = f'certs/{tag}.cnf', f'certs/{tag}.drat'
    with open(cnf, 'w') as f:
        f.write(f'p cnf {nv} {len(cl)}\n'); f.writelines(' '.join(map(str, c)) + ' 0\n' for c in cl)
    s = Cadical153(bootstrap_with=cl, with_proof=True); r = s.solve()
    if r: return 'раскрашивается', None
    open(prf, 'w').write('\n'.join(s.get_proof()) + '\n')
    out = subprocess.run([DT, cnf, prf, '-t', '600'], capture_output=True, text=True).stdout
    ok = 's VERIFIED' in out
    os.remove(cnf)
    return ('ПРОВЕРЕНО' if ok else 'НЕ ПРОВЕРЕНО'), os.path.getsize(prf)
cases = [tuple(map(int, c.split(','))) for c in open('grid_cases.txt').read().split()]
known = [(4,4,4),(4,4,5),(4,4,6),(4,4,7),(4,5,5),(4,5,6),(4,5,7),(4,6,6),(5,5,5),(5,5,6),(6,6,6),(4,4,8),(4,4,9),(4,4,10),(4,5,8),(4,6,7)]
done = ok = 0; t0 = time.time()
for ts in known + cases:
    s_, t, u = ts; N = s_*t*u - t*u - u - 1
    r, sz = certify(N, ts); done += 1; ok += (r == 'ПРОВЕРЕНО')
    print(f'{ts} N={N}: {r}' + (f', доказательство {sz//1024} КБ' if sz else ''), flush=True)
print(f'\nвсего {done}, проверенных сертификатов {ok}, {time.time()-t0:.0f} с')
