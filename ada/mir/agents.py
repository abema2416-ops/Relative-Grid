import random, math, itertools
from mir import *
ACTS=['пить','есть','дрова','укрытие','костёр','разведка','бежать','отдых']
def target(life,act,mem=None):
    g=life.g
    if act=='пить': return nearest(life,lambda x,y:g[x][y]==ВОДА)
    if act=='есть':
        ok=lambda c:True if mem is None else mem.safe(c)
        return nearest(life,lambda x,y:(x,y) in life.berries and life.berries[(x,y)][2]==0 and ok(life.berries[(x,y)][0]))
    if act=='дрова': return nearest(life,lambda x,y:g[x][y]==ЛЕС)
    if act=='укрытие': return nearest(life,lambda x,y:g[x][y]==СКАЛА)
    return None,0
def do(life,act,log,mem=None,interrupt=None):
    g=life.g
    if act in('пить','есть','дрова','укрытие'):
        (p,d)=target(life,act,mem)
        if p is None: act='разведка'
        else:
            for _ in range(60):
                if (life.x,life.y)==p: break
                if not life.step_to(*p,log): return False
                if interrupt and interrupt(life): return True
            if act=='пить': life.water=100; return life.tick(log)
            if act=='есть':
                b=life.berries.get(p)
                if b and b[2]==0:
                    b[2]=72
                    if b[1]: life.hp-=30; log.append(('яд',b[0]))
                    else: life.food=min(100,life.food+35)
                    if mem: mem.learn_berry(b[0],b[1])
                return life.tick(log)
            if act=='дрова':
                for _ in range(2):
                    if not life.tick(log): return False
                life.wood+=3; return True
            if act=='укрытие':
                while life.night():
                    if not life.tick(log): return False
                return life.tick(log)
    if act=='костёр':
        if life.wood>=2: life.wood-=2; life.fire=10
        return life.tick(log)
    if act=='бежать':
        bs=sorted(life.bears,key=lambda b:abs(b[0]-life.x)+abs(b[1]-life.y))
        if bs:
            b=bs[0]; tx=max(0,min(N-1,life.x+5*((life.x>=b[0])*2-1))); ty=max(0,min(N-1,life.y+5*((life.y>=b[1])*2-1)))
            for _ in range(5):
                if not life.step_to(tx,ty,log): return False
            return True
        return life.tick(log)
    if act=='разведка':
        # идти по прямой, держа направление; у края карты — повернуть
        if not hasattr(life,'head'): life.head=life.R.choice(((1,0),(-1,0),(0,1),(0,-1)))
        for _ in range(8):
            nx,ny=life.x+life.head[0],life.y+life.head[1]
            if not(0<=nx<N and 0<=ny<N): life.head=(-life.head[1],life.head[0]) if life.R.random()<0.5 else (life.head[1],-life.head[0]); continue
            if not life.step_to(nx,ny,log): return False
            if interrupt and interrupt(life): return True
        return True
    return life.tick(log)
class Memory:  # память АДВ между жизнями: что узнала о мире
    def __init__(s): s.berry={'синие':[0,0],'чёрные':[0,0],'красные':[0,0]}; s.bear={'лес':[0,1],'луг':[0,1]}; s.lives=0
    def p_poison(s,c): bad,n=s.berry[c]; return (bad+1)/(n+2)
    def safe(s,c): return s.p_poison(c)<0.55
    def learn_berry(s,c,bad): s.berry[c][0]+=bad; s.berry[c][1]+=1
    def learn_hour(s,terrain,attacked): k='лес' if terrain==ЛЕС else 'луг'; s.bear[k][0]+=attacked; s.bear[k][1]+=1
    def bear_rate(s,terrain): a,h=s.bear['лес' if terrain==ЛЕС else 'луг']; return (a+0.5)/(h+5)
def rules_agent(life,log):
    if life.bear_near(2): return 'бежать'
    if life.water<40: return 'пить'
    if life.food<40: return 'есть'
    if life.night() and life.warm<60: return 'укрытие'
    return 'разведка'
def oracle_agent(mem,depth=3):
    # Оракул: для каждой цепочки из depth действий оценивает ожидаемую ценность по выученной модели мира и выбирает лучшую первую.
    def value(st):
        f,w,wa,hp=st['f'],st['w'],st['wa'],st['hp']
        pen=sum(max(0,30-v)*1.5 for v in (f,w,wa))+max(0,-min(f,w,wa))*5
        # запас до цели: успею ли дойти до воды и еды, если пойду потом
        dw=st.get('dw');df=st.get('df')
        mw=w-((dw if dw is not None else 40)+1)*100/72; mf=f-((df if df is not None else 40)+1)*100/336
        pen+=max(0,15-mw)*3+max(0,10-mf)*1.5
        return hp-pen
    def nighthours(t,h):
        return sum(1 for k in range(int(t),int(t+h)) if (k%24)>=20 or (k%24)<6)
    def sim(life,st,act,targets):
        st=dict(st); p,d=targets.get(act,(None,0))
        if act in('пить','есть','дрова','укрытие') and p is None: return st,0.0
        t=st['t'];nt=lambda tt:(tt%24)>=20 or (tt%24)<6
        until_morning=0
        if act=='укрытие':
            k=t+d
            while nt(k): k+=1;until_morning+=1
        hrs={'пить':d+1,'есть':d+1,'дрова':d+2,'укрытие':d+until_morning+1,'костёр':1,'разведка':8,'бежать':5,'отдых':1}[act]
        st['f']-=hrs*100/336; st['w']-=hrs*100/72
        forest=0.6 if act in('есть','дрова','разведка') else 0.2
        risk=1-(1-mem.bear_rate(ЛЕС))**(hrs*forest)*(1-mem.bear_rate(ЛУГ))**(hrs*(1-forest))
        if act=='бежать': risk*=0.2
        cold=nighthours(t,hrs)
        if act=='укрытие': cold=nighthours(t,d)
        if act=='костёр' and st['wood']>=2: cold=0
        st['wa']=min(100,st['wa']-3.5*cold+8*(hrs-cold))
        if act=='пить': st['w']=100
        if act=='есть':
            c=targets.get('есть_цвет');pp=mem.p_poison(c) if c else 0.3
            st['f']=min(100,st['f']+35*(1-pp)); st['hp']-=30*pp*0.5
        if act=='дрова': st['wood']+=3
        if act=='разведка':
            pf=st.get('unseen',0.5)*0.5
            if st.get('dw') is None: st['w']=pf*min(100,st['w']+60)+(1-pf)*st['w']; st['dw']=None if pf<0.3 else 10
            if st.get('df') is None: st['f']=pf*min(100,st['f']+30)+(1-pf)*st['f']
        if act=='пить': st['dw']=0
        if act=='есть': st['df']=0
        if act=='укрытие': risk*=0.3; st['wa']=max(st['wa'],60)
        if act=='костёр':
            if st['wood']>=2: st['wood']-=2; risk=0; st['wa']=100; hrs=10; st['f']-=9*100/336; st['w']-=9*100/72
            else: return st,0.0
        st['hp']-=risk*45; st['t']=t+hrs
        return st,1.0
    def choose(life,log):
        if life.bear_near(2) and life.fire==0: return 'бежать'
        targets={a:target(life,a,mem) for a in('пить','есть','дрова','укрытие')}
        pe=targets['есть'][0];targets['есть_цвет']=life.berries[pe][0] if pe else None
        st0={'f':life.food,'w':life.water,'wa':life.warm,'hp':life.hp,'wood':life.wood,'t':life.t,'dw':targets['пить'][1] if targets['пить'][0] else None,'df':targets['есть'][1] if targets['есть'][0] else None,'unseen':1-len(life.seen)/(N*N)}
        best,bv=None,-1e9
        for seq in itertools.product(ACTS,repeat=depth):
            st=st0;ok=1;v=0
            for i,a in enumerate(seq):
                st,ok=sim(life,st,a,targets)
                if not ok: break
                v+=value(st)*(0.9**i)
            if ok and v>bv: bv,best=v,seq[0]
        return best or 'разведка'
    return choose

# ===== Оракул-2: ценность риска + правила из игр автора (igry_avtora.json) =====
# 1) Катастрофа весит больше вероятности: если удар медведя может убить (hp−45 ≤ 0), к ожидаемому вреду
#    добавляется CAT·риск; смерть от жажды/голода/холода — тоже катастрофа. Обычный вред — по вероятности.
# 2) Правила из его игр: ночью — укрытие или огонь (Антарктида); с медведем — только расстояние (SCP, Зона-19);
#    давно не видно медведя — риск падает, можно выходить (его правило о засаде).
CAT=400
USE_RISK=True; USE_RULES=True
def oracle2_agent(mem,depth=3):
    base=oracle_agent(mem,depth)
    st={'last_bear':-999}
    def choose(life,log):
        if life.bear_near(6): st['last_bear']=life.t
        quiet=life.t-st['last_bear']
        if life.bear_near(2) and life.fire==0: return 'бежать'
        targets={a:target(life,a,mem) for a in('пить','есть','дрова','укрытие')}
        pe=targets['есть'][0];targets['есть_цвет']=life.berries[pe][0] if pe else None
        mult=(3.0 if quiet<6 else (0.7 if quiet>12 else 1.0)) if USE_RULES else 1.0
        best,bv=None,-1e9
        for seq in itertools.product(ACTS,repeat=depth):
            S={'f':life.food,'w':life.water,'wa':life.warm,'hp':life.hp,'wood':life.wood,'t':life.t,'dw':targets['пить'][1] if targets['пить'][0] else None,'df':targets['есть'][1] if targets['есть'][0] else None,'unseen':1-len(life.seen)/(N*N)}
            v=0;ok=1
            for i,a in enumerate(seq):
                hp0=S['hp'];S,ok=_sim2(mem,life,S,a,targets,mult)
                if not ok: break
                lethal=(hp0-45<=0); risk=S.pop('_risk',0)
                v+=(_value(S)-((CAT*risk if lethal else 0)+(CAT if min(S['f'],S['w'])<=0 else 0) if USE_RISK else 0))*(0.9**i)
                # правила автора как небольшой сдвиг
                if i==0 and USE_RULES:
                    night=((life.t%24)>=19 or (life.t%24)<6)
                    safe=life.water>45 and life.food>30   # осторожность никогда не важнее воды и еды
                    sh=targets['укрытие']
                    # ошибки автора — не повторять
                    if night and safe and a=='разведка' and sh[0] is not None and sh[1]<=6: v-=12   # Антарктида: ушёл от укрытия ночью
                    if safe and quiet<6 and a=='разведка': v-=6                                       # «Шпион»: лишний риск на ранних шагах; ледник: опасный путь
                    # лучшие ходы автора — делать
                    if night and safe and a=='костёр' and life.wood>=2: v+=10                          # Антарктида: огонь кольцом
                    if night and safe and a=='укрытие' and sh[0] is not None and sh[1]<=6: v+=8        # вернуться к известному укрытию
                    if life.bear_near(4) and a=='бежать': v+=6                                          # SCP/Зона-19: расстояние, не бой
            if ok and v>bv: bv,best=v,seq[0]
        return best or 'разведка'
    return choose
def _value(st):
    f,w,wa,hp=st['f'],st['w'],st['wa'],st['hp']
    pen=sum(max(0,30-v)*1.5 for v in (f,w,wa))+max(0,-min(f,w,wa))*5
    dw=st.get('dw');df=st.get('df')
    mw=w-((dw if dw is not None else 40)+1)*100/72; mf=f-((df if df is not None else 40)+1)*100/336
    pen+=max(0,15-mw)*3+max(0,10-mf)*1.5
    return hp-pen
def _sim2(mem,life,st,act,targets,mult):
    st=dict(st); p,d=targets.get(act,(None,0))
    if act in('пить','есть','дрова','укрытие') and p is None: return st,0.0
    t=st['t'];nt=lambda tt:(tt%24)>=20 or (tt%24)<6
    um=0
    if act=='укрытие':
        k=t+d
        while nt(k): k+=1;um+=1
    hrs={'пить':d+1,'есть':d+1,'дрова':d+2,'укрытие':d+um+1,'костёр':1,'разведка':8,'бежать':5,'отдых':1}[act]
    st['f']-=hrs*100/336; st['w']-=hrs*100/72
    forest=0.6 if act in('есть','дрова','разведка') else 0.2
    risk=1-(1-min(0.9,mem.bear_rate(ЛЕС)*mult))**(hrs*forest)*(1-min(0.9,mem.bear_rate(ЛУГ)*mult))**(hrs*(1-forest))
    if act=='бежать': risk*=0.2
    nh=lambda a,h:sum(1 for k in range(int(a),int(a+h)) if nt(k))
    cold=nh(t,hrs) if act!='укрытие' else nh(t,d)
    if act=='костёр' and st['wood']>=2: cold=0
    st['wa']=min(100,st['wa']-3.5*cold+8*(hrs-cold))
    if act=='пить': st['w']=100; st['dw']=0
    if act=='есть':
        c=targets.get('есть_цвет');pp=mem.p_poison(c) if c else 0.3
        st['f']=min(100,st['f']+35*(1-pp)); st['hp']-=30*pp*0.5; st['df']=0
    if act=='дрова': st['wood']+=3
    if act=='разведка':
        pf=st.get('unseen',0.5)*0.5
        if st.get('dw') is None: st['w']=pf*min(100,st['w']+60)+(1-pf)*st['w']
        if st.get('df') is None: st['f']=pf*min(100,st['f']+30)+(1-pf)*st['f']
    if act=='укрытие': risk*=0.3; st['wa']=max(st['wa'],60)
    if act=='костёр':
        if st['wood']>=2: st['wood']-=2; risk=0; st['wa']=100; st['f']-=9*100/336; st['w']-=9*100/72
        else: return st,0.0
    st['hp']-=risk*45; st['t']=t+hrs; st['_risk']=risk
    return st,1.0
