# АДА на самых трудных фигурах: максимальное ℓ, простые высоты, «злые» признаки.
import json
exec(open('ada.py').read().split("print(f'шаг 0")[0])
tabs = {n: load(f'ex_{n}.txt') for n in ('5x5','4x6','5x6','4x7','3x9','6x4')}
learn = {**load('r36.txt'), **load('r45.txt')}
rules = mine(list(learn.items()))
hunt = {**tabs['5x5'], **tabs['4x6']}
surv = [(nm,p,v) for nm,p,f,s,v in rules if not any(l!=v for h,l in hunt.items() if p(feats(h)))]
def ada(h):
    F=feats(h)
    for nm,p,v in surv:
        if p(F): return v, nm
    return None, 'перебор'
isprime=lambda x: x>1 and all(x%d for d in range(2,x))
for name in ('5x6','4x7','3x9','6x4'):
    T=tabs[name]; M=max(T.values())
    groups = {
      f'максимальное ℓ={M}': [h for h,l in T.items() if l==M],
      'все высоты разные': [h for h in T if len(set(h))==len(h)],
      'есть 1 и все остальные простые': [h for h in T if 1 in h and all(isprime(x) for x in h if x>1)],
      'весь стол': list(T)}
    print(f'\n== {name}: {len(T)} фигур, ℓ от {min(T.values())} до {M}')
    for g,hs in groups.items():
        if not hs: continue
        ans=[(h,ada(h)) for h in hs]; by=[(h,v,nm) for h,(v,nm) in ans if v is not None]
        bad=[(h,v,T[h]) for h,v,nm in by if v!=T[h]]
        print(f'   {g:32s}: {len(hs):5d} фигур, правила ответили {len(by):5d}, ошибок {len(bad)}' + (f'  напр. {bad[0]}' if bad else ''))
    print('   самые трудные, примеры:', [h for h,l in T.items() if l==M][:4])
