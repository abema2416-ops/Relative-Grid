import sys, statistics, random
from mir import *; from agents import *
def live(kind,seed,mem=None,depth=3):
    world=make_world(seed); L=Life(world,seed); log=[]
    pick=(lambda l,lg:random.Random(seed*13+l.t).choice(ACTS)) if kind=='Случайный' else rules_agent if kind=='Правила' else oracle_agent(mem,depth)
    intr=(lambda l:l.bear_near(2)) if kind=='АДВ-Оракул' else None
    while L.t<DAYS*24:
        a=pick(L,log); before=L.hp; terr=L.g[L.x][L.y]
        alive=do(L,a,log,mem if kind=='АДВ-Оракул' else None,intr)
        if mem: 
            hit=sum(1 for e in log[-3:] if e[0]=='медведь' and e[1]>L.t-12)
            mem.learn_hour(terr,1 if hit else 0)
        if not alive or L.hp<=0: break
    cause='выжила' if L.hp>0 else ('медведь' if any(e[0]=='медведь' and e[1]>L.t-6 for e in log) else 'яд' if any(e[0]=='яд' for e in log[-2:]) else 'голод/жажда/холод')
    return L.t/24,cause
if __name__=='__main__':
    LIVES=int(sys.argv[1]) if len(sys.argv)>1 else 20; res={}
    for kind in ('Случайный','Правила','АДВ-Оракул'):
        mem=Memory(); out=[]
        for s in range(LIVES): out.append(live(kind,1000+s,mem))
        res[kind]=out
        days=[d for d,_ in out]; surv=sum(1 for _,c in out if c=='выжила')
        causes={};[causes.__setitem__(c,causes.get(c,0)+1) for _,c in out]
        half=LIVES//2; f=[d for d,_ in out[:half]]; l=[d for d,_ in out[half:]]
        print(f"{kind:12s} дней в среднем {statistics.mean(days):5.1f} | дожили до 60 дней: {surv}/{LIVES} | причины: {causes} | первая половина жизней {statistics.mean(f):5.1f}, вторая {statistics.mean(l):5.1f}")
        if kind=='АДВ-Оракул': print('   что она узнала о ягодах: '+', '.join(f"{c}: яд с вероятностью {mem.p_poison(c):.2f}" for c in mem.berry)+f"; опасность медведя за час: в лесу {mem.bear_rate(ЛЕС):.3f}, на лугу {mem.bear_rate(ЛУГ):.3f}")
