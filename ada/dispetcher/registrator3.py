# РЕГИСТРАТОР-3: «смысл — только он дарует чему-то значение» (идея Зафарова Мухаммада).
#  • Не нужны ни пробелы, ни большие буквы: «имя» — это УЗОР (кусок текста), который повторяется в разных
#    предложениях задачи. Так находятся имена и в китайском, где пробелов нет.
#  • Узор сразу после числа — это то, что считают («5个苹果», «5 яблок»), а не имя.
#  • Каждому предложению — все смыслы; оставляют только те, что дают один целый ответ (выбор по данным).
#  • Ошибки в словах не мешают: подсказка узнаётся, даже если в слове одна буква не та («болше», «вмести»).
#  • ГЛАВНОЕ: значения слов незнакомого языка АДА выучивает сама — по нескольким решённым задачам видит,
#    какие узоры стоят там, где смысл «больше на», «в n раз», «всего». Словаря для этого языка нет.
import re, itertools, sys, os
from collections import Counter, defaultdict
import sympy as sp
sys.path.append(os.path.dirname(__file__))
from registrator2 import HINTS
OTHER = '⟨второй⟩'
CJK = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\u0e00-\u0e7f]')
def split(text):
    parts = re.split(r'(?<=[.?!。？！؟])\s*|\n', text.strip())
    return [p.strip() for p in parts if p and p.strip()]
def is_q(s): return s.rstrip().endswith(('?', '？', '؟')) or not re.search(r'\d', s)
def lev1(a, b):
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b): a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))
def entities(S):
    low = [s.lower() for s in S]
    after_num = set()
    if any(CJK.search(s) for s in S):
        cands = {}
        for i, s in enumerate(low):
            for L in (2, 3, 4):
                for j in range(len(s) - L + 1):
                    sub = s[j:j + L]
                    if re.search(r'[\d\W]', sub): continue
                    cands.setdefault(sub, set()).add(i)
                    if j > 0 and (s[j - 1].isdigit() or j > 1 and s[j - 2].isdigit()): after_num.add(sub)
        rec = {k: v for k, v in cands.items() if len(v) >= 2 and k not in after_num}
        keep = [k for k in rec if not any(k != o and k in o and rec[o] == rec[k] for o in rec)]
    else:
        toks = [re.findall(r"[^\W\d_][\w'ʻ’-]*|\d+", s) for s in low]
        st = lambda w: w[:3]
        cnt = Counter(st(w) for t in toks for w in set(t) if not w.isdigit() and len(w) >= 2)
        for t in toks:
            for a, b in zip(t, t[1:]):
                if a.isdigit(): after_num.add(st(b))
        keep = [k for k, c in cnt.items() if c >= 2 and k not in after_num]
    return keep
def find(s, e): return s.lower().find(e)
def hints_dict(s):
    toks = re.findall(r"[^\W\d_][\w'ʻ’-]*", s.lower()); found = set()
    for lang, ws in HINTS.items():
        for kind, pat in zip(('+big1', '+big2', '×big1', 'Σ'), ws):
            for w in pat.split('|'):
                w = w.strip()
                if ' ' in w:
                    if w in s.lower(): found.add(kind)
                elif any(t.startswith(w) or (len(w) >= 4 and lev1(t[:len(w)], w)) or (len(w) >= 4 and lev1(t, w)) for t in toks): found.add(kind)
    return found
def meanings(s, ents):
    n = [int(x) for x in re.findall(r'\d+', s)]
    present = sorted([e for e in ents if find(s, e) >= 0], key=lambda e: find(s, e))
    if is_q(s): return [('?', e) for e in present] or [('?', OTHER)]
    if len(n) != 1: return []
    n = n[0]
    if len(present) >= 2: a, b = present[:2]
    elif len(present) == 1: a, b = (present[0], OTHER) if find(s, present[0]) <= 3 else (OTHER, present[0])
    else: return [('Σ', n, 'Σ')]
    return [('+', a, b, n, '+big1'), ('+', b, a, n, '+big2'), ('×', a, b, n, '×big1'), ('×', b, a, n, '×big2'), ('Σ', n, 'Σ')]
def solve(combo):
    vs = sorted({x for m in combo for x in m[1:3] if isinstance(x, str) and m[0] != 'Σ'} | ({OTHER} if any(m[0] == 'Σ' for m in combo) and any(OTHER in m for m in combo) else set()))
    V = {k: sp.Symbol(f'v{i}') for i, k in enumerate(vs)}; eqs = []; ask = None
    for m in combo:
        if m[0] == '+': eqs.append(sp.Eq(V[m[1]], V[m[2]] + m[3]))
        elif m[0] == '-': eqs.append(sp.Eq(V[m[1]], V[m[2]] - m[3]))
        elif m[0] == '×': eqs.append(sp.Eq(V[m[1]], m[3] * V[m[2]]))
        elif m[0] == 'Σ': eqs.append(sp.Eq(sum(V.values()), m[1]))
        elif m[0] == '?': ask = m[1]
    if ask is None or ask not in V: return None
    sol = sp.solve(eqs, list(V.values()), dict=True)
    if len(sol) != 1 or len(sol[0]) != len(V): return None
    if any(not x.is_integer or x < 0 for x in sol[0].values()): return None
    return int(sol[0][V[ask]])
def strip_ents(s, ents):
    t = s.lower()
    if CJK.search(t):
        for e in ents: t = t.replace(e, ' ')
        return t
    # в языках с пробелами имя — целое слово, начинающееся с узора-имени (иначе остаются хвосты вроде «r» от «onar»)
    return re.sub(r"[^\W\d_][\w'ʻ’-]*", lambda m: ' ' if m.group(0)[:3] in ents else m.group(0), t)
def grams(s, ents):
    t = strip_ents(s, ents)
    t = re.sub(r'\d+', ' ', t)
    out = set()
    for L in (1, 2, 3):
        for j in range(len(t) - L + 1):
            g = t[j:j + L]
            if not re.search(r'[\s\W]', g): out.add(g)
    return out
class Lexicon:
    """Выученные значения узоров одного языка: какие узоры стоят при смысле «+», «−», «×», «Σ»."""
    def __init__(self): self.words, self.longest = {}, {}
    def learn(self, examples):
        by = defaultdict(list)
        for text, ans in examples:
            S = split(text); ents = entities(S); M = [meanings(s, ents) for s in S]
            good = [c for c in itertools.product(*M) if solve(c) == ans]
            if not good: continue
            for i, s in enumerate(S):
                kinds = {c[i][-1] for c in good}
                if len(kinds) == 1 and good[0][i][0] != '?': by[next(iter(kinds))].append(grams(s, ents))
        for k, gs in by.items():
            common = set.intersection(*gs); others = set().union(*[g for kk, v in by.items() if kk != k for g in v])
            allg = sorted(common - others, key=lambda g: (len(g), g)); self.words[k] = allg[:4]; self.longest[k] = allg[-1] if allg else ''
        return self
def score(combo, S, ents, lex):
    sc = 0
    for m, s in zip(combo, S):
        if m[0] == '?': continue
        clean = strip_ents(s, ents)      # узоры-имена не должны сойти за слова-смыслы
        learned = {k for k, ws in (lex.words.items() if lex else []) if any(w in clean for w in ws)}
        h = hints_dict(s) | learned
        if m[-1] in h: sc += 2
        elif h & {'+big1', '+big2', '×big1', '×big2', 'Σ'}: sc -= 1
    return sc
def register(text, lex=None):
    S = split(text); ents = entities(S)
    M = [meanings(s, ents) for s in S]
    if any(not m for m in M): return 4, 'у какой-то фразы нет смысла (нет числа и это не вопрос)'
    surv = [(score(c, S, ents, lex), solve(c)) for c in itertools.product(*M)]
    surv = [x for x in surv if x[1] is not None]
    if not surv: return 4, f'смыслов нет; найденные узоры-имена: {ents}'
    surv.sort(key=lambda x: -x[0]); top = surv[0][0]; best = {a for s, a in surv if s == top}
    allans = sorted({a for _, a in surv})
    if len(best) == 1: return 2, f'{best.pop()}   (узоры-имена: {ents}; все возможные по данным: {allans})'
    return 2, f'несколько смыслов: {sorted(best)} — данных не хватает, нужен человек'
if __name__ == '__main__':
    print('1) Ошибки в словах и маленькие буквы:')
    for t in ['у ани на 5 яблок болше чем у бори. вмести у них 15. скока яблок у ани',
              'tom haz 4 moar books then sam. togther they hav 20. how meny books dose tom hav']:
        print(f'   {t}\n     → {register(t)[1]}')
    print('\n2) Китайский: пробелов нет, больших букв нет, словаря нет. Сначала без учёбы:')
    TEST = [('刘洋比陈静多6本书。他们一共有30本书。刘洋有几本书？', 18), ('赵磊的球是孙丽的4倍。他们一共有25个球。孙丽有几个球？', 5),
            ('周杰比吴敏少3块糖。他们一共有17块糖。周杰有几块糖？', 7)]
    for t, a in TEST: print(f'   {t}  (верно: {a})\n     → {register(t)[1]}')
    TRAIN = [('安娜比鲍里斯多5个苹果。他们一共有15个苹果。安娜有几个苹果？', 10), ('小明的书是小红的3倍。他们一共有24本书。小红有几本书？', 6),
             ('李雷比韩梅多4支笔。他们一共有20支笔。李雷有几支笔？', 12), ('王芳的糖是张伟的2倍。他们一共有18颗糖。张伟有几颗糖？', 6),
             ('马丽比高峰少2个球。他们一共有12个球。马丽有几个球？', 5)]
    lex = Lexicon().learn(TRAIN)
    print(f'\n   АДА изучила 5 решённых задач и сама нашла значения узоров: ' + '; '.join(f'«{k}» ← {v}' for k, v in lex.words.items()))
    print('\n   Теперь те же новые задачи:')
    ok = 0
    for t, a in TEST:
        r = register(t, lex); ok += r[1].startswith(str(a) + ' ')
        print(f'   {t}  (верно: {a})\n     → {r[1]}')
    print(f'\n   С выученными узорами верно {ok}/{len(TEST)}')
