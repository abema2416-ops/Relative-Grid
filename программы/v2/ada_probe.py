exec(open('ada_tao.py').read().split('\nseen = {}')[0])
import glob
allt = {}
for f in ['r36.txt','r45.txt']+glob.glob('ex_*.txt'):
    if os.path.getsize(f): allt.update(load(f))
FS = {h: feats(h) for h in allt}
cands = {
 'distinct': lambda F: F['distinct'], '1+R': lambda F: (F['w']>1)+F['R'], 'big+1': lambda F: F['big']+(F['w']>1),
 'min(distinct,1+R)': lambda F: min(F['distinct'], (F['w']>1)+F['R']),
 'max(distinct,1+R)': lambda F: max(F['distinct'], (F['w']>1)+F['R']),
 'min(d,1+R,runs)': lambda F: min(F['distinct'], (F['w']>1)+F['R'], F['runs']),
}
for n, f in cands.items():
    ok = sum(f(FS[h]) == l for h, l in allt.items()); lo = sum(f(FS[h]) > l for h, l in allt.items())
    print(f'{n:20s} точно {ok/len(allt):.1%}   завышает {lo/len(allt):.1%}')
# нижние оценки: верны ли всегда?
for n in ['min(distinct,1+R)', 'min(d,1+R,runs)']:
    f = cands[n]; print(n, 'всегда ≥ ℓ?', all(f(FS[h]) >= l for h, l in allt.items()))
lb = lambda F: (F['w']>1) + (F['max']>1)
print('LB=оси всегда ≤ ℓ?', all(lb(FS[h]) <= l for h,l in allt.items()), len(allt))
f = cands['min(distinct,1+R)']
print('ℓ < min(distinct,1+R):', sum(f(FS[h]) > l for h,l in allt.items()), 'ℓ > min:', sum(f(FS[h]) < l for h,l in allt.items()))
gap = {}
for h,l in allt.items(): gap[l-f(FS[h])] = gap.get(l-f(FS[h]),0)+1
print('ℓ − min(distinct,1+R):', gap)
