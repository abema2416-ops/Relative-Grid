# АДА — «алгоритм для алгоритмов» (название автора). Проверка цикла на рельефах:
#  шаг 0 эталон: точные ℓ (полный перебор rel_fast16) — маленькие 3×6, 4×5 для учёбы;
#  шаг 2 классы без исключений на эталоне; шаг 3 охота на контрпример в БОЛЬШИХ таблицах 5×5 и 4×6;
#  шаг 5 диспетчер на невиданных 5×6: правила до охоты против выживших.
import itertools, math, random, json, sys
def load(fn):
    d = {}
    for line in open(fn):
        a, b = line.split(':'); d[tuple(map(int, a.split()))] = int(b)
    return d
exec(open('dispatcher.py').read().split('def classes')[0].split('signal.signal')[1].split('\n',1)[1])  # feats()
src = open('dispatcher.py').read(); exec('def mine' + src.split('def mine')[1].split("if __name__")[0])
learn = {**load('r36.txt'), **load('r45.txt')}
hunt = {**load('ex_5x5.txt'), **load('ex_4x6.txt')}
test = load('ex_5x6.txt')
print(f'шаг 0: учёба {len(learn)} фигур (3×6, 4×5), охота {len(hunt)} (5×5, 4×6), проверка {len(test)} (5×6)')
rules = mine(list(learn.items()))
print('\nшаг 2: гипотезы-классы без исключений на учёбе:')
for nm, p, f, sup, val in rules: print(f'   если {nm} → ℓ = {val}   ({sup} фигур)')
print('\nшаг 3: охота на контрпример в больших таблицах:')
surv = []; rep = []
for nm, p, f, sup, val in rules:
    fit = [(h, l) for h, l in hunt.items() if p(feats(h))]
    bad = [(h, l) for h, l in fit if l != val]
    rep.append({'rule': nm, 'value': val, 'fit': len(fit), 'bad': len(bad), 'example': bad[:1]})
    print(f'   {"УБИТО " if bad else "выжило"}  {nm} → {val}: подходит {len(fit)}, нарушений {len(bad)}' + (f', напр. {bad[0][0]} даёт ℓ = {bad[0][1]}' if bad else ''))
    if not bad and fit: surv.append((nm, p, val))
def run(rs):
    wrong = used = 0
    for h, l in test.items():
        F = feats(h)
        for nm, p, val in rs:
            if p(F):
                used += 1; wrong += (val != l); break
    return wrong, used
print(f'\nшаг 5: диспетчер на {len(test)} невиданных фигурах 5×6 (ответы правил против точной таблицы):')
a = run([(nm, p, val) for nm, p, f, sup, val in rules]); b = run(surv)
print(f'   все гипотезы (без охоты):   ответили правила {a[1]}, ошибок {a[0]}')
print(f'   только выжившие (с охотой): ответили правила {b[1]}, ошибок {b[0]}')
print('   остальные фигуры идут в общий алгоритм (полный перебор) — он точен, но медленнее')
json.dump({'rules': rep, 'all': a, 'survivors': b}, open('ada_result.json', 'w'), ensure_ascii=False, indent=1)
