# УЧИТЕЛЬ для Ученика. Три работы:
#  1) порядок уроков: сначала лёгкие задачи, потом трудные (лёгкие дают понятия для трудных);
#  2) подсказки: если Ученик не решил задачу, Учитель делает из её же 6 видимых чисел задачу попроще —
#     «остаток» r(n) = a(n) − k·a(n−1) (k = 1, 2, 3); Ученик решает остаток, решение становится понятием,
#     и с ним Ученик снова берётся за исходную задачу;
#  3) экзамен: задачи, которых не было на уроках; сначала Ученик один, потом с Учителем, мысль ограничена 5 знаками.
import sys, time, json
sys.argv = sys.argv[:1]
import obuchenie as O
from collections import Counter
O.SEEN = 6; MAX = 5
def learn(tasks, lib, letters, maxsize=MAX):
    solved, trees = {}, {}
    for name, seq in tasks.items():
        e, _ = O.search(seq, lib, maxsize, ok=lambda e, seq=seq: O.holds(e, seq, lib))
        if e is not None: solved[name] = O.show(e); trees[name] = e
    cnt = Counter()
    for e in trees.values():
        for st in set(map(str, O.subtrees(e))): cnt[st] += 1
    for e in trees.values():
        for st in O.subtrees(e):
            if cnt[str(st)] >= 2 and O.size(st, lib) >= 3 and st not in lib.values():
                lib[next(letters)] = st; cnt[str(st)] = 0
    return solved
def hint(name, seq, lib, letters, log):
    """Учитель: остаток r(n) = a(n) − k·a(n−1), только по видимым числам; решение остатка — новое понятие."""
    for k in (1, 2, 3):
        r = [None] + [seq[i] - k * seq[i - 1] for i in range(1, len(seq))]
        vis = r[:O.SEEN]
        # ищем выражение для остатка только от n (без A), чтобы его можно было вставить в исходную задачу
        pts = list(range(1, O.SEEN))
        found = None
        by = {}
        for e in ['n', '1', '2', '3']:
            by[e] = e
        exprs = list(by)
        for a in list(exprs):
            for b in list(exprs):
                for op in O.OPS: exprs.append((op, a, b))
        for e in exprs:
            try:
                if all(O.evaluate(e, p, r, {}) == vis[p] for p in pts) and len(set(vis[1:])) > 1: found = e; break
            except Exception: continue
        if found is not None and not isinstance(found, str):
            nm = next(letters); lib[nm] = found
            log.append(f'{name}: подсказка «остаток a(n) − {k}·a(n−1) = {O.show(found)}» → понятие {nm}')
            e, _ = O.search(seq, lib, MAX, ok=lambda e, seq=seq: O.holds(e, seq, lib))
            if e is not None: return O.show(e)
            del lib[nm]; log[-1] += ' (не помогло, убрано)'
    return None
TEST = {
 'n·3ⁿ': [n * 3**n for n in range(16)], 'n·2ⁿ+1': [n * 2**n + 1 for n in range(16)],
 '2ⁿ+n²': [2**n + n*n for n in range(16)], '3ⁿ−2ⁿ': [3**n - 2**n for n in range(16)],
 'Фибоначчи+n': [x + n for n, x in enumerate(O.rec_seq(lambda a: a[-1] + a[-2], [0, 1], 16))],
 '2·3ⁿ+n': [2 * 3**n + n for n in range(16)], 'n·2ⁿ': [n * 2**n for n in range(16)],
}
if __name__ == '__main__':
    train = {k: v for k, v in O.TASKS.items() if k not in TEST}
    for teacher in (False, True):
        lib = {}; letters = (f'Δ{i}' for i in range(1, 10000)); log = []; t0 = time.time()
        if teacher:   # порядок уроков: от коротких к длинным
            order = sorted(train, key=lambda k: len(set(train[k][:O.SEEN])))
            for i in range(0, len(order), 9): learn({k: train[k] for k in order[i:i + 9]}, lib, letters)
        else:
            learn(train, lib, letters)
        learn(train, lib, letters)
        res = {}
        for name, seq in TEST.items():
            e, _ = O.search(seq, lib, MAX, ok=lambda e, seq=seq: O.holds(e, seq, lib))
            res[name] = O.show(e) if e is not None else None
            if res[name] is None and teacher: res[name] = hint(name, seq, lib, letters, log)
        ok = sum(v is not None for v in res.values())
        print(f"\n{'С УЧИТЕЛЕМ' if teacher else 'УЧЕНИК ОДИН'}: экзамен {ok}/{len(TEST)} (мысль до {MAX} знаков, видит {O.SEEN} чисел, {time.time()-t0:.1f} с)")
        for k, v in res.items(): print(f'   {k}: ' + (f'a(n) = {v}' if v else 'не решил'))
        for l in log: print('   ', l)
        json.dump({'учитель': teacher, 'экзамен': res, 'подсказки': log}, open(f"учитель_{int(teacher)}.json", 'w'), ensure_ascii=False, indent=1)
