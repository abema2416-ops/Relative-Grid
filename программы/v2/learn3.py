# Learning loop, round 2: learn extra patterns from the failures on set 11, then test on a third, new set 13.
exec(open('learn2.py').read().split('random.seed(11)')[0])
from collections import Counter
def diff(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]: i+=1
    j=0
    while j<min(len(a),len(b))-i and a[-1-j]==b[-1-j]: j+=1
    return a[i:len(a)-j], b[i:len(b)-j]
def make(seed):
    random.seed(seed); n=0; out=[]
    while n<300:
        L_=random.randint(3,6); st=({(0,0)},set()); word=[]
        for _ in range(L_):
            for _ in range(30):
                a=rand_act(st); r=apply(st,a)
                if r: word.append(a); st=r; break
        hs=heights(st[0])
        if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
        n+=1; out.append((word,hs,exact[tuple(hs)]))
    return out
new=Counter()
for word,hs,l in make(11):
    r=learned_reduce(word)
    if len(r)==l: continue
    d,opt=bidir(hs)
    if d==l:
        a,b=diff(r,opt); new[(tuple(x[0] for x in a),tuple(x[0] for x in b))]+=1
print('новых шаблонов из ошибок 2-го набора:',len(new)); [print('  ',c,'·'.join(lp),'→','·'.join(sp)) for (lp,sp),c in new.most_common(6)]
for (lp,sp),c in new.most_common():
    if len(sp)<len(lp) and len(sp)<=3 and (lp,sp) not in rules: rules.append((lp,sp))
ok0=ok1=0
for word,hs,l in make(13):
    r0=reduce3(word); ok0+=len(r0)==l
    if len(r0)==l: ok1+=1; continue
    ok1+= len(learned_reduce(word))==l
print(f'ТРЕТИЙ новый набор: без обучения {ok0}, после двух кругов обучения {ok1} из 300; правил выучено: {len(rules)}')
