# "Algorithmic neural net": learn an intuition (how often each kind of undo-step lies on a shortest path)
# from many solved small reliefs, then use it to steer a narrow backward search (keep only the most promising
# figures at each step) on big figures. Every found chain is replayed in the faithful model.
import time, pickle, math
exec(open('teacher2.py').read().split("if __name__=='__main__':")[0])
from collections import Counter
def feat(h,p,letter):
    t=letter[0]
    a=letter[2] if t in ('U','D') else None
    f=letter[-1]
    return (t, a==0 if a is not None else None, f==2,
            len(set(p))-len(set(h)), max(p)<max(h), len(p)<len(h),
            (t=='U' and len(letter[1])==sum(1 for x in h if x>letter[2])))
def train(words_by_h):
    pos=Counter(); tot=Counter()
    for hs,word in words_by_h:
        s=({(0,0)},set()); H=[(1,)]
        for x in word:
            s=apply(s,x); H.append(tuple(heights(s[0])) if s and heights(s[0]) else None)
        for i in range(len(word),0,-1):
            h,p=H[i],H[i-1]
            if h is None or p is None: continue
            opts=undo_with_letters(h)
            for q,l in opts: tot[feat(h,q,l)]+=1
            for q,l in opts:
                if q==p: pos[feat(h,q,l)]+=1; break
    return {k:(pos[k]+0.1)/(tot[k]+1) for k in tot}
def beam_search(hs, maxL, B=40, score=None):
    tcells=frozenset((x,y) for x,hx in enumerate(hs) for y in range(hx))
    layer=[(0.0,tuple(hs),[])]; seen={tuple(hs)}
    for d in range(maxL+1):
        for sc,h,tail in layer:
            if h in memo and d+memo[h]<=maxL:
                head=small_word(h)
                if head is None: continue
                s=({(0,0)},set())
                for x in head+tail:
                    s=apply(s,x)
                    if s is None: break
                if s and frozenset(s[0])==tcells: return head+tail
        cand=[]
        for sc,h,tail in layer:
            for p,l in undo_with_letters(h):
                if p in seen: continue
                seen.add(p)
                cand.append((sc+math.log(score.get(feat(h,p,l),0.01)), p, [l]+tail))
        cand.sort(key=lambda z:-z[0]); layer=cand[:B]
        if not layer: return None
    return None
if __name__=='__main__':
    t0=time.time(); data=[]
    W,Hb=4,5
    for h in memo:
        if len(h)>=2 and max(h)<=5 and len(h)<=4:
            d,w=bidir(h,maxL=memo[h])
            if w: data.append((h,w))
    score=train(data); pickle.dump(score,open('intuition.pkl','wb'))
    print(f'Обучение: {len(data)} решённых маленьких рельефов, {len(score)} видов ходов, {time.time()-t0:.0f} с', flush=True)
    for k,v in sorted(score.items(),key=lambda z:-z[1])[:5]: print('   сильный ход',k,f'{v:.2f}')
    W,Hb=5,10
    ok=0; tt=0; n=0
    for word,hs in problems(1003,20,5,8):
        n+=1
        signal.alarm(60)
        try: r=learned_reduce(word)
        except TO: r=word
        finally: signal.alarm(0)
        t1=time.time(); signal.alarm(60)
        try: b=beam_search(hs,len(r)-1,score=score)
        except TO: b=None
        finally: signal.alarm(0)
        tt+=time.time()-t1
        if b: ok+=1; print(f'{hs}: ученик {len(r)} → чутьё {len(b)}',flush=True)
    print(f'Большие 5×10: чутьё нашло короче в {ok} из {n}, время поиска {tt:.0f} с', flush=True)
    W,Hb=6,30
    for target in [(2,3,6,5,10,15),(3,5,11,9,19,29)]:
        t1=time.time(); signal.alarm(300)
        try: b=beam_search(target,5,B=60,score=score)
        except TO: b=None
        finally: signal.alarm(0)
        print(target, 'найдено за', f'{time.time()-t1:.0f} с:', len(b) if b else 'нет', [str(x) for x in b] if b else '', flush=True)
