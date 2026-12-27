# РЕГИСТРАТОР-2: несколько смыслов у каждого предложения, выбор — по данным.
#  1) Язык знать НЕ обязательно: из предложения берутся только числа, имена (слова с большой буквы, которые
#     повторяются в задаче) и знак вопроса. Окончания отрезаются: «Ани», «Аню», «Alida» → одно имя.
#  2) Каждому предложению даются ВСЕ возможные смыслы: А = Б + n, Б = А + n, А = n·Б, Б = n·А, «всего n»…
#  3) Все сочетания смыслов проверяются: остаются только те, где решение одно, целое и не отрицательное
#     и где использованы все числа задачи. Это и есть выбор «только по данным».
#  4) Слова-подсказки «больше / меньше / раз / вместе» на 30 языках лишь упорядочивают оставшиеся смыслы.
#     Если подсказок нет и смыслы дают разные ответы — Регистратор называет все ответы и не выбирает наугад.
import re, itertools, sys, os
from fractions import Fraction as Fr
import sympy as sp
HINTS = {   # язык: (больше, меньше, раз, вместе)
 'русский': ('больше', 'меньше', 'раз', 'вместе'), 'английский': ('more', 'fewer|less', 'times', 'together|total'),
 'узбекский': ("ko'p|koʻp", 'kam', 'marta', 'jami'), 'казахский': ('көп', 'аз', 'есе', 'барлығы|бірге'),
 'киргизский': ('көп', 'аз', 'эсе', 'баары|бирге'), 'таджикский': ('зиёд', 'кам', 'маротиба|баробар', 'якҷоя|ҳамагӣ'),
 'туркменский': ('köp', 'az', 'esse|gezek', 'jemi|bilelikde'), 'азербайджанский': ('çox', 'az', 'dəfə', 'birlikdə|cəmi'),
 'турецкий': ('fazla', 'az', 'kat', 'toplam|birlikte'), 'украинский': ('більше', 'менше', 'раз', 'разом'),
 'белорусский': ('больш', 'менш', 'разоў|разы', 'разам'), 'польский': ('więcej', 'mniej', 'razy', 'razem'),
 'чешский': ('více|víc', 'méně|míň', 'krát', 'dohromady|celkem'), 'немецкий': ('mehr', 'weniger', 'mal', 'zusammen|insgesamt'),
 'французский': ('plus', 'moins', 'fois', 'ensemble|total'), 'испанский': ('más', 'menos', 'veces', 'juntos|total'),
 'итальянский': ('più', 'meno', 'volte', 'insieme|totale'), 'португальский': ('mais', 'menos', 'vezes', 'juntos|total'),
 'нидерландский': ('meer', 'minder', 'keer', 'samen|totaal'), 'шведский': ('fler|mer', 'färre|mindre', 'gånger', 'tillsammans'),
 'финский': ('enemmän', 'vähemmän', 'kertaa', 'yhteensä'), 'венгерский': ('több', 'kevesebb', 'szer|szor|ször', 'összesen|együtt'),
 'румынский': ('mai mult|mai multe', 'mai puțin|mai puține', 'ori', 'împreună|total'), 'греческий': ('περισσότερ', 'λιγότερ', 'φορές', 'μαζί|συνολικά'),
 'армянский': ('ավելի', 'պակաս', 'անգամ', 'միասին'), 'грузинский': ('მეტი', 'ნაკლები', 'ჯერ', 'ერთად'),
 'индонезийский': ('lebih banyak', 'lebih sedikit', 'kali', 'bersama|jumlah'), 'суахили': ('zaidi', 'pungufu|chini', 'mara', 'pamoja|jumla'),
 'хинди (латиница)': ('zyada|adhik', 'kam', 'guna', 'kul|milakar'), 'арабский': ('أكثر', 'أقل', 'أضعاف|مرات', 'معا|مجموع'),
}
def stem(w): return w.lower()[:3]
def sentences(text): return [s.strip() for s in re.split(r"(?<=[.?!؟])\s+", text.strip()) if s.strip()]
def parse(text):
    S = sentences(text); toks = [re.findall(r"[^\W\d_][\w'ʻ’-]*|\d+", s) for s in S]
    caps, inner, cnt = {}, set(), {}
    for t in toks:
        seen_here = set()
        for i, w in enumerate(t):
            if len(w) >= 2 and w[0].isupper() and not w.isdigit():
                caps.setdefault(stem(w), set()).add(w); seen_here.add(stem(w))
                if i > 0: inner.add(stem(w))
        for k in seen_here: cnt[k] = cnt.get(k, 0) + 1
    # имя: с большой буквы НЕ в начале предложения, или с большой буквы в 2+ предложениях
    # слово сразу после числа — это то, что считают («24 Äpfel», «5 яблок»), а не имя
    counted = {stem(t[i + 1]) for t in toks for i in range(len(t) - 1) if t[i].isdigit()}
    names = [k for k in caps if (k in inner or cnt[k] >= 2) and k not in counted]
    sent = []
    for s, t in zip(S, toks):
        nums = [int(w) for w in t if w.isdigit()]
        nm = []
        for w in t:
            if stem(w) in names and stem(w) not in nm: nm.append(stem(w))
        sent.append({'текст': s, 'числа': nums, 'имена': nm, 'вопрос': s.rstrip().endswith(('?', '؟')) or not nums and bool(nm)})
    return names, sent, caps
def hint_of(s):
    low = ' ' + s.lower() + ' '; found = set()
    for lang, (more, less, times, tog) in HINTS.items():
        for kind, pat in (('больше', more), ('меньше', less), ('раз', times), ('вместе', tog)):
            if re.search(rf'(?<!\w)(?:{pat})', low): found.add(kind)
    return found
def meanings(s):
    if s['вопрос']: return [('?', s['имена'][0])] if s['имена'] else []
    out = []
    if len(s['числа']) != 1: return out
    n = s['числа'][0]
    if len(s['имена']) >= 2:
        a, b = s['имена'][:2]
        out += [('+', a, b, n), ('+', b, a, n), ('×', a, b, n), ('×', b, a, n), ('Σ', n)]
    elif len(s['имена']) == 1: out += [('=', s['имена'][0], n), ('Σ', n)]
    else: out.append(('Σ', n))
    return out
def solve(names, combo):
    v = {k: sp.Symbol('x' + str(i)) for i, k in enumerate(names)}; eqs, ask = [], None
    for m in combo:
        if m[0] == '+': eqs.append(sp.Eq(v[m[1]], v[m[2]] + m[3]))
        elif m[0] == '×': eqs.append(sp.Eq(v[m[1]], m[3] * v[m[2]]))
        elif m[0] == '=': eqs.append(sp.Eq(v[m[1]], m[2]))
        elif m[0] == 'Σ': eqs.append(sp.Eq(sum(v.values()), m[1]))
        elif m[0] == '?': ask = m[1]
    if ask is None: return None
    sol = sp.solve(eqs, list(v.values()), dict=True)
    if len(sol) != 1 or len(sol[0]) != len(v): return None
    vals = {k: sol[0][v[k]] for k in names}
    if any((not x.is_integer) or x < 0 for x in vals.values()): return None
    if not all(sp.simplify(e.lhs.subs(sol[0]) - e.rhs.subs(sol[0])) == 0 for e in eqs): return None
    return int(vals[ask]), ask
def score(combo, sents):
    sc = 0
    for m, s in zip(combo, sents):
        h = hint_of(s['текст']); first = s['имена'][0] if s['имена'] else None
        if m[0] == '+' and 'больше' in h and m[1] == first: sc += 2
        if m[0] == '+' and 'меньше' in h and m[2] == first: sc += 2
        if m[0] == '×' and 'раз' in h and m[1] == first: sc += 2
        if m[0] == 'Σ' and 'вместе' in h: sc += 1
        if m[0] == '+' and 'раз' in h or m[0] == '×' and ('больше' in h or 'меньше' in h) and 'раз' not in h: sc -= 3
    return sc
def register(text):
    names0, sents0, caps = parse(text)
    best = None
    q = next((s['имена'][0] for s in sents0 if s['вопрос'] and s['имена']), None)
    # лишние «имена» (например, существительные с большой буквы в немецком) — пробуем без них; решают данные
    for k in range(len(names0), 0, -1):
        for sub in itertools.combinations(names0, k):
            if q and q not in sub: continue
            sents = [dict(s, имена=[n for n in s['имена'] if n in sub]) for s in sents0]
            r = register_with(list(sub), sents, caps)
            if r[0] != 3 and r[0] != 4: return r
            best = best or r
    return best or (4, 'не нашёл имён', [])
def register_with(names, sents, caps):
    if len(names) < 1: return 4, 'не нашёл имён', []
    M = [meanings(s) for s in sents]
    if any(not m for m in M): bad = next(s for s, m in zip(sents, M) if not m); return 4, f'у фразы «{bad["текст"]}» нет ни одного смысла', []
    survive = []
    for combo in itertools.product(*M):
        r = solve(names, combo)
        if r: survive.append((score(combo, sents), r, combo))
    if not survive: return 3, 'ни один смысл не даёт целого неотрицательного ответа', []
    survive.sort(key=lambda x: -x[0]); answers = sorted({r[1][0] for r in survive})
    qs = next((x['текст'] for x in sents if x['вопрос']), ''); forms = [w for w in caps[survive[0][1][1]] if w in qs] or sorted(caps[survive[0][1][1]], key=len)
    name = forms[0]
    if len(answers) == 1: return 1, f'{name}: {answers[0]} (все {len(survive)} подходящих смысла дают один ответ)', survive
    if survive[0][0] > max((s[0] for s in survive if s[1][0] != survive[0][1][0]), default=-99):
        return 2, f'{name}: {survive[0][1][0]} — по подсказке слов; без подсказки возможны ответы {answers}', survive
    return 2, f'несколько смыслов, ответы {answers}; данных не хватает, чтобы выбрать — нужен человек', survive
TASKS = [
 'У Ани на 5 яблок больше, чем у Бори. Вместе у них 15 яблок. Сколько яблок у Ани?',
 'Tom has 4 more books than Sam. Together they have 20. How many books does Tom have?',
 "Alida Validan 6 ta ko'p olma bor. Ikkalasida jami 30. Alida nechta?",
 'Anna hat 3 mal so viele Äpfel wie Ben. Zusammen haben Anna und Ben 24 Äpfel. Wie viele Äpfel hat Ben?',
 "Marie a 7 billes de plus que Paul. Ensemble, Marie et Paul ont 31 billes. Combien de billes a Paul?",
 'Lucía tiene 2 veces más libros que Pedro. Juntos, Lucía y Pedro tienen 27 libros. ¿Cuántos libros tiene Pedro?',
 "Ayşe'nin Mehmet'ten 8 fazla kalemi var. Ayşe ve Mehmet'in toplam 40 kalemi var. Ayşe'nin kaç kalemi var?",
 'Асанның Болаттан 5 есе көп кітабы бар. Асан мен Болаттың барлығы 36 кітабы бар. Болаттың неше кітабы бар?',
 'Kasia ma o 9 jabłek więcej niż Piotr. Razem Kasia i Piotr mają 21 jabłek. Ile jabłek ma Kasia?',
 'Liisalla on 4 kertaa niin monta kirjaa kuin Mikalla. Liisalla ja Mikalla on yhteensä 35 kirjaa. Montako kirjaa Mikalla on?',
 'Zork blim 6 Quax flor. Zork Quax drum 20. Quax?',
 '安娜比鲍里斯多5个苹果。他们一共有15个苹果。安娜有几个苹果？',
]
if __name__ == '__main__':
    stats = {1: 0, 2: 0, 3: 0, 4: 0}
    for t in TASKS:
        code, ans, surv = register(t); stats[code] += 1
        print(f'[{code}] {t}\n     → {ans}' + (f'   (смыслов проверено и выжило: {len(surv)})' if surv else ''))
    print('\nИтог: ' + ', '.join(f'исход {k} — {v}' for k, v in stats.items()) + f';  языков в словаре подсказок: {len(HINTS)}')
