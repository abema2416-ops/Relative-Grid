from run import *
mem=Memory()
for s in range(1000,1020):
    world=make_world(s); L=Life(world,s); log=[]; pick=oracle_agent(mem); last=[]
    while L.t<DAYS*24:
        a=pick(L,log); last.append(a); alive=do(L,a,log,mem,lambda l:l.bear_near(2))
        if not alive or L.hp<=0: break
    if L.hp<=0: print(s,f"день {L.t/24:.1f}: еда {L.food:.0f} вода {L.water:.0f} тепло {L.warm:.0f} видела клеток {len(L.seen)}; воду видела: {any(L.g[x][y]==ВОДА for x,y in L.seen)}; последние действия {last[-6:]}")
