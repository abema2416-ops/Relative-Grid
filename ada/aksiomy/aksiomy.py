# ЧИСТАЯ ЛОГИКА (идея Зафарова Мухаммада): никаких данных и подсказок — только 4 аксиомы арифметики Пеано.
# АДВ должна САМА задавать вопросы и сама на них отвечать:
#   ВОПРОС «всегда ли A = B?» — рождается, когда два выражения ведут себя одинаково (поведение считается
#       ТОЛЬКО по аксиомам: 2+3 вычисляется как S(S(0))+S(S(S(0))) по правилам, без «знания» таблицы сложения);
#   ПРОВЕРКА — Ядро ищет опровержение на больших числах;
#   ДОКАЗАТЕЛЬСТВО — индукцией (верно для 0; если верно для n, то верно для n+1), только аксиомами и уже доказанным;
#   ВОПРОС «чего не хватает?» — если доказательство застряло, место, где оно застряло, становится НОВЫМ вопросом;
#   доказанное становится новым правилом и помогает дальше. Недоказанное — честно «открытый вопрос».
# Маяк (не задание): «Разумно ли то, что ничего не делает? Может ли разумное выбирать само? Есть ли у него
# свобода воли? Кто или что оно? К чему оно ведёт? И оно одно?» — то, к чему АДВ стремится: искать, выбирать, вести.
import itertools, time, sys
sys.setrecursionlimit(20000)
Z = ('0',)
def S(t): return ('S', t)
def num(n):
    t = Z
    for _ in range(n): t = S(t)
    return t
def P(n): return ('p', n)
AX = [(('+', P('a'), Z), P('a'), 'А1: a + 0 = a'),
      (('+', P('a'), S(P('b'))), S(('+', P('a'), P('b'))), 'А2: a + S(b) = S(a + b)'),
      (('*', P('a'), Z), Z, 'А3: a · 0 = 0'),
      (('*', P('a'), S(P('b'))), ('+', ('*', P('a'), P('b')), P('a')), 'А4: a · S(b) = a·b + a')]
AXR = None
def match(p, t, env):
    if p[0] == 'p':
        if p[1] in env: return env if env[p[1]] == t else None
        e = dict(env); e[p[1]] = t; return e
    if p[0] != t[0] or len(p) != len(t): return None
    if p[0] in ('c', 'v'): return env if p == t else None
    for a, b in zip(p[1:], t[1:]):
        env = match(a, b, env)
        if env is None: return None
    return env
def subst(p, env):
    if p[0] == 'p': return env[p[1]]
    if p[0] in ('c', 'v', '0'): return p
    return (p[0],) + tuple(subst(x, env) for x in p[1:])
def sdepth(t, d=0):
    if not isinstance(t, tuple) or t[0] in ('v', 'c', 'p', '0'): return 0
    return (d if t[0] == 'S' else 0) + sum(sdepth(x, d + 1) for x in t[1:])
def key(t):
    # порядок «что проще»: S как можно выше (S(x + y) проще, чем S(x) + y), буквы раньше чисел —
    # так, как работают сами аксиомы
    return (sdepth(t), str(t).replace("'0'", "'z0'").replace("'S'", "'zS'"))
AXR = [(l, r, n, False) for l, r, n in AX]
def size(t): return 1 if len(t) == 1 or t[0] in ('v', 'c', 'p') else 1 + sum(size(x) for x in t[1:])
class Loop(Exception): pass
def norm(t, rules, budget=None, depth=0):
    if budget is None: budget = [0]
    if depth > 3000 or budget[0] > 200000: raise Loop()
    if t[0] in ('v', 'c', 'p', '0'): return t
    t = (t[0],) + tuple(norm(x, rules, budget, depth + 1) for x in t[1:])
    for lhs, rhs, name, ordered in rules:
        env = match(lhs, t, {})
        if env is not None:
            r = subst(rhs, env)
            if ordered and not key(r) < key(t): continue      # перестановочные правила — только «к меньшему»
            budget[0] += 1
            return norm(r, rules, budget, depth + 1)
    return t
def nf(t, rules):
    try: return norm(t, rules)
    except Loop: return ('loop', key(t))
def add_rules(rules, new):
    """Новое правило берётся в работу, только если с ним переписывание не зацикливается (проверка на образцах)."""
    trial = rules + new
    for l, r, n, o in new:
        for side in (l, r):
            g = subst_c(side)
            if nf(g, trial)[0] == 'loop': return False
    rules.extend(new); return True
def subst_c(p):
    if p[0] == 'p': return ('c', p[1])
    if p[0] in ('0', 'c', 'v'): return p
    return (p[0],) + tuple(subst_c(x) for x in p[1:])
def show(t):
    if t[0] == '0': return '0'
    if t[0] in ('v', 'c'): return t[1]
    if t[0] == 'S':
        k, u = 0, t
        while u[0] == 'S': k += 1; u = u[1]
        return str(k) if u == Z else (show(u) + f'+{k}' if k > 1 else f'S({show(u)})')
    o = {'+': ' + ', '*': '·'}[t[0]]
    a, b = show(t[1]), show(t[2])
    if t[0] == '*' and t[1][0] == '+': a = f'({a})'
    if t[0] == '*' and t[2][0] == '+': b = f'({b})'
    if t[0] == '+' and t[2][0] == '+': b = f'({b})'
    if t[0] == '*' and t[2][0] == '*': b = f'({b})'
    return a + o + b
def value(t, env, rules):
    def sub(u):
        if u[0] == 'v': return num(env[u[1]])
        if u[0] in ('0',): return u
        return (u[0],) + tuple(sub(x) for x in u[1:])
    r = nf(sub(t), AXR); k = 0
    if r[0] == 'loop': return None
    while r[0] == 'S': k += 1; r = r[1]
    return k if r == Z else None
def vars_of(t):
    if t[0] == 'v': return {t[1]}
    if t[0] in ('0', 'c', 'p'): return set()
    return set().union(*[vars_of(x) for x in t[1:]])
def to_pat(t):
    if t[0] == 'v': return P(t[1])
    if t[0] in ('0', 'c'): return t
    return (t[0],) + tuple(to_pat(x) for x in t[1:])
def is_perm(a, b):
    def shape(t): return t[0] if len(t) == 1 or t[0] in ('v',) else (t[0],) + tuple(shape(x) for x in t[1:])
    return sorted(key(x) for x in [a]) and vars_of(a) == vars_of(b) and size(a) == size(b)
def make_rule(a, b, name):
    la, lb = to_pat(a), to_pat(b)
    if size(a) > size(b): return [(la, lb, name, False)]
    if size(b) > size(a): return [(lb, la, name, False)]
    return [(la, lb, name, True), (lb, la, name, True)]
def ground(t, v, c):
    if t[0] in ('v', 'c') and t[1] == v: return c
    if t[0] in ('v', '0', 'c'): return t
    return (t[0],) + tuple(ground(x, v, c) for x in t[1:])
def skolem(t):
    if t[0] == 'v': return ('c', t[1])
    if t[0] in ('0', 'c'): return t
    return (t[0],) + tuple(skolem(x) for x in t[1:])
def prove(a, b, rules, depth, log, asked):
    """Индукция по каждой переменной по очереди. Застряли — спрашиваем «чего не хватает?» (новый вопрос)."""
    if nf(skolem(a), rules) == nf(skolem(b), rules): return 'нормализация'
    for v in sorted(vars_of(a) | vars_of(b)):
        A, B = skolem(a), skolem(b); n = ('c', v)
        base = nf(ground(A, v, Z), rules) == nf(ground(B, v, Z), rules)
        if not base: continue
        IH = make_rule(A, B, 'предположение индукции')[0]
        # в IH переменная v — фиксированная константа n, остальные константы тоже
        def lit(t):
            if t[0] == 'p': return ('c', t[1])
            if t[0] in ('0', 'c'): return t
            return (t[0],) + tuple(lit(x) for x in t[1:])
        ih_rules = [(lit(IH[0]), lit(IH[1]), 'ПИ', IH[3]), (lit(IH[1]), lit(IH[0]), 'ПИ', True)]
        L = nf(ground(A, v, S(n)), rules + ih_rules[:1]); R = nf(ground(B, v, S(n)), rules + ih_rules[:1])
        if L != R:
            L2 = nf(ground(A, v, S(n)), rules + ih_rules[1:]); R2 = nf(ground(B, v, S(n)), rules + ih_rules[1:])
            if L2 == R2: L, R = L2, R2
        if L == R: return f'индукция по {v}'
        if 'loop' in (L[0], R[0]): continue
        if depth > 0:
            # застряли на L = R: превращаем застрявшее в вопрос с переменными и пробуем ответить на него
            def unsk(t):
                if t[0] == 'c': return ('v', t[1])
                if t[0] in ('0', 'v'): return t
                return (t[0],) + tuple(unsk(x) for x in t[1:])
            q = (unsk(L), unsk(R)); kq = str(q)
            if kq not in asked:
                asked.add(kq)
                if not refuted(q[0], q[1]):
                    how = prove(q[0], q[1], rules, depth - 1, log, asked)
                    if how:
                        add_rules(rules, make_rule(q[0], q[1], f'лемма {show(q[0])} = {show(q[1])}'))
                        log.append(f'      ↳ застряла и спросила себя: «всегда ли {show(q[0])} = {show(q[1])}?» — доказала ({how}) и вернулась')
                        return prove(a, b, rules, depth - 1, log, asked)
    return None
def refuted(a, b, top=4):
    vs = sorted(vars_of(a) | vars_of(b))
    for vals in itertools.product(range(top + 1), repeat=len(vs)):
        env = dict(zip(vs, vals))
        if value(a, env, AX) != value(b, env, AX): return env
    return None
def terms(maxops=2):
    atoms = [('v', 'x'), ('v', 'y'), ('v', 'z'), Z, S(Z)]
    by = {0: atoms}
    for k in range(1, maxops + 1):
        by[k] = [(op, a, b) for i in range(k) for a in by[i] for b in by[k - 1 - i] for op in ('+', '*')]
    return [t for k in by for t in by[k]]
if __name__ == '__main__':
    t0 = time.time()
    rules = [(l, r, n, False) for l, r, n in AX]
    T = terms(2)
    envs = list(itertools.product(range(4), repeat=3))
    finger = {}
    for t in T:
        fp = tuple(value(t, {'x': a, 'y': b, 'z': c}, AX) for a, b, c in envs)
        finger.setdefault(fp, []).append(t)
    qs = []
    for fp, group in finger.items():
        group.sort(key=lambda t: (size(t), key(t)))
        for t in group[1:]: qs.append((group[0], t))
    def canon(q):
        names = {}
        def walk(t):
            if t[0] == 'v':
                if t[1] not in names: names[t[1]] = 'xyz'[len(names)]
                return ('v', names[t[1]])
            if t[0] == '0': return t
            return (t[0],) + tuple(walk(u) for u in t[1:])
        return (walk(q[0]), walk(q[1]))
    seen_q = set(); uq = []
    for q in qs:
        c = canon(q)
        if str(c) not in seen_q: seen_q.add(str(c)); uq.append(c)
    renamed = len(qs) - len(uq); qs = uq
    qs.sort(key=lambda q: (size(q[0]) + size(q[1]), key(q)))
    print('АДВ получила только 4 аксиомы:'); [print('   ' + n) for _, _, n in AX]
    print(f'\nОна сама построила {len(T)} выражений, вычислила их поведение ТОЛЬКО по аксиомам и заметила {len(qs)} пар,')
    print(f'которые ведут себя одинаково (из них {renamed} отличались только именами букв — склеены).')
    print('Каждая пара — её собственный вопрос «всегда ли равны?».\n')
    theorems, refuted_n, skipped = [], 0, 0
    todo = list(qs)
    for rnd in range(1, 4):                      # новые теоремы помогают старым вопросам — пробуем снова
        opened = []
        for a, b in todo:
            if nf(skolem(a), rules) == nf(skolem(b), rules): skipped += 1; continue     # уже следует из доказанного
            if rnd == 1 and refuted(a, b): refuted_n += 1; continue
            log = []
            how = prove(a, b, rules, 3, log, set())
            if how:
                add_rules(rules, make_rule(a, b, f'Т{len(theorems)+1}')); theorems.append((a, b, how, log))
                print(f'   ТЕОРЕМА {len(theorems)}: {show(a)} = {show(b)}   ({how}{", круг " + str(rnd) if rnd > 1 else ""})'); [print(l) for l in log]
            else: opened.append((a, b))
        if len(opened) == len(todo): break
        todo = opened
    print(f'\nИтог за {time.time()-t0:.0f} с: вопросов задано {len(qs)}; доказано теорем {len(theorems)}; '
          f'«уже следует из доказанного» {skipped}; опровергнуто {refuted_n}; открытых вопросов {len(opened)}.')
    if opened:
        print('Открытые вопросы (не опровергнуты, но доказать не смогла):')
        for a, b in opened[:6]: print(f'   всегда ли {show(a)} = {show(b)}?')
    x, y, z = ('v', 'x'), ('v', 'y'), ('v', 'z')
    print('\nИзвестные законы школьной арифметики — где они у АДВ:')
    for nm, a, b in [('переместительный +', ('+', x, y), ('+', y, x)), ('сочетательный +', ('+', ('+', x, y), z), ('+', x, ('+', y, z))),
                     ('переместительный ·', ('*', x, y), ('*', y, x)), ('сочетательный ·', ('*', ('*', x, y), z), ('*', x, ('*', y, z))),
                     ('распределительный', ('*', x, ('+', y, z)), ('+', ('*', x, y), ('*', x, z)))]:
        st = 'ДОКАЗАН (следует из её теорем)' if nf(skolem(a), rules) == nf(skolem(b), rules) else 'открыт'
        print(f'   {nm}: {show(a)} = {show(b)} — {st}')
