# АДА: версии альфа → бета → … Каждая версия учится на журнале (где прошлая молчала или ошибалась),
# получает новую способность, и правило принимается ТОЛЬКО при 0 ошибок на ВСЕХ учебных таблицах.
# Проверка — на отложенных таблицах, которых она не видела (самые трудные: 5×6 и др.).
import itertools, math, json, sys, os
from functools import lru_cache
def load(fn):
    d = {}
    for line in open(fn):
        a, b = line.split(':'); d[tuple(map(int, a.split()))] = int(b)
    return d
TRAIN = ['r36.txt', 'r45.txt', 'ex_5x5.txt', 'ex_4x6.txt', 'ex_3x9.txt', 'ex_6x4.txt']
TEST = [f for f in ['ex_5x6.txt', 'ex_4x7.txt', 'ex_7x3.txt', 'ex_3x11.txt', 'ex_4x8.txt'] if os.path.exists(f) and os.path.getsize(f) > 0]
tr = {}; [tr.update(load(f)) for f in TRAIN]
te = {}; [te.update(load(f)) for f in TEST]
te = {h: l for h, l in te.items() if h not in tr}

@lru_cache(None)
def R(H):  # наименьшее число множителей, из произведений которых собираются все высоты > 1
    H = tuple(sorted(set(h for h in H if h > 1)))
    if not H: return 0
    M = max(H)
    for r in range(1, len(H) + 1):
        for fs in itertools.combinations_with_replacement(range(2, M + 1), r):
            pr = set()
            for k in range(1, r + 1):
                for sub in itertools.combinations(fs, k): pr.add(math.prod(sub))
            if all(h in pr for h in H): return r
    return len(H)
isp = lambda x: x > 1 and all(x % d for d in range(2, int(x**.5) + 1))
def feats(h):
    w = len(h); d = sorted(set(h)); M = max(h); m = min(h)
    runs = 1 + sum(a != b for a, b in zip(h, h[1:]))
    peaks = sum(1 for i in range(w) if (i == 0 or h[i] > h[i-1]) and (i == w-1 or h[i] > h[i+1]))
    big = [x for x in d if x > 1]
    return {'w': w, 'max': M, 'min': m, 'distinct': len(d), 'runs': runs, 'ones': h.count(1), 'n_max': h.count(M),
            'gcd': math.gcd(*h), 'peaks': peaks, 'valleys': runs - peaks - 0,
            'mono': int(all(a <= b for a, b in zip(h, h[1:])) or all(a >= b for a, b in zip(h, h[1:]))),
            'divmax': int(all(M % x == 0 for x in h)), 'R': R(tuple(h)), 'primes': sum(isp(x) for x in big),
            'chain': int(all(b % a == 0 for a, b in zip(big, big[1:]))), 'big': len(big),
            'ends_max': int(h[0] == M or h[-1] == M), 'sym': int(h == h[::-1])}
# значения-формулы, которые правило может выдавать (способность растёт с версией)
VAL_CONST = [(f'{c}', lambda F, c=c: c) for c in range(0, 8)]
VAL_FORM = [('distinct', lambda F: F['distinct']), ('distinct+1', lambda F: F['distinct'] + 1),
            ('1+R', lambda F: (F['w'] > 1) + F['R'] + 0), ('R+2', lambda F: F['R'] + 2), ('big+1', lambda F: F['big'] + 1),
            ('runs', lambda F: F['runs']), ('peaks+1', lambda F: F['peaks'] + 1), ('big', lambda F: F['big'])]
KEYS1 = ['w', 'max', 'min', 'distinct', 'runs', 'ones', 'n_max', 'gcd']
KEYS2 = KEYS1 + ['peaks', 'R', 'primes', 'big']
FLAGS1 = ['mono', 'divmax', 'ends_max']
FLAGS2 = FLAGS1 + ['chain', 'sym']
VERSIONS = [  # имя, ключи, флаги, значения, атомов в условии, учиться только на журнале?
    ('альфа',   KEYS1, FLAGS1, VAL_CONST,            2, False),
    ('бета',    KEYS1, FLAGS1, VAL_CONST,            2, True),
    ('гамма',   KEYS2, FLAGS2, VAL_CONST,            2, True),
    ('дельта',  KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 2, True),
    ('эпсилон', KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3, True),
    ('дзета',   KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3, True),
]
