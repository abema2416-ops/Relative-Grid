# НАСТОЯЩИЕ ЯЗЫКИ с их неправильностями: французский (90 = «quatre-vingt-dix» = 4·20+10, «vingt»/«vingts»,
# «vingt et un») и китайский (нет пробелов: «二十三» = 2·10+3). АДА не знает ни слов, ни правил счёта.
#  1) Роли: «равно» — то, что есть в каждом предложении ровно раз; действия — только слева и по одному.
#  2) Слова-числа, которые встречаются поодиночке: значения перебором с распространением (если два числа
#     в равенстве известны — третье вычисляется само), догадка проверяется на всех равенствах.
#  3) Как слова складываются в число: АДА пробует семейства правил — «сумма», «основание L»,
#     «группы: если следующее больше группы — умножь её, иначе начни новую» — и берёт то, что верно ВЕЗДЕ.
#     Значения слов, которые поодиночке не встречаются («vingts», «零»), выводятся из равенств.
import re, random, itertools, time
def fr(n):
    U = 'zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize'.split()
    T = {20: 'vingt', 30: 'trente', 40: 'quarante', 50: 'cinquante', 60: 'soixante'}
    if n <= 16: return U[n]
    if n < 20: return 'dix-' + U[n - 10]
    if n == 100: return 'cent'
    if n < 70:
        t, u = divmod(n, 10); return T[t * 10] + ('' if u == 0 else ' et un' if u == 1 else '-' + U[u])
    if n < 80: return 'soixante' + (' et onze' if n == 71 else '-' + fr(n - 60))
    if n == 80: return 'quatre-vingts'
    return 'quatre-vingt-' + fr(n - 80)
def zh(n):
    D = '零一二三四五六七八九'
    if n < 10: return D[n]
    if n == 100: return '一百'
    t, u = divmod(n, 10); return ('' if t == 1 else D[t]) + '十' + ('' if u == 0 else D[u])
LANGS = {'французский': (fr, {'+': 'plus', '-': 'moins', '*': 'fois'}, 'égale', False),
         'китайский': (zh, {'+': '加', '-': '减', '*': '乘'}, '是', True)}
def corpus(lang, k, seed):
    say, ops, eq, cjk = LANGS[lang]; r = random.Random(seed); out = []
    while len(out) < k:
        a, b, op = r.randint(0, 100), r.randint(0, 100), r.choice('+-*')
        if op == '*': a, b = r.randint(0, 12), r.randint(0, 9)
        if op == '-' and a < b: a, b = b, a
        c = eval(f'{a}{op}{b}')
        if c > 100: continue
        out.append(f'{say(a)} {ops[op]} {say(b)} {eq} {say(c)}' if not cjk else f'{say(a)}{ops[op]}{say(b)}{eq}{say(c)}。')
    return out
# ================== дальше — только АДА ==================
def toks(s): return [c for c in s if not c.isspace() and c not in '。'] if re.search(r'[\u4e00-\u9fff]', s) else re.findall(r"[^\s\-.]+", s.lower())
def roles(T):
    every = [w for w in set(T[0]) if all(t.count(w) == 1 for t in T)]
    for eq in every:
        L = [t[:t.index(eq)] for t in T]; R = set(w for t in T for w in t[t.index(eq) + 1:])
        from collections import Counter
        cnt = Counter(w for l in L for w in set(l) if w not in R)   # слова, которых нет справа: кандидаты в действия
        cand = [w for w, _ in cnt.most_common()]
        for k in range(1, len(cand) + 1):                         # самый маленький набор частых слов, по одному в каждой левой части
            ops = sorted(cand[:k])
            if all(sum(l.count(w) for w in ops) == 1 for l in L): return eq, ops
    return None, None
def parts(t, eq, ops):
    i = t.index(eq); L = t[:i]; j = next(k for k, w in enumerate(L) if w in ops); return L[:j], L[j], L[j + 1:], t[i + 1:]
F = {'+': lambda x, y: x + y, '−': lambda x, y: x - y, '×': lambda x, y: x * y}
def single_values(T, eq, ops):
    rows = [(a[0], o, b[0], c[0]) for a, o, b, c in (parts(t, eq, ops) for t in T) if len(a) == len(b) == len(c) == 1]
    words = sorted({w for r in rows for w in (r[0], r[2], r[3])}, key=lambda w: -sum(w in r for r in rows))
    best = []
    for om in itertools.permutations(F, len(ops)):
        opm = dict(zip(ops, om))
        def prop(val):
            ch = True
            while ch:
                ch = False
                for a, o, b, c in rows:
                    f = opm[o]; k = [x in val for x in (a, b, c)]
                    if all(k):
                        if F[f](val[a], val[b]) != val[c]: return False
                    elif k[0] and k[1]: v = F[f](val[a], val[b]); val[c] = v; ch = True
                    elif k[0] and k[2] and f != '×': v = val[c] - val[a] if f == '+' else val[a] - val[c]; val[b] = v; ch = True
                    elif k[1] and k[2] and f != '×': v = val[c] - val[b] if f == '+' else val[c] + val[b]; val[a] = v; ch = True
                    if any(v < 0 or v > 1000 for v in val.values()): return False
                if len(set(val.values())) < len(val): return False   # разные слова — разные числа
            return True
        def dfs(val, depth=0):
            if len(best) > 2999: return
            free = [w for w in words if w not in val]
            if not free: best.append((dict(opm), dict(val))); return
            w = free[0]
            for v in range(0, 101):
                nv = dict(val); nv[w] = v
                if prop(nv): dfs(nv, depth + 1)
                if len(best) > 2999: return
        dfs({})
    return rows, best
def rule_sum(vs, L=None): return sum(vs)
def rule_groups(vs, L=None):
    total, g = 0, None
    for v in vs:
        if g is not None and g > 0 and v > g: g *= v
        else:
            if g is not None: total += g
            g = v
    return total + (g or 0)
RULES = {'сумма слов': rule_sum, 'группы: следующее больше — умножь, иначе новая группа': rule_groups}
def compound(T, eq, ops, opm, val):
    out = {}
    for name, rule in RULES.items():
        V = dict(val)
        def phrase(p):
            if any(w not in V for w in p): return None
            return rule([V[w] for w in p])
        for _ in range(6):
            for t in T:
                a, o, b, c = parts(t, eq, ops)
                for unk_side in ('a', 'b', 'c'):
                    P = {'a': a, 'b': b, 'c': c}; unk = [w for w in P[unk_side] if w not in V]
                    others = [phrase(P[s]) for s in 'abc' if s != unk_side]
                    if len(set(unk)) != 1 or None in others: continue
                    for v in range(0, 101):
                        V[unk[0]] = v; pv = {s: phrase(P[s]) for s in 'abc'}
                        if F[opm[o]](pv['a'], pv['b']) == pv['c']: break
                        del V[unk[0]]
        ok = sum(1 for t in T for a, o, b, c in [parts(t, eq, ops)] if None not in (phrase(a), phrase(b), phrase(c)) and F[opm[o]](phrase(a), phrase(b)) == phrase(c))
        out[name] = (ok, V, phrase)
    return out
if __name__ == '__main__':
    for lang in LANGS:
        t0 = time.time(); C = corpus(lang, 300, 1); T = [toks(s) for s in C]
        print(f'\n===== {lang.upper()} — АДА видит 300 предложений, например: =====')
        for s in C[:3]: print('   ', s)
        eq, ops = roles(T)
        print(f'1) «равно» = «{eq}»; действия: {ops}')
        rows, sols = single_values(T, eq, ops)
        if not sols: print('   решений нет'); continue
        # несколько догадок — не выбираем наугад: каждую проверяют ВСЕ предложения (с длинными числами тоже)
        scored = []
        for o_, v_ in sols:
            rr = compound(T, eq, ops, o_, v_); bk = max(rr, key=lambda k: rr[k][0]); scored.append((rr[bk][0], o_, v_))
        scored.sort(key=lambda x: -x[0]); opm, val = scored[0][1], scored[0][2]
        if len(sols) > 1: print(f'   по однословным равенствам догадок {len(sols)}; длинные числа оставили одну (сходится {scored[0][0]}/{len(T)}, следующая {scored[1][0]}/{len(T)})')
        print('2) действия: ' + ', '.join(f'«{w}» = {m}' for w, m in opm.items()))
        print('   слова-числа поодиночке: ' + ', '.join(f'{w}={v}' for w, v in sorted(val.items(), key=lambda x: x[1])))
        res = compound(T, eq, ops, opm, val)
        for nm, (ok, V, ph) in res.items(): print(f'3) правило «{nm}»: сходится {ok}/{len(T)}')
        best = max(res, key=lambda k: res[k][0]); ok, V, ph = res[best]
        newly = {w: v for w, v in V.items() if w not in val}
        print(f'   выбрано: «{best}». Новые слова, выведенные из равенств: ' + ', '.join(f'{w}={v}' for w, v in newly.items()))
        N = [toks(s) for s in corpus(lang, 100, 999)]
        okN = sum(1 for t in N for a, o, b, c in [parts(t, eq, ops)] if None not in (ph(a), ph(b), ph(c)) and F[opm[o]](ph(a), ph(b)) == ph(c))
        print(f'   ЯДРО: 100 новых предложений — сходится {okN}/100.   ({time.time()-t0:.1f} с)')
        demo = ['quatre-vingt-dix-sept', 'soixante et onze', 'quatre-vingts'] if lang == 'французский' else ['九十九', '十七', '一百']
        print('   читает: ' + ', '.join(f'«{d}» = {ph(toks(d))}' for d in demo))
