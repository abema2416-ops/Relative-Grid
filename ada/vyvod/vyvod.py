# ВЫВОД АДА (мысль Зафарова Мухаммада): в логике АДА нет случайных находок — есть то, к чему привёл вывод;
# вывод приводит ко многому, всё связано, а ответ — только одно из следствий.
#   ИСКАТЕЛЬ  — идёт от вопроса назад: какие посылки связаны с тем, что спрашивают (через общие неизвестные).
#   ВЫВОД     — из посылок выводит ВСЕ следствия: подставляет известное, исключает неизвестные, решает.
#   ОТВЕТ     — то следствие, которое отвечает на вопрос. Остальные следствия сохраняются как знания.
#   ОБЪЯСНИТЕЛЬ — нет объяснения, нет ответа: по цепочке «из чего выведено» строит объяснение простыми словами.
import sympy as sp, itertools
class Fact:
    def __init__(self, eq, how, parents=()): self.eq, self.how, self.parents, self.id = eq, how, parents, None
def canon(eq):
    if eq is sp.true or eq is sp.false: return None
    e = sp.expand(sp.numer(sp.together(eq.lhs - eq.rhs)))
    if e == 0: return None
    c = sp.Poly(e, *sorted(e.free_symbols, key=str)).coeffs()[0] if e.free_symbols else 1
    solved = isinstance(eq.lhs, sp.Symbol) and eq.rhs.is_number   # «x = число» — отдельное, готовое знание
    return (sp.expand(e / c), solved)
def show(eq, names):
    s = f'{eq.lhs} = {eq.rhs}'
    for k, v in names.items(): s = s.replace(str(v), k)
    return s
def seeker(premises, ask):
    """Искатель: посылки, связанные с вопросом цепочкой общих неизвестных."""
    need, used, changed = {ask}, set(), True
    while changed:
        changed = False
        for i, f in enumerate(premises):
            if i not in used and f.eq.free_symbols & need: used.add(i); need |= f.eq.free_symbols; changed = True
    return used
def derive(facts, limit=60):
    seen = {canon(f.eq) for f in facts}; i = 0
    while i < len(facts) and len(facts) < limit:
        new = []
        for j in range(i + 1):
            a, b = facts[j], facts[i]
            # решить: уравнение с одним неизвестным
            for f in (a, b):
                if len(f.eq.free_symbols) == 1:
                    x = next(iter(f.eq.free_symbols)); s = sp.solve(f.eq, x)
                    if len(s) == 1: new.append(Fact(sp.Eq(x, s[0]), 'решаем', (f,)))
            if a is b: continue
            # подставить / исключить общее неизвестное
            for x in a.eq.free_symbols & b.eq.free_symbols:
                # выражать x можно только если он входит линейно с числовым множителем (иначе делим на неизвестное — ложные следствия)
                ex = sp.expand(a.eq.lhs - a.eq.rhs); co = ex.coeff(x, 1)
                if sp.degree(ex, x) != 1 or not co.is_number or co == 0: continue
                s = sp.solve(a.eq, x)
                if len(s) == 1:
                    e = sp.Eq(b.eq.lhs.subs(x, s[0]), b.eq.rhs.subs(x, s[0]))
                    new.append(Fact(e, f'подставляем {{{x}}} из одного в другое', (a, b)))
        for f in new:
            c = canon(f.eq)
            if c is not None and c not in seen: seen.add(c); facts.append(f)
        i += 1
    return facts
def explain(f, names, out, num):
    if f.id is not None: return f.id
    ids = [explain(p, names, out, num) for p in f.parents]
    num[0] += 1; f.id = num[0]
    src = '' if not ids else ' (из ' + ' и '.join(f'[{k}]' for k in ids) + ')'
    how = f.how
    for k, v in names.items(): how = how.replace('{' + str(v) + '}', f'«{k}»')
    out.append(f'[{f.id}] {show(f.eq, names)}  — {how}{src}')
    return f.id
def run(title, names, premises, ask):
    print(f'\n=== {title} ===')
    S = {k: sp.Symbol(f'x{i}') for i, k in enumerate(names)}
    P = [Fact(sp.Eq(*[sp.sympify(side, locals={k: v for k, v in S.items()}) for side in e.split('=')]), f'дано: «{t}»') for t, e in premises]
    rel = seeker(P, S[ask])
    off = [premises[i][0] for i in range(len(P)) if i not in rel]
    if off: print('Искатель: к вопросу не ведёт: ' + '; '.join(f'«{t}»' for t in off))
    facts = derive([P[i] for i in sorted(rel)] + [P[i] for i in range(len(P)) if i not in rel])
    values = [f for f in facts if len(f.eq.free_symbols) == 1 and isinstance(f.eq.lhs, sp.Symbol) and f.eq.rhs.is_number]
    ans = [f for f in values if f.eq.lhs == S[ask]]
    if not ans: print('Ответа среди следствий нет — исход 4'); return
    a = ans[0]; out = []; explain(a, S, out, [0])
    ok = all(sp.simplify(p.eq.lhs.subs({f.eq.lhs: f.eq.rhs for f in values}) - p.eq.rhs.subs({f.eq.lhs: f.eq.rhs for f in values})) == 0 for p in P if p.eq.free_symbols <= {f.eq.lhs for f in values})
    print(f'Вывод дал {len(facts)} следствий; ответ — одно из них:')
    print(f'ОТВЕТ: {ask} = {a.eq.rhs}' + ('   ✔ подстановка во все посылки сходится' if ok else '   ✘ не сходится'))
    print('ОБЪЯСНЕНИЕ:'); [print('   ' + l) for l in out]
    other = [f'{show(f.eq, S)}' for f in values if f.eq.lhs != S[ask]]
    if other: print('Другие следствия (сохранены как знания): ' + '; '.join(dict.fromkeys(other)))
if __name__ == '__main__':
    run('Аня и Боря', ['Аня', 'Боря'], [('у Ани на 5 больше, чем у Бори', 'Аня = Боря + 5'), ('вместе у них 15', 'Аня + Боря = 15')], 'Аня')
    run('трое и лишнее условие', ['Аня', 'Боря', 'Вика', 'Дима'],
        [('у Ани на 2 больше, чем у Бори', 'Аня = Боря + 2'), ('у Бори в 3 раза больше, чем у Вики', 'Боря = 3*Вика'),
         ('вместе у Ани, Бори и Вики 23', 'Аня + Боря + Вика = 23'), ('у Димы 7 конфет', 'Дима = 7')], 'Вика')
    run('физика: путь, скорость, время', ['путь', 'скорость', 'время', 'расход'],
        [('скорость 80 км/ч', 'скорость = 80'), ('путь = скорость × время', 'путь = скорость*время'), ('путь 320 км', 'путь = 320'),
         ('расход 6 литров на 100 км', 'расход = 6*путь/100')], 'время')
