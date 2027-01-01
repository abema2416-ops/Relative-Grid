# Прогон мышления целиком. python3 progon_m.py набор выход часть всего   (набор: 1у, 1п, 2у, 2п)
import json, os, sys
import myslit
S, out, k, m = sys.argv[1], sys.argv[2] + '.' + sys.argv[3], int(sys.argv[3]), int(sys.argv[4]); R = '/home/claude/arcdata/'; D = {'1у': 'arc1/data/training/', '1п': 'arc1/data/evaluation/', '2у': 'arc2/data/training/', '2п': 'arc2/data/evaluation/'}[S]; E = myslit.experience()
F = json.load(open('/home/claude/runs/new2.json')) if S == '2у' else sorted(os.listdir(R + D)); done = {json.loads(l)['task'] for l in open(out)} if os.path.exists(out) else set()
for f in F[k::m]:
    if f in done: continue
    t = json.load(open(R + D + f)); log = {'task': f}
    try: a = myslit.think({'train': t['train'], 'test': [{'input': q['input']} for q in t['test']]}, E, log)
    except Exception as e: a = []; log['ошибка'] = repr(e)
    s = [q['output'] for q in t['test']]; log['решено_с_1'] = a[:1] == [s]; log['решено_с_2'] = s in a; open(out, 'a').write(json.dumps(log, ensure_ascii=False) + '\n')
