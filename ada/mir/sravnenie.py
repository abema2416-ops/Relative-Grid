# Короткое сравнение: прежний Оракул и Оракул-2 (риск + правила из игр автора) на 20 одинаковых новых мирах.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import statistics,random
from mir import *; from agents import *
def live2(agent_fn,seed,mem):
    world=make_world(seed); L=Life(world,seed); log=[]; pick=agent_fn(mem)
    while L.t<DAYS*24:
        terr=L.g[L.x][L.y]; a=pick(L,log); alive=do(L,a,log,mem,lambda l:l.bear_near(2))
        hit=sum(1 for e in log[-3:] if e[0]=='медведь' and e[1]>L.t-12); mem.learn_hour(terr,1 if hit else 0)
        if not alive or L.hp<=0: break
    c='выжила' if L.hp>0 else ('медведь' if any(e[0]=='медведь' and e[1]>L.t-6 for e in log) else 'яд' if any(e[0]=='яд' for e in log[-2:]) else 'голод/жажда/холод')
    return L.t/24,c
import agents,sys
modes={'all':[('Оракул (прежний)',oracle_agent,None),('Оракул-2 (риск + игры автора)',oracle2_agent,(True,True))],'abl':[('только ценность риска',oracle2_agent,(True,False)),('только правила из игр',oracle2_agent,(False,True))],'fix':[('Оракул-2 с поправкой «осторожность не ценой жажды»',oracle2_agent,(True,True))]}[sys.argv[1] if len(sys.argv)>1 else 'all']
for name,fn,fl in modes:
    if fl: agents.USE_RISK,agents.USE_RULES=fl
    mem=Memory(); out=[live2(fn,s,mem) for s in range(2000,2020)]
    d=[x for x,_ in out]; cs={}; [cs.__setitem__(c,cs.get(c,0)+1) for _,c in out]
    print(f"{name}: {statistics.mean(d):.1f} дней в среднем, дожили 60 дней {cs.get('выжила',0)}/20, причины {cs}")
