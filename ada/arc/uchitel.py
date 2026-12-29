# Учитель Ады. Для каждого урока:
#  1) экзамен ДО урока: свежие похожие задачи, Ада без этого урока;
#  2) урок: объяснение + метод добавляются в её знания;
#  3) экзамен ПОСЛЕ: снова свежие задачи (новые случайные, не те же самые). Урок сдан только при 100%.
# Задачи каждый раз новые — значит, выучить ответы нельзя, можно только понять метод.
import os, sys, json, time
import numpy as np

def make_task(pairs):
    return {'train': [{'input': a.tolist(), 'output': b.tolist()} for a, b in pairs[:3]],
            'test': [{'input': a.tolist(), 'output': b.tolist()} for a, b in pairs[3:]]}

def exam(L, n, seed, with_lessons, budget=4.0):
    os.environ['ADA_UROKI'] = '1' if with_lessons else '0'
    import arc
    import uroki
    rng = np.random.default_rng(seed); ok = 0; done = 0; fails = []; amb = 0
    while done < n:
        pairs = L['gen'](rng)
        if pairs is None: continue
        P = [(np.asarray(a, np.int16), np.asarray(b, np.int16)) for a, b in pairs]
        t = make_task(P)
        if any(np.array_equal(np.array(t['test'][0]['input']), np.array(p['input'])) for p in t['train']): continue
        # двусмысленная задача: по учебным парам разные известные правила дают разные ответы — учитель её не даёт
        answers = {arc.safe(f, P[3][0]).tobytes() for _, f in uroki.learn_all(P[:3], [P[3][0]])}
        if len(answers) > 1: amb += 1; continue
        done += 1
        try: pr = arc.solve(t, budget)
        except Exception: pr = []
        sol = [x['output'] for x in t['test']]
        good = any(all(p == s for p, s in zip(o, sol)) for _, o in pr[:2])
        ok += good
        if not good and len(fails) < 3: fails.append(t)
    AMB[0] += amb
    return ok, fails

AMB = [0]

def main():
    import uroki
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tetrad_urokov.json')
    old = json.load(open(path)) if os.path.exists(path) else []
    tetrad = []
    for L in uroki.LESSONS:
        if only and L['имя'] not in only: continue
        t0 = time.time(); AMB[0] = 0
        before, _ = exam(L, n, 1000, False)
        rounds = []
        for r in range(3):  # до трёх свежих экзаменов подряд, каждый на новых задачах
            after, fails = exam(L, n, 2000 + 97*r, True)
            rounds.append(after)
            if after < n: break
        print(f'урок «{L["имя"]}»: до урока {before}/{n}, после урока {rounds} из {n} (каждый раз новые задачи), двусмысленных отброшено {AMB[0]}, {time.time()-t0:.0f} с', flush=True)
        if fails: json.dump(fails, open(f'/tmp/urok_fail_{L["имя"].replace(" ", "_")}.json', 'w'))
        tetrad.append({'урок': L['имя'], 'объяснение': L['объяснение'], 'до': f'{before}/{n}',
                       'после': [f'{x}/{n}' for x in rounds], 'сдан': all(x == n for x in rounds) and len(rounds) == 3,
                       'двусмысленных задач отброшено': AMB[0]})
        names = [t['урок'] for t in tetrad]
        merged = [t for t in old if t['урок'] not in names] + tetrad
        order = [l['имя'] for l in uroki.LESSONS]
        merged.sort(key=lambda t: order.index(t['урок']) if t['урок'] in order else 99)
        json.dump(merged, open(path, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
