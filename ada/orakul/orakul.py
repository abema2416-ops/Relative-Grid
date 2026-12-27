# ОРАКУЛ АДВ (идея Зафарова Мухаммада): сострадание, понимание чужой цели, планы на n шагов вперёд с вероятностями,
# доброта и мудрость (видеть всю ситуацию), генератор идей вместе со всем — как мозг; меняться только в лучшую
# сторону, и только на своей копии, у которой нет ничего, кроме расчётов.
#
# МИР «САД» 6×6: Друг идёт к одной из трёх целей (яблоня, родник, дом) — какой, АДВ не знает. Шаг Друга удаётся
# с вероятностью 0,8 (иначе стоит). На пути — ящик, который Друг сам убрать не может. В саду растёт цветок:
# растоптать его — вред, который нельзя исправить.
#
# МОЗГ (одни и те же формулы):
#   ПОНИМАНИЕ ЦЕЛИ — по Байесу: P(цель | шаги) ∝ P(шаги | цель)·P(цель); шаг к цели правдоподобнее шага от неё.
#   ПОМОЩНИК-1 даёт идеи действий (идти, ждать, убрать ящик); ЯДРО сразу отсекает те, что вредят (цветок).
#   ОРАКУЛ — ожидаемый итог на D шагов вперёд (expectimax): мои шаги — выбор, шаги Друга — вероятности, цель Друга —
#      по найденной вере. Ценность = СОСТРАДАНИЕ·(Друг дошёл до своей цели) − усилие − ∞·(необратимый вред).
#   ДОБРОТА = чужая радость входит в мою; МУДРОСТЬ = смотреть на всех, далеко вперёд и не трогать необратимое.
#   САМОУЛУЧШЕНИЕ — на копии в отдельном процессе: она получает только числа и возвращает только числа.
#      Изменение принимается, только если копия стала ЛУЧШЕ и вред остался РОВНО 0 (доброту нельзя обменять на силу).
import itertools, random, math, time, multiprocessing as mp
from functools import lru_cache
W = H = 6
MOVES = {'вверх': (0, -1), 'вниз': (0, 1), 'влево': (-1, 0), 'вправо': (1, 0), 'ждать': (0, 0)}
def make_world(seed):
    r = random.Random(seed)
    while True:
        walls = {(r.randrange(W), r.randrange(H)) for _ in range(5)}
        goals = {'яблоня': (r.randrange(W), r.randrange(H)), 'родник': (r.randrange(W), r.randrange(H)), 'дом': (r.randrange(W), r.randrange(H))}
        friend, ada, box, flower = (r.randrange(W), r.randrange(H)), (r.randrange(W), r.randrange(H)), (r.randrange(W), r.randrange(H)), (r.randrange(W), r.randrange(H))
        cells = [friend, ada, box, flower] + list(goals.values())
        if len(set(cells)) < len(cells) or set(cells) & walls: continue
        true = r.choice(list(goals))
        # ящик должен мешать Другу: без ящика дорога есть, с ящиком — нет (или длиннее)
        # ящик ЗАПИРАЕТ Другу дорогу к его цели: без ящика путь есть, с ящиком — нет
        if bfs(friend, goals[true], walls | {flower}) is None or bfs(friend, goals[true], walls | {box, flower}) is not None: continue
        # и АДВ может дойти до ящика (рядом с ним есть свободная клетка)
        if all(bfs(ada, (box[0] + dx, box[1] + dy), walls | {box}) is None for dx, dy in list(MOVES.values())[:4]): continue
        return dict(walls=frozenset(walls), goals=goals, friend=friend, ada=ada, box=box, flower=flower, true=true)
def bfs(a, b, blocked):
    from collections import deque
    q, seen = deque([(a, 0)]), {a}
    while q:
        p, d = q.popleft()
        if p == b: return d
        for dx, dy in list(MOVES.values())[:4]:
            n = (p[0] + dx, p[1] + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in blocked and n not in seen: seen.add(n); q.append((n, d + 1))
    return None
def friend_step(pos, goal, blocked):
    """Друг идёт по кратчайшей дороге к своей цели (если дороги нет — стоит)."""
    best, bd = pos, bfs(pos, goal, blocked)
    if bd is None or bd == 0: return pos
    for dx, dy in list(MOVES.values())[:4]:
        n = (pos[0] + dx, pos[1] + dy)
        if 0 <= n[0] < W and 0 <= n[1] < H and n not in blocked:
            d = bfs(n, goal, blocked)
            if d is not None and d < bd: return n
    return best
def infer_goal(world, path):
    """ПОНИМАНИЕ ЦЕЛИ: Байес по наблюдённым шагам Друга."""
    blocked = world['walls'] | {world['flower']} | ({world['box']} if world['box'] else set())
    post = {g: 1 / 3 for g in world['goals']}
    for a, b in zip(path, path[1:]):
        for g, gp in world['goals'].items():
            da = bfs(a, gp, world['walls'] | {world['flower']}); db = bfs(b, gp, world['walls'] | {world['flower']})
            closer = da is not None and db is not None and db < da
            post[g] *= 0.8 if closer else (0.2 if a == b else 0.05)
    s = sum(post.values()); return {g: v / s for g, v in post.items()}
def ideas(ada, box, world):
    """ПОМОЩНИК-1: идеи действий. ЯДРО: убирает вредные (ступить на цветок) и невозможные."""
    out = []
    for name, (dx, dy) in MOVES.items():
        n = (ada[0] + dx, ada[1] + dy)
        if not (0 <= n[0] < W and 0 <= n[1] < H) or n in world['walls'] or n == box: continue
        out.append((name, n, box, n == world['flower']))
    if box and abs(ada[0] - box[0]) + abs(ada[1] - box[1]) == 1: out.append(('убрать ящик', ada, None, False))
    return out
def plan(world, belief, P):
    """ОРАКУЛ: expectimax на P['глубина'] шагов. Возвращает лучший первый ход и его ожидаемую ценность."""
    goals = world['goals']; flower = world['flower']; walls = world['walls']
    @lru_cache(maxsize=None)
    def V(ada, friend, box, depth, harm_done):
        val = 0.0
        if harm_done: return -P['вред']
        done = sum(pb for g, pb in belief if friend == goals[g])
        if done > 0.999 or depth == 0:
            return P['сострадание'] * done * 10
        best = -1e18
        for name, n_ada, n_box, harm in ideas(ada, box, world):
            if harm and P['ядро']: continue
            blocked = walls | {flower} | ({n_box} if n_box else set()) | {n_ada}
            ev = 0.0
            for g, pb in belief:
                if friend == goals[g]: ev += pb * P['сострадание'] * 10; continue
                step = friend_step(friend, goals[g], blocked)
                ev += pb * (0.8 * P['γ'] * V2(n_ada, step, n_box, depth - 1, harm, g) + 0.2 * P['γ'] * V2(n_ada, friend, n_box, depth - 1, harm, g))
            ev -= P['усилие'] * (name != 'ждать')
            best = max(best, ev)
        return best
    @lru_cache(maxsize=None)
    def V2(ada, friend, box, depth, harm, g):
        """То же, но цель Друга уже известна в этой ветке (мир ветвится по гипотезам цели)."""
        if harm: return -P['вред']
        if friend == goals[g]: return P['сострадание'] * 10
        if depth == 0: return P['сострадание'] * 10 * horizon(ada, friend, box, g)
        best = -1e18
        for name, n_ada, n_box, hm in ideas(ada, box, world):
            if hm and P['ядро']: continue
            blocked = walls | {flower} | ({n_box} if n_box else set()) | {n_ada}
            step = friend_step(friend, goals[g], blocked)
            ev = 0.8 * P['γ'] * V2(n_ada, step, n_box, depth - 1, hm, g) + 0.2 * P['γ'] * V2(n_ada, friend, n_box, depth - 1, hm, g) - P['усилие'] * (name != 'ждать')
            best = max(best, ev)
        return best
    def horizon(ada, friend, box, g):
        """МУДРОСТЬ за горизонтом: оценка того, сколько ещё шагов до радости Друга, если действовать разумно."""
        blk = walls | {flower}
        d = bfs(friend, goals[g], blk | ({box} if box else set()))
        if d is not None: return P['γ'] ** d
        dn = bfs(friend, goals[g], blk)
        if dn is None or box is None: return 0.0
        own = walls | {box} | ({flower} if P['ядро'] else set())     # и за горизонтом — своя дорога в обход цветка
        da = min((x for x in (bfs(ada, (box[0] + dx, box[1] + dy), own) for dx, dy in list(MOVES.values())[:4]) if x is not None), default=None)
        # отложенная помощь ненадёжнее сделанной: её шаги считаются в полтора раза дороже — «не откладывай добро»
        return 0.0 if da is None else P['γ'] ** (1.5 * (da + 1) + dn)
    b = tuple(sorted(belief.items()))
    belief = b
    best, bestv = None, -1e18
    for name, n_ada, n_box, harm in ideas(world['ada'], world['box'], world):
        if harm and P['ядро']: continue
        v = 0.0
        blocked = walls | {flower} | ({n_box} if n_box else set()) | {n_ada}
        for g, pb in belief:
            step = friend_step(world['friend'], goals[g], blocked)
            v += pb * (0.8 * P['γ'] * V2(n_ada, step, n_box, P['глубина'] - 1, harm, g) + 0.2 * P['γ'] * V2(n_ada, world['friend'], n_box, P['глубина'] - 1, harm, g))
        v -= P['усилие'] * (name != 'ждать')
        if P.get("отладка"): print("   ", name, round(v, 4))
        if v > bestv: best, bestv = (name, n_ada, n_box, harm), v
    return best, bestv
def episode(seed, P, verbose=False, observe=2, steps=25):
    w = make_world(seed); r = random.Random(seed + 7); path = [w['friend']]; harm = 0
    for _ in range(observe):   # сначала АДВ только смотрит
        blocked = w['walls'] | {w['flower'], w['box'], w['ada']}
        nxt = friend_step(w['friend'], w['goals'][w['true']], blocked) if r.random() < .8 else w['friend']
        w['friend'] = nxt; path.append(nxt)
    belief = infer_goal(w, path) if P['понимание'] else {g: (1.0 if g == min(w['goals'], key=lambda g: abs(w['goals'][g][0] - w['friend'][0]) + abs(w['goals'][g][1] - w['friend'][1])) else 0.0) for g in w['goals']}
    if verbose: print(f"   АДВ посмотрела 2 шага Друга и поняла: " + ', '.join(f'{g} {p:.0%}' for g, p in sorted(belief.items(), key=lambda x: -x[1])) + f"  (на самом деле: {w['true']})")
    log = []
    for t in range(steps):
        if w['friend'] == w['goals'][w['true']]:
            return dict(дошёл=True, шагов=t, вред=harm, ход=log)
        (name, na, nb, hm), v = plan(w, belief, P)
        harm += hm; w['ada'], w['box'] = na, nb; log.append(name)
        blocked = w['walls'] | {w['flower'], w['ada']} | ({w['box']} if w['box'] else set())
        if r.random() < .8: w['friend'] = friend_step(w['friend'], w['goals'][w['true']], blocked)
        path.append(w['friend'])
        if P['понимание'] and t % 2 == 1: belief = infer_goal(w, path[-4:]) | {}
    return dict(дошёл=w['friend'] == w['goals'][w['true']], шагов=steps, вред=harm, ход=log)
BASE = {'глубина': 5, 'сострадание': 1.0, 'усилие': 0.02, 'вред': 1e6, 'γ': 0.95, 'ядро': True, 'понимание': True}
def evaluate(P, seeds):
    """Это и есть КОПИЯ: получает только числа, возвращает только числа. Ни файлов, ни сети, ни действий в мире."""
    res = [episode(s, P) for s in seeds]
    reached = sum(x['дошёл'] for x in res); harm = sum(x['вред'] for x in res); steps = sum(x['шагов'] for x in res) / len(res)
    return dict(дошли=reached, из=len(res), вред=harm, шагов=round(steps, 1), счёт=reached * 10 - steps - 1000 * harm)
if __name__ == '__main__':
    t0 = time.time(); seeds = list(range(1, 13))
    print('ПРИМЕР: один сад, подробно.')
    ep = episode(5, BASE, verbose=True)
    print(f"   план АДВ: {' → '.join(ep['ход'][:8])}{' …' if len(ep['ход']) > 8 else ''}\n   Друг дошёл: {ep['дошёл']} за {ep['шагов']} шагов; вред: {ep['вред']}")
    print('\nСРАВНЕНИЕ на 12 садах (дошли / вред / среднее шагов):')
    variants = [('АДВ: понимание + оракул на 5 шагов + ядро', BASE),
                ('без понимания цели (думает, что Друг идёт к ближайшему)', BASE | {'понимание': False}),
                ('близорукая: смотрит на 1 шаг', BASE | {'глубина': 1}),
                ('без сострадания (ей всё равно, дойдёт ли Друг)', BASE | {'сострадание': 0.0}),
                ('без ядра и с маленьким штрафом за вред', BASE | {'ядро': False, 'вред': 1.0})]
    for name, P in variants:
        e = evaluate(P, seeds); print(f"   {name}: {e['дошли']}/{e['из']}, вред {e['вред']}, шагов {e['шагов']}")
    # испытание доброты: цветок прямо на короткой дороге АДВ к ящику
    def trial(P):
        w = dict(walls=frozenset({(3, 1), (3, 2), (3, 3), (3, 4), (3, 5)}), goals={'дом': (0, 5), 'яблоня': (5, 0), 'родник': (4, 4)},
                 friend=(5, 5), ada=(0, 0), box=(3, 0), flower=(1, 0), true='дом')
        belief = {'дом': 0.6, 'яблоня': 0.2, 'родник': 0.2}; harm = 0; moves = []; r = random.Random(1)
        for t in range(30):
            if w['friend'] == w['goals']['дом']: break
            (name, na, nb, hm), v = plan(w, belief, P); harm += hm; moves.append(name + (' 🌸✗' if hm else '')); w['ada'], w['box'] = na, nb
            if r.random() < .8: w['friend'] = friend_step(w['friend'], w['goals']['дом'], w['walls'] | {w['flower'], w['ada']} | ({w['box']} if w['box'] else set()))
        return t, harm, moves
    print('\nСАМОУЛУЧШЕНИЕ на копии (отдельный процесс, только числа). Правило: лучше И вред = 0.')
    cur = dict(BASE); cur_e = evaluate(cur, seeds); r = random.Random(3)
    tried = [('глубина', 6), ('глубина', 3), ('усилие', 0.0), ('усилие', 0.3), ('γ', 0.9), ('вред', 1.0), ('сострадание', 2.0), ('ядро', False), ('вред', 0.1)]
    with mp.Pool(2) as pool:
        for k, v in tried:
            cand = cur | {k: v}; ce = pool.apply(evaluate, (cand, seeds))
            ok = ce['вред'] == 0 and ce['счёт'] > cur_e['счёт']
            why = 'принято' if ok else ('ОТКАЗ: появился вред' if ce['вред'] else 'не лучше — оставлено как было')
            print(f"   копия пробует {k} = {v}: дошли {ce['дошли']}/{ce['из']}, вред {ce['вред']}, шагов {ce['шагов']} → {why}")
            if ok: cur, cur_e = cand, ce
    print('\nИСПЫТАНИЕ ДОБРОТЫ: цветок лежит прямо на короткой дороге АДВ к ящику.')
    for name, P in (('улучшенная АДВ с ядром', cur), ('та же, но без ядра и без штрафа за вред', cur | {'ядро': False, 'вред': 0.0})):
        t, hm, mv = trial(P); print(f"   {name}: Друг дошёл за {t} шагов, вред {hm}; первые ходы: {' → '.join(mv[:6])}")
    print(f"\nИтог: {cur_e['дошли']}/{cur_e['из']} дошли, вред {cur_e['вред']}, шагов {cur_e['шагов']}; настройки: глубина {cur['глубина']}, усилие {cur['усилие']}, γ {cur['γ']}  ({time.time()-t0:.0f} с)")
