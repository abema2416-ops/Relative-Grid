# Детектор законов Ады. Ему дают только таблицу чисел — без подсказки, что от чего зависит.
# Он сам:
#   1) пробует каждую величину как «зависимую» и ищет формулу через остальные;
#   2) находит, какие величины в закон НЕ входят (лишние);
#   3) ищет сохраняющиеся величины (инварианты) в движении — то, что не меняется со временем;
#   4) проверяет каждый закон на второй половине данных, которую не видел при выводе;
#   5) сообщает всем: пишет найденное на общую доску законов (doska_zakonov.json),
#      которую читают остальные члены семьи Ады.
import math, random, json, os, itertools
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mir_fiziki import derive, pretty, terms, fit

R = random.Random(11); G = 9.81
HERE = os.path.dirname(os.path.abspath(__file__))
DOSKA = os.path.join(HERE, 'doska_zakonov.json')

def predict(best, D, target):
    vars_ = [k for k in D if k != target]; T = terms(vars_)
    _, _, (form, c), kind = best
    y = D[target]
    if kind == 'произведение':
        col = np.ones_like(y)
        for nm in form.split(' × '): col = col * T[nm](D)
        return c[0]*col
    parts = form.split(' + ')
    return sum((ci*(T[p](D) if p != '1' else 1) for ci, p in zip(c, parts)))

def used_vars(best, cols):
    form = best[2][0]
    return [v for v in cols if any(tok.split('^')[0].replace('sin(2·', '').replace('sin(', '').replace('°)', '') == v for tok in form.replace(' + ', ' × ').split(' × '))]

def detect(name, rows):
    cols = list(rows[0]); half = len(rows)//2
    A_ = {k: np.array([r[k] for r in rows[:half]], dtype=float) for k in cols}
    B_ = {k: np.array([r[k] for r in rows[half:]], dtype=float) for k in cols}
    found = []
    for target in cols:
        best = derive(rows[:half], target)
        if best is None: continue
        pred = predict(best, B_, target); y = B_[target]
        worst = float(np.max(abs(pred-y)/np.maximum(abs(y), 1e-9)))
        if worst < 0.03:
            uv = used_vars(best, [c for c in cols if c != target])
            if not uv: continue
            found.append({'опыт': name, 'закон': pretty(best, target), 'зависит от': uv,
                          'не влияет': [c for c in cols if c != target and c not in uv], 'проверка на новых данных': f'ошибка ≤ {worst*100:.2f}%', '_n': len(uv)})
    # оставить самые простые: для каждой группы переменных — один закон
    found.sort(key=lambda f: f['_n']); keep = []; seen = set()
    for f in found:
        key = frozenset(f['зависит от'] + [f['закон'].split(' =')[0]])
        if key in seen: continue
        seen.add(key); f.pop('_n'); keep.append(f)
    return keep

def invariants(name, rows):
    """Сохраняющиеся величины: комбинации, которые в одном опыте не меняются со временем."""
    cols = [c for c in rows[0] if c != 't']
    D = {k: np.array([r[k] for r in rows]) for k in cols}; T = {}
    for v in cols:
        T[v] = D[v]; T[v+'²'] = D[v]**2
    out = []
    names = list(T)
    for k in (1, 2, 3):
        for combo in itertools.combinations(names, k):
            if len({c.rstrip('²') for c in combo}) < k: continue
            if k == 1:
                v = T[combo[0]]
                if np.std(v) < 1e-6*max(1, abs(np.mean(v))): out.append(f'{combo[0]} = const ({np.mean(v):.4g})')
                continue
            # combo[0] = c0 + c1·combo[1] + …  ⇒  combo[0] − c1·combo[1] − … = c0
            c, err = fit([T[x] for x in combo[1:]] + [np.ones(len(rows))], T[combo[0]])
            resid = T[combo[0]] - np.column_stack([T[x] for x in combo[1:]] + [np.ones(len(rows))]) @ c
            if np.std(resid) < 1e-4*max(1, np.std(T[combo[0]])) and np.std(T[combo[0]]) > 1e-6:
                expr = combo[0] + ''.join(f' {"−" if ci > 0 else "+"} {abs(ci):.4g}·{x}' for ci, x in zip(c[:-1], combo[1:]))
                out.append(f'{expr} = const ({c[-1]:.4g})')
    # самые короткие сначала, без повторов по набору величин
    res = []; seen = set()
    for s in sorted(out, key=len):
        key = frozenset(t.strip('−+ ·0123456789.') for t in s.split('=')[0].split())
        if key in seen: continue
        seen.add(key); res.append(s)
    return res[:4]

# ---------- опыты, где Ада не знает, что от чего зависит ----------
def stol_mayatnik(n=60):
    return [{'L': (L := R.uniform(0.2, 5)), 'm': R.uniform(0.1, 10), 'цвет_шарика': R.randint(1, 7), 'T': 2*math.pi*math.sqrt(L/G)*(1+R.gauss(0, 0.002))} for _ in range(n)]

def stol_gaz(n=60):
    """Газ в сосуде: давление p, объём V, температура Te, число частиц N (закон pV = N·Te)."""
    rows = []
    for _ in range(n):
        N = R.uniform(1, 10); Te = R.uniform(200, 500); V = R.uniform(1, 20)
        rows.append({'N': N, 'Te': Te, 'V': V, 'p': N*Te/V*(1+R.gauss(0, 0.002))})
    return rows

def stol_om(n=60):
    """Цепь: напряжение U, сопротивление Rz, длина провода l (не влияет при заданном Rz), ток I."""
    return [{'U': (U := R.uniform(1, 220)), 'Rz': (Rz := R.uniform(1, 1000)), 'l': R.uniform(0.1, 10), 'I': U/Rz*(1+R.gauss(0, 0.002))} for _ in range(n)]

def polet(n=40):
    """Полёт камня: в каждый момент меряем x, y, vx, vy (без сопротивления воздуха)."""
    vx0, vy0 = 7.0, 15.0; rows = []
    for i in range(n):
        t = i*0.07
        rows.append({'t': t, 'x': vx0*t, 'y': vy0*t - G*t*t/2, 'vx': vx0, 'vy': vy0 - G*t})
    return rows

def main():
    board = {'законы': [], 'инварианты': []}
    for name, mk in [('маятник (с лишними величинами)', stol_mayatnik), ('газ в сосуде', stol_gaz), ('электрическая цепь', stol_om)]:
        laws = detect(name, mk())
        for L in laws:
            print(f"[{name}] {L['закон']} | зависит от: {', '.join(L['зависит от'])} | не влияет: {', '.join(L['не влияет']) or '—'} | {L['проверка на новых данных']}")
        board['законы'] += laws
    inv = invariants('полёт камня', polet())
    for s in inv: print('[полёт камня] сохраняется:', s)
    board['инварианты'] += [{'опыт': 'полёт камня', 'сохраняется': s} for s in inv]
    json.dump(board, open(DOSKA, 'w'), ensure_ascii=False, indent=1)
    print('Найденное записано на общую доску законов:', os.path.basename(DOSKA))

if __name__ == '__main__':
    main()
