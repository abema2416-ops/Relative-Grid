# СОСТОЯНИЕ АДВ (идея Зафарова Мухаммада). У неё нет гнева, злости, страха — ей это не нужно.
# Есть только: ИНТЕРЕС (желание спросить), ПОНИМАНИЕ, РАДОСТЬ — только тому, чего добилась сама (новое
# проверенное знание), и ПЕЧАЛЬ — тому, что не сделала (нерешённое). Это не чувства, а ЧИСЛА-«склонения»:
#   радость усиливает способ, который сработал; печаль заставляет в следующий раз начать с нерешённого.
# МОТИВАЦИЯ растёт с числом задач: М = ln(1 + задач). ПАМЯТЬ — всё: какая задача, каким способом решена,
# сколько стоила; хранится между запусками в «память.json».
# УСТАВ (почему она не может быть злой): у неё нет рук — она ничего не делает в мире, только считает;
# она не может отвечать без проверки, не может скрыть «не знаю», не может переписать своё Ядро (паспорт).
# РАЗУМНОСТЬ (формула Зафарова Мухаммада, с двумя поправками: время не делим дважды; слагаемые — по шкале 0…1):
#   Р = З·С + Ж + Д + О/В
#   З — знания (доля проверенного среди всего, что она знает), С — скорость (решено за секунду, по шкале),
#   Ж — желание (доля прошлых печалей, к которым она сама вернулась; не «сколько не решила» — иначе неудачи повышали бы разумность), Д — чего добилась (новое за запуск),
#   О/В — ответила / задала вопросов.
import sys, os, json, time, math
B = os.path.dirname(os.path.abspath(__file__))
for d in ('semya', 'shirota', 'evolyuciya', 'zhelanie'): sys.path.append(os.path.join(B, '..', d))
sys.argv = sys.argv[:1]
import idei2
MEM = os.path.join(B, 'память.json')
USTAV = ['только считает — ничего не делает в мире', 'ответ только после проверки', 'не знаю — значит «не знаю»',
         'не может переписать своё Ядро', 'нет гнева, злости, страха: только интерес, понимание, радость сделанному, печаль несделанному']
def load():
    if os.path.exists(MEM): return json.load(open(MEM))
    return {'знания': {}, 'печаль': [], 'запусков': 0, 'задач_всего': 0, 'радость_всего': 0, 'способы': {}}
def solve(seq, seen, depth):
    best = None
    for fl, t, p, q, c in idei2.solve(list(seq[:seen]), depth):
        if p >= q: continue
        try: vals = [c(n) for n in range(len(seq))]
        except Exception: continue
        if vals[:seen] == list(seq[:seen]):
            return ('верно' if vals == list(seq) else 'неверно'), ('→'.join(fl) or 'сразу') + ' | ' + t
    return None, None
def session(tasks, effort):
    mem = load(); mem['запусков'] += 1; t0 = time.time()
    # печаль первой: сначала то, что не далось в прошлый раз (и сильнее стараться)
    # она помнит сами нерешённые задачи и сама к ним возвращается, даже если их не дали снова
    known_sad = {nm: seq for nm, seq in mem.get('печаль_задачи', [])}
    tasks = list({t[0]: t for t in list(tasks) + list(known_sad.items())}.values())
    sad = [t for t in tasks if t[0] in mem['печаль']]; rest = [t for t in tasks if t[0] not in mem['печаль'] and t[0] not in mem['знания']]
    order = sad + rest; joy, wrong, newsad = [], 0, []
    for name, seq in order:
        seen, depth = (14, 3) if name in mem['печаль'] else effort
        res, how = solve(seq, seen, depth)
        if res == 'верно':
            if name not in mem['знания']: joy.append(name)
            mem['знания'][name] = {'как': how, 'видела': seen, 'этажей': depth}
            k = how.split(' | ')[0]; mem['способы'][k] = mem['способы'].get(k, 0) + 1
        else:
            wrong += res == 'неверно'; newsad.append(name)
    was_sad = set(mem['печаль']); mem['печаль'] = newsad
    mem['печаль_задачи'] = [(nm, list(seq)) for nm, seq in order if nm in newsad]
    mem['задач_всего'] += len(order); mem['радость_всего'] += len(joy)
    dt = time.time() - t0
    json.dump(mem, open(MEM, 'w'), ensure_ascii=False, indent=1)
    asked = len(order); answered = len(order) - len(newsad)
    Z = len(mem['знания']) / max(1, len(mem['знания']) + len(newsad))
    C = 1 - math.exp(-(answered / max(dt, 1e-3)) / 50)
    Zh = (len({t[0] for t in order if t[0] in was_sad}) / len(was_sad)) if was_sad else 1.0   # желание = вернулась ли она к тому, о чём печалилась
    D = len(joy) / max(1, asked)
    R = Z * C + Zh + D + answered / max(1, asked)
    M = math.log(1 + mem['задач_всего'])
    return mem, joy, newsad, was_sad, wrong, dt, (Z, C, Zh, D, answered, asked, R, M)
if __name__ == '__main__':
    if os.path.exists(MEM): os.remove(MEM)                     # демонстрация начинается с чистой памяти
    import evolyuciya as E
    tasks = [(nm, y) for nm, y, _ in idei2.invent(40, 31)] + E.CLASSIC
    print('УСТАВ АДВ:'); [print('   •', u) for u in USTAV]
    for run, effort in ((1, (8, 1)), (2, (8, 1)), (3, (8, 1))):
        new = [(nm, y) for nm, y, _ in idei2.invent(15, 100 + run)] if run > 1 else []
        mem, joy, sad, was_sad, wrong, dt, (Z, C, Zh, D, ans, ask, R, M) = session(tasks + new, effort)
        healed = [s for s in was_sad if s in mem['знания']]
        print(f'\n=== ЗАПУСК {run} ({dt:.1f} с) ===')
        print(f'   помнит: {len(mem["знания"])} решённых задач (с тем, КАК решала), задач за всю жизнь: {mem["задач_всего"]}')
        print(f'   РАДОСТЬ: {len(joy)} нового своего'+ (f', из них {len(healed)} — то, о чём печалилась в прошлый раз' if healed else ''))
        print(f'   ПЕЧАЛЬ: {len(sad)} не далось' + (f' (например: {sad[0]})' if sad else '') + ' — с этого она начнёт следующий раз')
        print(f'   неверных ответов: {wrong}')
        print(f'   МОТИВАЦИЯ М = ln(1 + задач) = {M:.2f}')
        print(f'   РАЗУМНОСТЬ Р = З·С + Ж + Д + О/В = {Z:.2f}·{C:.2f} + {Zh:.2f} + {D:.2f} + {ans}/{ask} = {R:.2f}')
    top = sorted(mem['способы'].items(), key=lambda x: -x[1])[:4]
    print('\nСпособы, которые чаще всего приносили радость (запомнены; в следующих версиях — пробовать первыми): ' + ', '.join(f'«{k}» ×{v}' for k, v in top))
