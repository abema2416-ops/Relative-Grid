# Полный прогон с сохранением догадок каждого метода после каждой задачи (переживает перезапуск).
# python3 progon.py папка_задач выход.jsonl [бюджет]
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arc, vzglyad

def guesses(task, budget):
    P = [(arc.A(p['input']), arc.A(p['output'])) for p in task['train']]; T = [arc.A(p['input']) for p in task['test']]
    r = {'взгляд': [], 'куски': [], 'методы': []}
    try: r['взгляд'] = [(n, [f(t).tolist() for t in T], round(fe, 3)) for n, f, fe in vzglyad.learn_view(P, T, P=arc.P)[:4]]
    except Exception as e: r['ошибка_взгляда'] = repr(e)
    try: r['куски'] = [(n, [f(t).tolist() for t in T], int(n.rsplit('объяснений: ', 1)[1][:-1])) for n, f in vzglyad.learn_pieces_vote(P, T)[:3]]
    except Exception as e: r['ошибка_кусков'] = repr(e)
    r['методы'] = [(n, [x if isinstance(x, list) else x.tolist() for x in o]) for n, o in arc.solve(task, budget)]
    return r

if __name__ == '__main__':
    D, out = sys.argv[1], sys.argv[2]; B = float(sys.argv[3]) if len(sys.argv) > 3 else 10
    done = {json.loads(l)['task'] for l in open(out)} if os.path.exists(out) else set()
    for f in sorted(os.listdir(D)):
        if f in done: continue
        t0 = time.time(); g = guesses(json.load(open(os.path.join(D, f))), B); g['task'] = f; g['время'] = round(time.time() - t0, 1)
        with open(out, 'a') as h: h.write(json.dumps(g, ensure_ascii=False) + '\n')
