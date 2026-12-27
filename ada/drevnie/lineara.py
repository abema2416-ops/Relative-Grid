# ЛИНЕЙНОЕ ПИСЬМО А (Крит, ~1800–1450 до н. э.), НЕ РАСШИФРОВАНО. Данные: pyaegean 0.85.3 (1721 надпись, корпус GORILA).
# АДА НЕ видит переводов и подсказок учёных (поле «translations» не читается), значки-рисунки (логограммы)
# переименованы в безликие Λ1, Λ2… Она видит только: слова (слоги), числа, логограммы и их порядок.
# Помощник-1 даёт каждому слову догадки о смысле:
#   «итого выше» — число после слова = сумме всех чисел ВЫШЕ на табличке;
#   «итого с прошлого итога» — = сумме чисел после предыдущего такого же слова;
#   «итого ниже» — = сумме всех чисел НИЖЕ.
# Ядро: (1) сравнение со случайностью: числа перемешиваются внутри табличек 2000 раз — как часто так совпало бы случайно;
#       (2) «правильно ли мы познали»: учимся на табличках из Агиа Триады, проверяем на табличках из ДРУГИХ городов.
import random, collections, sys
from fractions import Fraction
import aegean
FR = {'¹⁄₂': Fraction(1, 2), '¹⁄₄': Fraction(1, 4), '³⁄₄': Fraction(3, 4), '¹⁄₈': Fraction(1, 8), '¹⁄₁₆': Fraction(1, 16), '¹⁄₃': Fraction(1, 3), '¹⁄₅': Fraction(1, 5)}
def num(t):
    s = t.text.replace('≈', '').strip()
    if s.isdigit(): return Fraction(int(s))
    return FR.get(s)
def stream(doc):
    """(вид, значение) по порядку; несколько чисел подряд складываются (целое + дробь)."""
    out = []
    for t in doc.tokens:
        k = t.kind.value
        if k == 'numeral':
            v = num(t)
            if v is None: out.append(('?', None)); continue
            if out and out[-1][0] == 'N': out[-1] = ('N', out[-1][1] + v)
            else: out.append(('N', v))
        elif k == 'word': out.append(('W', t.text))
        elif k == 'logogram': out.append(('L', t.text))
        elif k == 'unknown': out.append(('?', None))
    return out
def number_after(s, i):
    for j in range(i + 1, min(i + 3, len(s))):
        if s[j][0] == 'N': return j, s[j][1]
        if s[j][0] != 'L': return None
    return None
def hyps(s):
    """Для каждого слова, за которым стоит число: какие догадки сбылись (точно)."""
    res = []; last = {}
    for i, (k, w) in enumerate(s):
        if k != 'W': continue
        na = number_after(s, i)
        if not na: continue
        j, N = na
        above = [v for kk, v in s[:i] if kk == 'N']; below = [v for kk, v in s[j + 1:] if kk == 'N']
        since = [v for kk, v in s[last.get(w, 0):i] if kk == 'N']
        res.append((w, i, N, above, since, {'итого выше': len(above) >= 2 and sum(above) == N, 'итого с прошлого итога': len(since) >= 2 and sum(since) == N,
                        'итого ниже': len(below) >= 2 and sum(below) == N}))
        last[w] = j + 1
    return res
def score(docs):
    S = collections.defaultdict(lambda: collections.Counter())
    for d in docs:
        for w, i, N, ab, sn, h in hyps(stream(d)):
            S[w]['раз'] += 1
            for k, v in h.items(): S[w][k] += v
    return S
def shuffled(docs, r):
    out = []
    for d in docs:
        s = stream(d); nums = [v for k, v in s if k == 'N']; r.shuffle(nums); it = iter(nums)
        out.append([(k, next(it)) if k == 'N' else (k, v) for k, v in s])
    return out
def score_streams(streams):
    S = collections.defaultdict(lambda: collections.Counter())
    for s in streams:
        for w, i, N, ab, sn, h in hyps(s):
            S[w]['раз'] += 1
            for k, v in h.items(): S[w][k] += v
    return S
if __name__ == '__main__':
    docs = list(aegean.load('lineara'))
    train = [d for d in docs if d.meta.site == 'Haghia Triada']; test = [d for d in docs if d.meta.site != 'Haghia Triada']
    print(f'Надписей: {len(docs)}; учимся на {len(train)} (Агиа Триада), проверяем на {len(test)} (другие города).')
    S = score(train)
    best = []
    for w, c in S.items():
        for h in ('итого выше', 'итого с прошлого итога', 'итого ниже'):
            if c[h] >= 3: best.append((c[h], c['раз'], w, h))
    best.sort(reverse=True)
    print('\nПомощник-1: слова, у которых догадка «итого» сбылась ТОЧНО хотя бы 3 раза (из всех слов корпуса):')
    for k, n, w, h in best[:8]: print(f'   {w:14s} «{h}»: {k} раз из {n}')
    if not best: print('   нет'); sys.exit()
    k, n, W, H = best[0]
    # Ядро-1: сравнение со случайностью
    r = random.Random(1); hits = []
    for _ in range(2000):
        Sh = score_streams(shuffled(train, r)); hits.append(Sh[W][H])
    p = (1 + sum(h >= k for h in hits)) / 2001
    print(f'\nЯДРО-1: если числа на табличках перемешать случайно, у «{W}» догадка сбывается в среднем {sum(hits)/len(hits):.2f} раза, '
          f'а на деле — {k}. Случайно так бывает с вероятностью p ≈ {p:.4f}.')
    # Ядро-2: другие города
    St = score(test)
    print(f'ЯДРО-2 («правильно ли познали»): в других городах «{W}» стоит перед числом {St[W]["раз"]} раз; догадка «{H}» сбылась {St[W][H]} раз.')
    others = sorted(((c[H], w) for w, c in St.items() if w != W and c[H] > 0), reverse=True)[:3]
    if others: print('   ещё слова с той же ролью в других городах: ' + ', '.join(f'{w} ({c})' for c, w in others))
    # примеры
    print('\nПримеры (АДА видит только это):')
    shown = 0
    for d in train:
        for w, i, N, ab, sn, h in hyps(stream(d)):
            if w == W and h[H]:
                part = sn if H == 'итого с прошлого итога' else ab
                print(f'   {d.id}: числа {", ".join(str(a) for a in part)} → сумма {sum(part)}; после «{W}» стоит {N} ✔'); shown += 1; break
        if shown >= 4: break
