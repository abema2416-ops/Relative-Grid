# Генератор предложил леммы (по скелетам (4,5,6) и (5,6,7)); АДА проверяет их на всех тройках s<t<u с N≤LIM.
# Лемма 1: в любой раскраске 1..N−1 числа 1..s−2 — цвета A.
# Лемма 2: числа s−1 .. (s−1)(t−1)−1 — цвета B, кроме, может быть, отдельных точек (считаем долю).
# Лемма 3: блок A длины s−2, начиная с (s−1)(t−1).
# Лемма 4: зеркальность: число x и N−x закреплены одинаково.
import sys
exec(open('as_backbone.py').read().split("for ts in")[0])
LIM = int(sys.argv[1]); ok = {1: 0, 3: 0, 4: 0}; tot = 0; b2 = []
for s in range(4, 12):
    for t in range(s + 1, 20):
        for u in range(t + 1, 40):
            N = s*t*u - t*u - u - 1
            if N > LIM: continue
            f = backbone(N - 1, (s, t, u)); tot += 1; p = (s - 1) * (t - 1)
            L1 = all(f.get(x) == 'A' for x in range(1, s - 1))
            L3 = all(f.get(x) == 'A' for x in range(p, p + s - 2))
            L4 = all(f.get(x) == f.get(N - x) for x in range(1, N))
            share = sum(f.get(x) == 'B' for x in range(s - 1, p)) / (p - s + 1)
            ok[1] += L1; ok[3] += L3; ok[4] += L4; b2.append(share)
            print(f'({s},{t},{u}) N={N}: Л1 {L1}, Л2 доля B {share:.2f}, Л3 {L3}, Л4 {L4}', flush=True)
print(f'\nтроек {tot}: Лемма 1 верна в {ok[1]}, Лемма 3 в {ok[3]}, Лемма 4 в {ok[4]}; Лемма 2: доля B от {min(b2):.2f} до {max(b2):.2f}')
