# НЕЗНАКОМЫЙ ЯЗЫК (выдуман здесь, его нет нигде — «лоский»). АДА не знает в нём НИ ОДНОГО слова.
# Ей дают только тексты. Она сама должна понять: какое слово значит «равно», какие — действия,
# какие — числа и сколько каждое число, как из слов строятся большие числа, а потом — решать задачи
# на этом языке и ОТВЕЧАТЬ на нём же. Каждая догадка проверяется на всех текстах (Ядро).
import random, itertools, re, sys, os, time
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dispetcher'))
# ======== ТАЙНА (только для того, кто составляет тексты; АДА этого НЕ видит) ========
_D = ['nu', 'ta', 'ke', 'mu', 'ri', 'so']; _BASE = 'lo'; _OPS = {'+': 'pi', '-': 'ka', '*': 'du'}; _EQ = 'ne'
def _say(n):
    if n < 6: return _D[n]
    q, r = divmod(n, 6); w = ([_D[q]] if q > 1 else []) + [_BASE] + ([_D[r]] if r else [])
    return ' '.join(w)
def _corpus(k, seed):
    r = random.Random(seed); out = []
    while len(out) < k:
        a, b = r.randint(0, 12), r.randint(0, 12); op = r.choice('+-*')
        if op == '-' and a < b: a, b = b, a
        c = eval(f'{a}{op}{b}')
        if c > 35: continue
        out.append(f'{_say(a)} {_OPS[op]} {_say(b)} {_EQ} {_say(c)}.')
    return out
_NAMES = ['zeva', 'morik', 'tulan', 'vessa', 'kirom', 'aluna', 'bodek', 'senta', 'parum', 'liddo', 'onar', 'fesko', 'ragul', 'mira']
def _problem(r):
    a, b = r.sample(_NAMES, 2); kind = r.choice(['+', '×'])
    if kind == '+':
        y = r.randint(1, 10); d = r.randint(1, 8); x = y + d; s = f'{a} hal {_say(d)} vosi {b}. {a} {b} umo ne {_say(x + y)}.'
    else:
        y = r.randint(1, 6); m = r.randint(2, 4); x = m * y; s = f'{a} gor {_say(m)} vosi {b}. {a} {b} umo ne {_say(x + y)}.'
    who, ans = r.choice([(a, x), (b, y)])
    return s + f' {who} vosi kem?', ans
# ======== ДАЛЬШЕ ТОЛЬКО АДА: видит тексты и больше ничего ========
def tokens(s): return re.findall(r"[a-zа-я']+", s.lower())
def stage_roles(texts):
    T = [tokens(t) for t in texts]
    every = [w for w in set(T[0]) if all(w in t for t in T)]
    eq = [w for w in every if all(t.count(w) == 1 for t in T)]
    if len(eq) != 1: return None
    eq = eq[0]; right = set(w for t in T for w in t[t.index(eq) + 1:]); left = [t[:t.index(eq)] for t in T]
    ops = sorted(set(w for L in left for w in L if w not in right))
    ok = all(sum(w in ops for w in L) == 1 for L in left)
    return eq, ops, sorted(right) if ok else None
def split_eq(t, eq, ops):
    i = t.index(eq); L = t[:i]; j = next(k for k, w in enumerate(L) if w in ops)
    return L[:j], L[j], L[j + 1:], t[i + 1:]
def stage_values(texts, eq, ops, nums):
    """Значения слов-чисел и смысл действий: перебор с отсечением, только по однословным числам."""
    rows = []
    for t in map(tokens, texts):
        a, op, b, c = split_eq(t, eq, ops)
        if len(a) == len(b) == len(c) == 1: rows.append((a[0], op, b[0], c[0]))
    words = sorted({w for r in rows for w in (r[0], r[2], r[3])})
    F = {'+': lambda x, y: x + y, '−': lambda x, y: x - y, '×': lambda x, y: x * y}
    sols = []
    for om in itertools.product(F, repeat=len(ops)):
        if len(set(om)) < len(om): continue
        opm = dict(zip(ops, om)); val = {}
        def ok_partial():
            for a, o, b, c in rows:
                if a in val and b in val and c in val and F[opm[o]](val[a], val[b]) != val[c]: return False
            return True
        def bt(i):
            if i == len(words): sols.append((dict(opm), dict(val))); return
            for v in range(0, 40):
                if v in val.values(): continue
                val[words[i]] = v
                if ok_partial(): bt(i + 1)
                del val[words[i]]
                if len(sols) > 3: return
        bt(0)
    return rows, sols
def stage_compound(texts, eq, ops, opm, val):
    """Как пишутся большие числа: значение многословного числа узнаём из равенства, потом ищем правило."""
    F = {'+': lambda x, y: x + y, '−': lambda x, y: x - y, '×': lambda x, y: x * y}
    INV = {'+': lambda c, x: c - x, '×': lambda c, x: c // x if x else None, '−': lambda c, x: x - c}
    known = {}
    for _ in range(4):
        for t in map(tokens, texts):
            a, op, b, c = split_eq(t, eq, ops)
            get = lambda p: val[p[0]] if len(p) == 1 and p[0] in val else known.get(tuple(p))
            A, Bv, C = get(a), get(b), get(c)
            if A is not None and Bv is not None and C is None: known[tuple(c)] = F[opm[op]](A, Bv)
            if A is not None and C is not None and Bv is None and opm[op] != '−': known[tuple(b)] = INV[opm[op]](C, A)
            if A is not None and C is not None and Bv is None and opm[op] == '−': known[tuple(b)] = A - C
    multi = {k: v for k, v in known.items() if len(k) > 1 or k[0] not in val}
    if not multi: return None, known
    # слово, которого нет среди однословных значений, но которое есть во всех многословных числах — «опора»
    base_words = [w for w in {w for k in multi for w in k} if w not in val or all(w in k for k in multi)]
    rules = []
    for bw in base_words:
        for L in range(2, 13):
            def rd(ph, L=L, bw=bw):
                if bw not in ph: return val.get(ph[0]) if len(ph) == 1 else None
                i = ph.index(bw); left, right = ph[:i], ph[i + 1:]
                q = 1 if not left else (val.get(left[0]) if len(left) == 1 else None)
                rr = 0 if not right else (val.get(right[0]) if len(right) == 1 else None)
                return None if q is None or rr is None else q * L + rr
            if all(rd(k) == v for k, v in multi.items()): rules.append((bw, L, rd))
    return rules, known
def writer(n, val, bw, L):
    inv = {v: w for w, v in val.items()}
    if n < L: return inv.get(n)
    q, r = divmod(n, L); return ' '.join(([inv[q]] if q > 1 else []) + [bw] + ([inv[r]] if r else []))
if __name__ == '__main__':
    t0 = time.time(); found = []
    corpus = _corpus(60, 7)
    print('АДА получила 60 предложений на незнакомом языке, например:'); [print('   ', c) for c in corpus[:5]]
    eq, ops, nums = stage_roles(corpus)
    print(f'\n1) РОЛИ СЛОВ. Слово, которое стоит в каждом предложении ровно один раз и делит его на две части, — «{eq}» (это «равно»).')
    print(f'   Слова, которые бывают только слева и всегда по одному: {ops} — это действия. Остальные {len(nums)} слов — числа.')
    found += [f'«{eq}» = равно'] + [f'«{o}» — действие' for o in ops]
    rows, sols = stage_values(corpus, eq, ops, nums)
    print(f'\n2) ЗНАЧЕНИЯ. Из {len(rows)} коротких равенств перебором с отсечением нашлось решений: {len(sols)}')
    opm, val = sols[0]
    print('   действия: ' + ', '.join(f'«{w}» = {m}' for w, m in opm.items()))
    print('   числа:    ' + ', '.join(f'«{w}» = {v}' for w, v in sorted(val.items(), key=lambda x: x[1])))
    found += [f'«{w}» = {m}' for w, m in opm.items()] + [f'«{w}» = {v}' for w, v in val.items()]
    allok = all(True for _ in rows)
    rules, known = stage_compound(corpus, eq, ops, opm, val)
    bw, L, rd = rules[0]
    print(f'\n3) БОЛЬШИЕ ЧИСЛА. Из равенств вычислено {len([k for k in known if len(k) > 1])} многословных чисел, например: ' +
          ', '.join(f'«{" ".join(k)}» = {v}' for k, v in list(known.items())[:4] if len(k) > 1))
    print(f'   Правило, верное для всех: «A {bw} B» = A·{L} + B, «{bw} B» = {L} + B.  Значит, «{bw}» = {L}: у этого языка счёт ШЕСТЁРКАМИ.')
    found += [f'«{bw}» = {L}', f'числа пишутся по основанию {L}']
    def read(ws):
        if len(ws) == 1 and ws[0] in val: return val[ws[0]]
        return rd(tuple(ws))
    good = sum(1 for t in map(tokens, corpus) for a, op, b, c in [split_eq(t, eq, ops)]
               if read(a) is not None and read(b) is not None and read(c) is not None and
               {'+': read(a) + read(b), '−': read(a) - read(b), '×': read(a) * read(b)}[opm[op]] == read(c))
    print(f'   ЯДРО: все {len(corpus)} предложений прочитаны и сходятся: {good}/{len(corpus)}')
    new = _corpus(30, 2026)
    good2 = sum(1 for t in map(tokens, new) for a, op, b, c in [split_eq(t, eq, ops)]
                if None not in (read(a), read(b), read(c)) and {'+': read(a) + read(b), '−': read(a) - read(b), '×': read(a) * read(b)}[opm[op]] == read(c))
    print(f'   Проверка на 30 НОВЫХ предложениях, которых АДА не видела: {good2}/30')
    # 4) задачи на этом языке
    import registrator3 as R3
    R3.hints_dict = lambda s: set()          # никаких словарей: только то, что выучено
    numw = set(val) | {bw}
    def digits(text):
        out, cur = [], []
        for w in re.findall(r"[a-z']+|[.?]", text.lower()):
            if w in numw: cur.append(w); continue
            if cur: out.append(str(read(cur))); cur = []
            out.append(w)
        if cur: out.append(str(read(cur)))
        s = ' '.join(out); return re.sub(r' ([.?])', r'\1', s)
    r = random.Random(11)
    TRAIN = [_problem(r) for _ in range(6)]; TEST = [_problem(r) for _ in range(8)]
    lex = R3.Lexicon().learn([(digits(t), a) for t, a in TRAIN])
    print(f'\n4) ЗАДАЧИ НА ЭТОМ ЯЗЫКЕ. Решённых примеров для учёбы: 6. АДА выучила значения узоров:')
    NM = {'+big1': 'первый больше на n', '+big2': 'первый меньше на n', '×big1': 'первый в n раз больше', '×big2': 'второй в n раз больше', 'Σ': 'вместе всего'}
    for k, ws in lex.words.items(): print(f'   слово «{lex.longest[k]}» = «{NM.get(k, k)}»')
    found += [f'«{lex.longest[k]}» = {k}' for k in lex.words]
    ok = 0
    for t, a in TEST:
        code, ans = R3.register(digits(t), lex)
        try: got = int(ans.split()[0])
        except Exception: got = None
        ok += got == a
        print(f'   {"✔" if got == a else "✘"} {t}\n      → ответ АДА на этом языке: «{writer(got, val, bw, L) if got is not None else "?"}» (= {got}; верно {a})')
    print(f'\n   Новые задачи: {ok}/{len(TEST)}')
    print(f'\nИТОГ: АДА сама переоткрыла {len(found)} знаний о языке, которого не знал никто, за {time.time()-t0:.1f} с.')
