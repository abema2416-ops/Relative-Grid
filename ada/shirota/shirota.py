# ШИРОТА АДА. Одна машина для разных миров: списки, слова, картинки-сетки, числовые ряды и законы физики.
#  • Каждый мир — свои кирпичи-этажи. Программа = цепочка этажей. Поиск снизу вверх с отсевом одинаковых
#    по поведению цепочек (если две цепочки дают одно и то же на всех примерах, хранится короткая).
#  • ИЗОБРЕТЕНИЕ ЭТАЖЕЙ: кусок цепочки, который встретился в решениях разных членов семьи 2+ раза,
#    Помощник-1 предлагает как НОВЫЙ этаж; Ядро принимает его, только если с ним решения стали короче
#    и все они по-прежнему верны на скрытых примерах.
#  • ДОСКА: любой член семьи (и человек — через файл вопросы.json) может залить вопрос;
#    любой может ПРАВИТЬ чужой ответ; правка принимается, только если Ядро проверило: она верна на скрытых
#    примерах и не длиннее (или старый ответ был неверен). Право вето у проверяющих сохраняется.
import random, json, os, time, math, itertools
from collections import Counter
# ---------------- миры и их кирпичи ----------------
def L(f): return lambda x: f(x) if isinstance(x, list) else None
WORLDS = {
 'списки': {
  'перевернуть': L(lambda x: x[::-1]), 'сортировать': L(sorted), 'без повторов': L(lambda x: list(dict.fromkeys(x))),
  'каждый +1': L(lambda x: [v + 1 for v in x]), 'каждый ×2': L(lambda x: [v * 2 for v in x]), 'каждый в квадрат': L(lambda x: [v * v for v in x]),
  'только чётные': L(lambda x: [v for v in x if v % 2 == 0]), 'только нечётные': L(lambda x: [v for v in x if v % 2]),
  'без первого': L(lambda x: x[1:]), 'без последнего': L(lambda x: x[:-1]), 'накопить суммы': L(lambda x: list(itertools.accumulate(x))),
  'разности соседей': L(lambda x: [b - a for a, b in zip(x, x[1:])]), 'сумма': L(lambda x: [sum(x)]), 'длина': L(lambda x: [len(x)]),
  'максимум': L(lambda x: [max(x)] if x else None), 'удвоить список': L(lambda x: x + x)},
 'слова': {
  'заглавные': lambda s: s.upper(), 'строчные': lambda s: s.lower(), 'наоборот': lambda s: s[::-1],
  'первые буквы слов': lambda s: ''.join(w[0] for w in s.split()), 'без пробелов': lambda s: s.replace(' ', ''),
  'каждое слово с заглавной': lambda s: ' '.join(w[:1].upper() + w[1:] for w in s.split()), 'удвоить буквы': lambda s: ''.join(c * 2 for c in s),
  'буквы по алфавиту': lambda s: ''.join(sorted(s)), 'слова наоборот по порядку': lambda s: ' '.join(s.split()[::-1]),
  'без гласных': lambda s: ''.join(c for c in s if c.lower() not in 'аеёиоуыэюяaeiou'), 'первое слово': lambda s: s.split()[0] if s.split() else ''},
 'картинки': {
  'отразить слева-направо': lambda g: [r[::-1] for r in g], 'отразить сверху-вниз': lambda g: g[::-1],
  'повернуть': lambda g: [list(r) for r in zip(*g[::-1])], 'транспонировать': lambda g: [list(r) for r in zip(*g)],
  'инвертировать цвет': lambda g: [[1 - v for v in r] for r in g], 'рамка': lambda g: [[1] * (len(g[0]) + 2)] + [[1] + r + [1] for r in g] + [[1] * (len(g[0]) + 2)],
  'увеличить в 2 раза': lambda g: [[v for v in r for _ in (0, 1)] for r in g for _ in (0, 1)]},
}
def run(chain, prims, x):
    for p in chain:
        try: x = prims[p](x)
        except Exception: return None
        if x is None: return None
    return x
def frz(v): return json.dumps(v, ensure_ascii=False, sort_keys=True)
def search(world, prims, examples, maxlen):
    """Снизу вверх, отсев одинаковых по поведению. Возвращает самую короткую цепочку, верную на всех examples."""
    ins = [e[0] for e in examples]; outs = frz([e[1] for e in examples])
    frontier = {frz(ins): ()}
    if frz(ins) == outs: return ()
    seen = set(frontier)
    for depth in range(1, maxlen + 1):
        nxt = {}
        for key, chain in frontier.items():
            cur = json.loads(key)
            for p in prims:
                vals = []
                for x in cur:
                    try: y = prims[p](x)
                    except Exception: y = None
                    if y is None: break
                    vals.append(y)
                else:
                    k = frz(vals)
                    if k in seen: continue
                    seen.add(k); nxt[k] = chain + (p,)
                    if k == outs: return chain + (p,)
        frontier = nxt
    return None
# ---------------- законы физики (числа с погрешностью измерения) ----------------
POWERS = [-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 3]
def physics(examples, tol=0.03):
    best = None
    for p in POWERS:
        ks = [y / x**p for x, y in examples if x > 0]
        k = sorted(ks)[len(ks) // 2]
        if all(abs(k * x**p - y) <= tol * abs(y) for x, y in examples):
            err = max(abs(k * x**p - y) / abs(y) for x, y in examples)
            if best is None or err < best[2]: best = (p, k, err)
    return best
# ---------------- члены семьи и доска ----------------
class Board:
    def __init__(self): self.q, self.ans, self.log = [], {}, []
    def ask(self, who, q): q['id'] = len(self.q); q['автор'] = who; self.q.append(q); self.log.append((who, 'вопрос', q['id'], q['имя']))
    def answer(self, who, qid, chain): self.ans[qid] = {'кто': who, 'цепочка': chain}; self.log.append((who, 'ответ', qid, chain))
    def correct(self, who, qid, chain, core):
        old = self.ans.get(qid); q = self.q[qid]
        if core.ok(q, chain) and (old is None or not core.ok(q, old['цепочка']) or len(chain) < len(old['цепочка'])):
            self.ans[qid] = {'кто': who, 'цепочка': chain, 'правка_вместо': old}; self.log.append((who, 'правка ПРИНЯТА', qid, chain)); return True
        self.log.append((who, 'правка отклонена ядром', qid, chain)); return False
class Core:
    """Ядро: ответ верен, если верен и на видимых, и на СКРЫТЫХ примерах."""
    def __init__(self, prims): self.prims = prims
    def ok(self, q, chain):
        return chain is not None and all(frz(run(chain, self.prims[q['мир']], x)) == frz(y) for x, y in q['видимые'] + q['скрытые'])
def rnd_input(world, r):
    if world == 'списки': return [r.randint(-3, 9) for _ in range(r.randint(3, 7))]
    if world == 'слова':
        W = ['кот', 'дом', 'ada', 'сетка', 'луна', 'мир', 'идея', 'ученик', 'tea', 'robot']
        return ' '.join(r.choice(W) for _ in range(r.randint(2, 4)))
    return [[r.randint(0, 1) for _ in range(3)] for _ in range(r.randint(2, 3))]
def helper_invent(board, prims, r, k):
    """Помощник-1 придумывает вопросы: случайная цепочка из 1–4 этажей, тайный ключ, 4 видимых и 4 скрытых примера."""
    made = 0
    while made < k:
        w = r.choice(list(WORLDS)); chain = tuple(r.choice(list(WORLDS[w])) for _ in range(r.randint(1, 4)))
        ex = []
        for _ in range(8):
            x = rnd_input(w, r); y = run(chain, prims[w], x)
            if y is None or y == [] or y == '': break
            ex.append((x, y))
        if len(ex) < 8 or len({frz(y) for _, y in ex}) < 3: continue
        board.ask('Помощник-1', {'мир': w, 'имя': ' → '.join(chain), 'ключ': chain, 'видимые': ex[:4], 'скрытые': ex[4:]}); made += 1
def student(board, prims, maxlen=2):   # Ученик: смотрит только видимые, короткая мысль — может ошибиться
    for q in board.q:
        if q['мир'] == 'физика' or q['id'] in board.ans: continue
        c = search(q['мир'], prims[q['мир']], q['видимые'][:2], maxlen)
        if c is not None: board.answer('Ученик', q['id'], c)
def teacher(board, prims, core, maxlen=3):   # Учитель: думает глубже, правит чужие ответы
    for q in board.q:
        if q['мир'] == 'физика': continue
        old = board.ans.get(q['id'])
        if old and core.ok(q, old['цепочка']) and len(old['цепочка']) <= 1: continue
        c = search(q['мир'], prims[q['мир']], q['видимые'], maxlen)
        if c is not None and (old is None or c != old['цепочка']): board.correct('Учитель', q['id'], c, core)
def calibrator(board, core):   # Калибровщик: проверяет всех; неверные ответы снимает
    bad = [qid for qid, a in board.ans.items() if board.q[qid]['мир'] != 'физика' and not core.ok(board.q[qid], a['цепочка'])]
    for qid in bad: board.log.append(('Калибровщик', 'ответ снят: неверен на скрытых', qid, board.ans[qid]['цепочка'])); del board.ans[qid]
    return bad
def invent_floors(board, prims, core):
    """Изобретение этажей: куски длины 2–3, встретившиеся в 2+ верных решениях (чьих угодно), — новый этаж мира."""
    new = []
    for w in WORLDS:
        cnt = Counter()
        for qid, a in board.ans.items():
            if board.q[qid]['мир'] != w: continue
            ch = a['цепочка']
            for n in (2, 3):
                for i in range(len(ch) - n + 1): cnt[ch[i:i + n]] += 1
        for piece, c in cnt.most_common():
            if c < 2: break
            name = '⟦' + ' · '.join(piece) + '⟧'
            if name in prims[w]: continue
            prims[w][name] = (lambda pc, pr: lambda x: run(pc, pr, x))(piece, dict(prims[w]))
            # Ядро: этаж принят, только если в 2+ решениях замена куска на него даёт КОРОЧЕ и ВСЁ ЕЩЁ ВЕРНО на скрытых
            good = 0
            for qid, a in board.ans.items():
                ch = a['цепочка']
                if board.q[qid]['мир'] != w: continue
                for i in range(len(ch) - len(piece) + 1):
                    if ch[i:i + len(piece)] == piece:
                        if core.ok(board.q[qid], ch[:i] + (name,) + ch[i + len(piece):]): good += 1
                        break
            if good >= 2: new.append((w, name, good))
            else: del prims[w][name]
    return new
def exam(board, prims, core, maxlen):
    ok = 0
    for q in board.q:
        if q['мир'] == 'физика': continue
        c = search(q['мир'], prims[q['мир']], q['видимые'], maxlen)
        ok += core.ok(q, c)
    return ok
if __name__ == '__main__':
    t0 = time.time(); r = random.Random(28)
    prims = {w: dict(p) for w, p in WORLDS.items()}; core = Core(prims); B = Board()
    helper_invent(B, prims, r, 90)
    # вопросы, залитые человеком (файл вопросы.json)
    human = json.load(open('вопросы.json')) if os.path.exists('вопросы.json') else []
    for h in human: B.ask('человек', h)
    n_q = len([q for q in B.q if q['мир'] != 'физика'])
    before = exam(B, prims, core, 2)
    student(B, prims); wrong_student = calibrator(B, core)
    teacher(B, prims, core); calibrator(B, core)
    floors = invent_floors(B, prims, core)
    after = exam(B, prims, core, 2)
    # физика: законы из измерений
    phys = []
    for q in B.q:
        if q['мир'] != 'физика': continue
        res = physics(q['видимые'] + q['скрытые'])
        phys.append((q['имя'], res))
    dt = time.time() - t0
    by = Counter(B.q[qid]['мир'] for qid in B.ans)
    print(f'Широта АДА: {len(B.q)} вопросов в {len(WORLDS) + 1} мирах, {dt:.1f} с\n')
    print(f'Решено и проверено на скрытых примерах: {len(B.ans)}/{n_q}  ({dict(by)})')
    print(f'Ученик дал {sum(1 for l in B.log if l[0]=="Ученик" and l[1]=="ответ")} ответов, из них Калибровщик снял {len(wrong_student)} неверных (Ученик смотрел только 2 примера)')
    print(f'Учитель: правок принято {sum(1 for l in B.log if l[1]=="правка ПРИНЯТА")}, отклонено ядром {sum(1 for l in B.log if l[1]=="правка отклонена ядром")}')
    print(f'\nИзобретено этажей: {len(floors)}. Примеры:')
    for w, nm, c in floors[:8]: print(f'   {w}: {nm}  (ядро проверило: сократил {c} решения)')
    for q in B.q:
        if q['автор'] == 'человек' and q['мир'] != 'физика':
            a = B.ans.get(q['id']); print(f"\nВопрос человека «{q['имя']}»: " + (' → '.join(a['цепочка']) + f" (ответил {a['кто']})" if a else 'не решён'))
    print(f'\nЭкзамен с короткой мыслью (не больше 2 этажей): без изобретённых этажей {before}/{n_q}, с ними {after}/{n_q}')
    print('\nФизика (вопросы человека, настоящие измерения):')
    for nm, res in phys:
        if res: p, k, e = res; print(f'   {nm}: y = {k:.4g}·x^{p}  (самая большая ошибка {100*e:.1f}%)')
        else: print(f'   {nm}: закона среди степеней нет — исход 4')
    json.dump({'журнал_доски': B.log[-60:], 'этажи': floors}, open('доска.json', 'w'), ensure_ascii=False, indent=1, default=str)
