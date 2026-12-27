# «Последний уровень»: несамопересекающиеся пути. Формулы не знает никто. АДА пробует свой метод (рекуррентность),
# охота его проверяет; затем — оценка константы роста μ (c_n ≈ A·μⁿ·n^(11/32)) методом отношений.
exec(open('ada_domino.py').read().split("if __name__")[0])
c = [1] + [int(l.split()[1]) for l in open('saw.txt')]
print('c(n):', c)
for learn in (12, len(c) - 4):
    rec = bm(c[:learn]); L = len(rec)
    ok = all(c[i] == sum(rec[j] * c[i - 1 - j] for j in range(L)) for i in range(L, len(c)))
    print(f'закон по {learn} членам: порядок {L}; охота на остальных: {"выжил" if ok else "УБИТ"}')
g = 11 / 32
est = [(c[n] / c[n - 2]) ** 0.5 / (n / (n - 2)) ** (g / 2) for n in range(10, len(c))]
print('μ по отношениям (с поправкой n^(11/32)):', [round(x, 5) for x in est[-6:]])
