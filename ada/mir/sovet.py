# Совет ядер АДВ для леса, учитель с двумя учениками и самопереписывание на болванках.
#
# 1) Совет: 10 маленьких ядер. У каждого свой характер (вес катастрофы, запас воды, тяга к разведке,
#    осторожность с медведем, дальность взгляда). Мощность поделена: каждое смотрит на 2 шага (64 цепочки),
#    вместе 640 цепочек — меньше, чем у одного Оракула-2 (512 цепочек × 3 шага).
# 2) Право вето: ядро объявляет действие смертельным, если по его расчёту все цепочки с этим действием
#    ведут к смерти. Вето принято, только если согласны не меньше 2/3 ядер и остаётся хоть одно действие.
# 3) Голоса весят по доверию: ядро, чей выбор чаще совпадал с хорошим исходом, получает больший вес.
# 4) Модель мира не зашита: жажду и холод она измеряет по своему телу, яд ягод — по опыту.
# 5) Учитель даёт миры четырёх видов: похожий, другой (медвежий), зима, жара. Два ученика на двух ядрах
#    процессора проходят одни и те же миры: первый — нынешний совет, второй — болванка (копия с одной правкой).
#    Правка принимается, только если болванка прожила дольше и ни в одном виде мира не стала заметно хуже.
import sys, os, json, random, statistics, itertools, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mir
from mir import *
from agents import ACTS, target, do, Memory, oracle2_agent
import agents

KINDS = {
    'похожий': dict(),
    'другой':  dict(bears=20, berry=0.018),
    'зима':    dict(cold=6.0, poison='чёрные', rocks=3),
    'жара':    dict(thirst=2.0, berry=0.018, poison='синие', rivers=2),
}
BASE = dict(mir.PAR)

def set_world(kind):
    mir.PAR.clear(); mir.PAR.update(BASE); mir.PAR.update(KINDS[kind])

class Mem2(Memory):  # память между жизнями + измеренные законы тела
    def __init__(s):
        super().__init__(); s.wrate = 100/72; s.cold = 3.5; s.trust = None
    def reset_body(s):  # в новом мире законы тела надо мерить заново, а опыт про ягоды — проверять
        s.wrate = 100/72; s.cold = 3.5
        for c in s.berry: s.berry[c] = [round(s.berry[c][0]*0.3), round(s.berry[c][1]*0.3)]

DEFAULT = [  # характеры десяти ядер
    dict(cat=400, wmarg=15, expl=1.0, bear=1.0, disc=0.9),
    dict(cat=800, wmarg=15, expl=0.8, bear=1.5, disc=0.9),
    dict(cat=200, wmarg=10, expl=1.2, bear=0.8, disc=0.9),
    dict(cat=400, wmarg=25, expl=1.0, bear=1.0, disc=0.9),
    dict(cat=400, wmarg=15, expl=1.5, bear=1.0, disc=0.8),
    dict(cat=600, wmarg=20, expl=0.7, bear=2.0, disc=0.95),
    dict(cat=300, wmarg=30, expl=1.0, bear=1.0, disc=0.9),
    dict(cat=400, wmarg=15, expl=1.0, bear=0.6, disc=0.85),
    dict(cat=1000, wmarg=20, expl=0.9, bear=1.2, disc=0.9),
    dict(cat=250, wmarg=12, expl=1.3, bear=1.0, disc=0.95),
]

def nh(a, h):
    return sum(1 for k in range(int(a), int(a+h)) if (k % 24) >= 20 or (k % 24) < 6)

def sim(mem, st, act, targets, ch):
    st = dict(st); p, d = targets.get(act, (None, 0))
    if act in ('пить', 'есть', 'дрова', 'укрытие') and p is None: return st, False
    t = st['t']; um = 0
    if act == 'укрытие':
        k = t+d
        while (k % 24) >= 20 or (k % 24) < 6: k += 1; um += 1
    hrs = {'пить': d+1, 'есть': d+1, 'дрова': d+2, 'укрытие': d+um+1, 'костёр': 1, 'разведка': 8, 'бежать': 5, 'отдых': 1}[act]
    st['f'] -= hrs*100/336; st['w'] -= hrs*mem.wrate
    forest = 0.6 if act in ('есть', 'дрова', 'разведка') else 0.2
    br = lambda tr: min(0.9, mem.bear_rate(tr)*ch['bear']*st['mult'])
    risk = 1-(1-br(ЛЕС))**(hrs*forest)*(1-br(ЛУГ))**(hrs*(1-forest))
    if act == 'бежать': risk *= 0.2
    cold = nh(t, hrs) if act != 'укрытие' else nh(t, d)
    if act == 'костёр' and st['wood'] >= 2: cold = 0
    st['wa'] = min(100, st['wa']-mem.cold*cold+8*(hrs-cold))
    if act == 'пить': st['w'] = 100; st['dw'] = 0
    if act == 'есть':
        c = targets.get('есть_цвет'); pp = mem.p_poison(c) if c else 0.3
        st['f'] = min(100, st['f']+35*(1-pp)); st['hp'] -= 15*pp; st['df'] = 0
    if act == 'дрова': st['wood'] += 3
    if act == 'разведка':
        pf = min(1, st['unseen']*0.5*ch['expl'])
        if st['dw'] is None: st['w'] = pf*min(100, st['w']+60)+(1-pf)*st['w']
        if st['df'] is None: st['f'] = pf*min(100, st['f']+30)+(1-pf)*st['f']
    if act == 'укрытие': risk *= 0.3; st['wa'] = max(st['wa'], 60)
    if act == 'костёр':
        if st['wood'] >= 2: st['wood'] -= 2; risk = 0; st['wa'] = 100; st['f'] -= 9*100/336; st['w'] -= 9*mem.wrate
        else: return st, False
    st['hp'] -= risk*45; st['t'] = t+hrs; st['_risk'] = risk
    return st, True

def value(st, mem, ch):
    f, w, wa, hp = st['f'], st['w'], st['wa'], st['hp']
    pen = sum(max(0, 30-v)*1.5 for v in (f, w, wa))+max(0, -min(f, w, wa))*5
    dw = st['dw']; df = st['df']
    mw = w-((dw if dw is not None else 40)+1)*mem.wrate; mf = f-((df if df is not None else 40)+1)*100/336
    pen += max(0, ch['wmarg']-mw)*3+max(0, 10-mf)*1.5
    return hp-pen

def core_eval(mem, s0, targets, ch):
    """Одно ядро: лучшая ценность каждого первого действия и признак «всё ведёт к смерти»."""
    best = {}; dead = {}
    for seq in itertools.product(ACTS, repeat=2):
        S = s0; v = 0; ok = True; died = False
        for i, a in enumerate(seq):
            hp0 = S['hp']; S, ok = sim(mem, S, a, targets, ch)
            if not ok: break
            risk = S.pop('_risk', 0)
            cat = (ch['cat']*risk if hp0-45 <= 0 else 0)+(ch['cat'] if min(S['f'], S['w']) <= 0 else 0)
            v += (value(S, mem, ch)-cat)*(ch['disc']**i)
            if S['hp'] <= 0 or S['w'] <= 0 or S['f'] <= 0: died = True
        if not ok: continue
        a0 = seq[0]
        if v > best.get(a0, -1e18): best[a0] = v
        dead[a0] = dead.get(a0, True) and died
    return best, dead

def council_agent(mem, chars, stats=None):
    n = len(chars)
    if mem.trust is None or len(mem.trust) != n: mem.trust = [1.0]*n
    st = {'last_bear': -999, 'prev': None}
    def choose(life, log):
        # измерить законы тела по прошлому шагу
        pv = st['prev']
        if pv and life.t > pv[0]:
            dt = life.t-pv[0]
            if life.water < pv[1]: mem.wrate = 0.8*mem.wrate+0.2*min(5, (pv[1]-life.water)/dt)
            nn = nh(pv[0], dt)
            if nn and life.warm < pv[2]-1 and life.fire == 0:
                mem.cold = 0.8*mem.cold+0.2*min(10, max(1, (pv[2]-life.warm+8*(dt-nn))/nn))
        st['prev'] = (life.t, life.water, life.warm)
        if life.bear_near(6): st['last_bear'] = life.t
        if life.bear_near(2) and life.fire == 0: return 'бежать'
        quiet = life.t-st['last_bear']
        targets = {a: target(life, a, mem) for a in ('пить', 'есть', 'дрова', 'укрытие')}
        pe = targets['есть'][0]; targets['есть_цвет'] = life.berries[pe][0] if pe else None
        s0 = {'f': life.food, 'w': life.water, 'wa': life.warm, 'hp': life.hp, 'wood': life.wood, 't': life.t,
              'dw': targets['пить'][1] if targets['пить'][0] else None, 'df': targets['есть'][1] if targets['есть'][0] else None,
              'unseen': 1-len(life.seen)/(N*N), 'mult': 3.0 if quiet < 6 else (0.7 if quiet > 12 else 1.0)}
        evals = [core_eval(mem, s0, targets, ch) for ch in chars]
        acts = set().union(*[set(b) for b, _ in evals]) or {'разведка'}
        # вето: действие убирается, если не меньше 2/3 ядер считают его смертельным
        vetoed = {a for a in acts if sum(1 for _, d in evals if d.get(a, False)) >= (2*n+2)//3}
        applied = bool(vetoed) and vetoed != acts
        if applied: acts -= vetoed
        score = {a: 0.0 for a in acts}
        for i, (b, _) in enumerate(evals):
            cand = {a: b[a] for a in acts if a in b}
            if not cand: continue
            order = sorted(cand, key=cand.get, reverse=True)  # ранговый голос (Борда): лучшему больше очков
            for r, a2 in enumerate(order): score[a2] += mem.trust[i]*(len(order)-1-r)/(len(order)-1 or 1)
        a = max(score, key=lambda x: (score[x], x == 'пить'))
        if stats is not None:
            stats.setdefault('votes', []).append([max(({a2: b[a2] for a2 in acts if a2 in b} or {'разведка': 0}).items(), key=lambda kv: kv[1])[0] == a for b, _ in evals])
            stats['veto'] = stats.get('veto', 0)+(1 if applied else 0)
        return a
    return choose

def live(kind, seed, mem, chars=None, agent='совет'):
    set_world(kind); world = make_world(seed); L = Life(world, seed); log = []; stats = {}
    pick = council_agent(mem, chars, stats) if agent == 'совет' else oracle2_agent(mem)
    while L.t < DAYS*24:
        terr = L.g[L.x][L.y]; a = pick(L, log); alive = do(L, a, log, mem, lambda l: l.bear_near(2))
        hit = sum(1 for e in log[-3:] if e[0] == 'медведь' and e[1] > L.t-12); mem.learn_hour(terr, 1 if hit else 0)
        if not alive or L.hp <= 0: break
    days = L.t/24
    if agent == 'совет' and stats.get('votes'):  # доверие: ядра, согласные с выбором, разделяют исход жизни
        good = days/DAYS-0.5
        agree = [sum(v[i] for v in stats['votes'])/len(stats['votes']) for i in range(len(chars))]
        mem.trust = [max(0.2, min(3.0, t+0.5*good*(g-0.5))) for t, g in zip(mem.trust, agree)]
    cause = 'выжила' if L.hp > 0 else ('медведь' if any(e[0] == 'медведь' and e[1] > L.t-6 for e in log) else 'яд' if any(e[0] == 'яд' for e in log[-2:]) else 'голод/жажда/холод')
    return days, cause, stats.get('veto', 0)

def run_batch(job):
    """Ученик: проходит пачку миров с одной памятью; при смене вида мира заново мерит законы тела."""
    chars, worlds, agent = job
    mem = Mem2(); out = []; prev = None
    for kind, seed in worlds:
        if prev and kind != prev: mem.reset_body()
        prev = kind; out.append((kind,)+live(kind, seed, mem, chars, agent))
    set_world('похожий')
    return out

def mutate(chars, R):
    c = copy.deepcopy(chars); k = R.choice(['cat', 'wmarg', 'expl', 'bear', 'disc']); f = R.choice([0.6, 0.8, 1.25, 1.5])
    who = list(range(len(c))) if R.random() < 0.5 else R.sample(range(len(c)), 3)
    for i in who: c[i][k] = round(min(0.99, c[i][k]*f) if k == 'disc' else c[i][k]*f, 3)
    return c, ("весь совет" if len(who) == len(c) else "ядра "+",".join(str(i+1) for i in sorted(who)))+f": {k} ×{f}"

def by_kind(res):
    d = {}
    for kind, days, *_ in res: d.setdefault(kind, []).append(days)
    return {k: statistics.mean(v) for k, v in d.items()}

if __name__ == '__main__':
    from multiprocessing import Pool
    mode = sys.argv[1] if len(sys.argv) > 1 else 'учёба'
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, 'sovet_zhurnal.json')
    J = json.load(open(path)) if os.path.exists(path) else {'chars': DEFAULT, 'history': []}
    if mode == 'учёба':
        rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        R = random.Random(len(J['history'])+7)
        with Pool(2) as pool:
            for r in range(rounds):
                # учитель: новая пачка миров каждого вида (тренировочные зёрна 5000+)
                worlds = [(k, 5000+100*len(J['history'])+10*r+j) for k in KINDS for j in range(2)]
                R.shuffle(worlds)
                cand, what = mutate(J['chars'], R)
                cur, new = pool.map(run_batch, [(J['chars'], worlds, 'совет'), (cand, worlds, 'совет')])
                mc, mn = statistics.mean(d for _, d, *_ in cur), statistics.mean(d for _, d, *_ in new)
                kc, kn = by_kind(cur), by_kind(new)
                ok = mn >= mc+0.5 and all(kn[k] >= kc[k]-3 for k in kc)
                J['history'].append({'правка': what, 'было': round(mc, 2), 'стало': round(mn, 2), 'принята': ok})
                if ok: J['chars'] = cand
                print(f"раунд {r+1}: {what}: было {mc:.1f} дн, болванка {mn:.1f} дн → {'ПРИНЯТА' if ok else 'отклонена'}", flush=True)
                json.dump(J, open(path, 'w'), ensure_ascii=False, indent=1)
    elif mode == 'проверка':
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        worlds = [(k, 9000+j) for k in KINDS for j in range(n)]  # миры, которых не было в учёбе
        jobs = [(None, worlds, 'оракул2'), (DEFAULT, worlds, 'совет'), (J['chars'], worlds, 'совет')]
        names = ['Оракул-2 (одно ядро)', 'Совет до учёбы', 'Совет после учёбы']
        with Pool(2) as pool: res = pool.map(run_batch, jobs)
        out = {}
        for name, r in zip(names, res):
            bk = by_kind(r); surv = sum(1 for _, _, c, _ in r if c == 'выжила'); vet = sum(v for *_, v in r)
            out[name] = {'всего': round(statistics.mean(d for _, d, *_ in r), 2), 'выжили': f"{surv}/{len(r)}", **{k: round(v, 1) for k, v in bk.items()}, 'вето': vet}
            print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(here, 'sovet_proverka.json'), 'w'), ensure_ascii=False, indent=1)
