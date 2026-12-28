# Мир 10×10 км для АДВ: клетка 100 м (100×100 клеток), шаг = 1 час.
# Сравниваем: Случайный, Правила (без будущего и без учёбы), АДВ-Оракул (учится на опыте, планирует с вероятностями, помнит прошлые жизни).
import random, math, collections
N=100; DAYS=60
ЛУГ,ЛЕС,ВОДА,СКАЛА=0,1,2,3
# Параметры мира (учитель меняет их, чтобы давать похожие, другие и совсем другие миры)
PAR=dict(bears=10,berry=0.025,poison='красные',cold=3.5,thirst=3,rivers=1,rocks=6)
def make_world(seed):
    R=random.Random(seed); g=[[ЛУГ]*N for _ in range(N)]
    for _ in range(14):  # лесные массивы
        cx,cy,r=R.randrange(N),R.randrange(N),R.randint(8,20)
        for x in range(max(0,cx-r),min(N,cx+r)):
            for y in range(max(0,cy-r),min(N,cy+r)):
                if (x-cx)**2+(y-cy)**2<r*r and R.random()<0.9: g[x][y]=ЛЕС
    for _ in range(PAR['rivers']):  # реки сверху вниз
        x=R.randrange(N)
        for y in range(N):
            x=max(1,min(N-2,x+R.choice((-1,0,1)))); g[x][y]=ВОДА; g[x+1][y]=ВОДА
    for _ in range(PAR['rocks']):  # скалы с пещерами
        cx,cy=R.randrange(N),R.randrange(N)
        for x in range(max(0,cx-3),min(N,cx+3)):
            for y in range(max(0,cy-3),min(N,cy+3)):
                if g[x][y]!=ВОДА: g[x][y]=СКАЛА
    berries={}  # ягодные кусты в лесу: цвет и ядовитость (ядовиты красные)
    for x in range(N):
        for y in range(N):
            if g[x][y]==ЛЕС and R.random()<PAR['berry']: c=R.choice(('синие','чёрные','красные')); berries[(x,y)]=[c,c==PAR['poison'],0]
    bears=[[R.randrange(N),R.randrange(N)] for _ in range(PAR['bears'])]
    return g,berries,bears
class Life:
    def __init__(s,world,seed):
        s.g,s.berries,s.bears=world; s.R=random.Random(seed*7+1)
        while True:
            s.x,s.y=s.R.randrange(N),s.R.randrange(N)
            if s.g[s.x][s.y]==ЛУГ: break
        s.hp,s.food,s.water,s.warm,s.wood,s.t,s.fire=100.,80.,80.,100.,0,0,0
        s.seen=set(); s.look()
    def night(s): return (s.t%24)>=20 or (s.t%24)<6
    def look(s):
        r=3 if s.g[s.x][s.y]==ЛЕС else 8
        for dx in range(-r,r+1):
            for dy in range(-r,r+1):
                x,y=s.x+dx,s.y+dy
                if 0<=x<N and 0<=y<N: s.seen.add((x,y))
    def tick(s,log=None):
        s.t+=1; s.food-=100/(14*24); s.water-=100/(PAR['thirst']*24)
        shelter=s.g[s.x][s.y]==СКАЛА or s.fire>0
        if s.night() and not shelter: s.warm-=PAR['cold']
        else: s.warm=min(100,s.warm+8)
        if s.fire>0: s.fire-=1
        for b in s.bears:  # медведи бродят по лесу и подходят на запах
            d=abs(b[0]-s.x)+abs(b[1]-s.y)
            if d<6 and s.R.random()<0.5: b[0]+= (s.x>b[0])-(s.x<b[0]); b[1]+=(s.y>b[1])-(s.y<b[1])
            else:
                nx,ny=b[0]+s.R.choice((-1,0,1)),b[1]+s.R.choice((-1,0,1))
                if 0<=nx<N and 0<=ny<N and s.g[nx][ny]==ЛЕС: b[0],b[1]=nx,ny
            if abs(b[0]-s.x)+abs(b[1]-s.y)<=1 and not (s.fire>0) and s.R.random()<0.35:
                s.hp-=45; 
                if log is not None: log.append(('медведь',s.t))
        for k,v in s.berries.items():
            if v[2]>0: v[2]-=1
        if s.food<=0: s.hp-=4
        if s.water<=0: s.hp-=8
        if s.warm<=0: s.hp-=6
        if min(s.food,s.water,s.warm)>30: s.hp=min(100,s.hp+1)
        return s.hp>0
    def step_to(s,tx,ty,log=None):
        if (s.x,s.y)==(tx,ty): return s.tick(log)
        s.x+= (tx>s.x)-(tx<s.x) if abs(tx-s.x)>=abs(ty-s.y) else 0
        if (s.x,s.y)!=(tx,ty) and not (abs(tx-s.x)>abs(ty-s.y)): s.y+=(ty>s.y)-(ty<s.y)
        s.look(); return s.tick(log)
    def bear_near(s,r=4): return any(abs(b[0]-s.x)+abs(b[1]-s.y)<=r for b in s.bears)
def nearest(life,pred,known=True):
    best,bd=None,1e9
    cells=life.seen if known else ((x,y) for x in range(N) for y in range(N))
    for (x,y) in cells:
        if pred(x,y):
            d=abs(x-life.x)+abs(y-life.y)
            if d<bd: best,bd=(x,y),d
    return best,bd
