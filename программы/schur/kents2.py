# АДА, кенты из данных (без выдумок): берёт частые узоры первых появлений у 4 цветов и проверяет их на 5 цветах, N=160.
import sys
exec(open('kents.py').read().split("if __name__")[0])
def firsts_part(v, N, k, P):  # первые появления цветов 0..len(P)-1 заданы; остальные — свободно (после предыдущего, по порядку)
    return [[v(p, c)] for c, p in enumerate(P)] + [[-v(x, c)] for c, p in enumerate(P) for x in range(1, p)]
lim = float(sys.argv[1])
cands = [(1, 2, 3, 13), (1, 2, 4, 6), (1, 2, 4, 7), (1, 2, 4, 8), (1, 2, 4, 5), (1, 2, 3, 10)]
for P in cands:
    r, t = timed(160, 5, lambda v, P=P: firsts_part(v, 160, 5, P), lim)
    print(f'N=160, кент «первые появления 4 цветов = {P}»: {r:9s} {t:6.1f} с', flush=True)
