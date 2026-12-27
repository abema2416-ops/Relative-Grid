# АДА + Помощник в одном цикле (идея автора):
#   Помощник непрерывно выдаёт гипотезы «если [условие], то ℓ = [формула]»;
#   АДА проверяет каждую на ВСЕХ точных таблицах рельефов (≈ 60 тыс. фигур) — 0 ошибок, ≥3 ширины, ≥50 фигур;
#   принятая гипотеза получает «штамп» — новую букву с номером — и навсегда записывается в библиотеку ada/library/библиотека.json.
import os, sys, json, time, itertools, glob
os.chdir('/home/claude/relative-grid/программы/v2')
exec(open('ada_90.py').read().split('\nseen = {}')[0])
LIB = '/home/claude/relative-grid/ada/library/библиотека.json'
lib = json.load(open(LIB)) if os.path.exists(LIB) else {'понятия': []}
used = {c['имя'] for c in lib['понятия']}
def next_name(letter):
    i = 1
    while f'{letter}{i}' in used: i += 1
    used.add(f'{letter}{i}'); return f'{letter}{i}'
D = {}
for f in ['r36.txt', 'r45.txt'] + sorted(glob.glob('ex_*.txt')):
    if os.path.getsize(f): D.update(load(f))
H = list(D); L = [D[h] for h in H]; t0 = time.time(); FS = [feats(h) for h in H]
print(f'данные: {len(H)} рельефов с точным ℓ; признаки за {time.time()-t0:.0f} с', flush=True)
W = [len(h) for h in H]; ALL = (1 << len(H)) - 1
def mask(p):
    m = 0
    for i, F in enumerate(FS):
        if p(F): m |= 1 << i
    return m
KEYS = KEYS4; atoms = []
for k in KEYS:
    vs = sorted({F[k] for F in FS})
    for c in vs[:12]:
        atoms.append((f'{k}={c}', mask(lambda F, k=k, c=c: F[k] == c)))
        atoms.append((f'{k}≥{c}', mask(lambda F, k=k, c=c: F[k] >= c)))
for f in FLAGS2: atoms += [(f, mask(lambda F, f=f: F[f] == 1)), ('не ' + f, mask(lambda F, f=f: F[f] == 0))]
forms = [(n, mask(lambda F, i=None, vf=vf: False)) for n, vf in []]
VALS = VAL_M + VAL_CONST + VAL_FORM
corr = []
for vn, vf in VALS:
    m = 0
    for i, F in enumerate(FS):
        if vf(F) == L[i]: m |= 1 << i
    corr.append((vn, m))
widths = {}
for w in set(W): widths[w] = mask(lambda F, w=w: F['w'] == w)
pc = lambda m: bin(m).count('1')
covered = 0; tried = accepted = 0; t0 = time.time()
for r in (1, 2):
    for c in itertools.combinations(range(len(atoms)), r):
        m = ALL
        for j in c: m &= atoms[j][1]
        if pc(m) < 50: continue
        for vn, cm in corr:
            tried += 1
            if m & ~cm == 0 and sum(1 for w in widths.values() if m & w) >= 3:
                gain = m & ~covered
                if pc(gain) >= 50:
                    nm = next_name('Λ'); covered |= m; accepted += 1
                    lib['понятия'].append({'имя': nm, 'утверждение': f'если {" и ".join(atoms[j][0] for j in c)}, то ℓ = {vn}',
                        'проверено_на': pc(m), 'исход': 2, 'задача': 'рельефы теории сетки'})
                break
dt = time.time() - t0
print(f'Помощник выдал {tried} гипотез за {dt:.0f} с ({tried/dt:.0f} в секунду); АДА приняла {accepted} новых понятий; покрыто {pc(covered)/len(H):.1%} всех фигур')
for c in lib['понятия'][-accepted:][:12]: print(f"   {c['имя']}: {c['утверждение']}  ({c['проверено_на']} фигур)")
json.dump(lib, open(LIB, 'w'), ensure_ascii=False, indent=1)
print('библиотека:', len(lib['понятия']), 'понятий,', os.path.getsize(LIB), 'байт')
