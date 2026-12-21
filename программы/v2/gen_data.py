# Collect solved examples: exact shortest chains for reliefs, small (tables) and a bit bigger (new, by search).
import pickle, time, random
exec(open('intuition.py').read().rsplit("if __name__=='__main__':",1)[0])
data=[]; t0=time.time()
W,Hb=4,5
for h in memo:
    if len(h)>=2 and max(h)<=5 and len(h)<=4:
        d,w=bidir(h,maxL=memo[h])
        if w: data.append((h,w))
print('из таблиц:',len(data),f'{time.time()-t0:.0f} с',flush=True)
W,Hb=5,7; random.seed(77); seenh=set(h for h,_ in data)
while time.time()-t0<1100:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(40):
            a=rand_act2(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if not hs or len(hs)<2 or tuple(hs) in seenh: continue
    seenh.add(tuple(hs))
    w=None
    try:
        signal.alarm(20); d,w=bidir(tuple(hs),maxL=len(word)); signal.alarm(0)
    except TO: w=None
    signal.alarm(0)
    if w:
        data.append((tuple(hs),w))
        if len(data)%50==0: pickle.dump(data,open('solved.pkl','wb')); print('решено',len(data),flush=True)
print('всего решённых примеров:',len(data),f'{time.time()-t0:.0f} с',flush=True)
pickle.dump(data,open('solved.pkl','wb'))
