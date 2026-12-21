# Faster teacher: upper bound from the student's methods; then search BACKWARD from the target by undoing
# actions, stopping as soon as it reaches a small relief whose exact l is known (tables r36/r45);
# the found chain is completed by a quick search for that small relief and replayed in the faithful model.
import time, signal
exec(open('selftrain.py').read().split('levels=[')[0])
memo={}
for fn in ('/home/claude/np/r36.txt','/home/claude/np/r45.txt'):
    for line in open(fn):
        hs,l=line.split(':'); memo[tuple(map(int,hs.split()))]=int(l)
memo[(1,)]=0
def small_word(h):
    if h==(1,): return []
    Wold,Hold=globals()['W'],globals()['Hb']
    globals()['W'],globals()['Hb']=4,6
    try: d,w=bidir(h,maxL=6)
    finally: globals()['W'],globals()['Hb']=Wold,Hold
    return w
def teacher2(hs, upper):
    tcells=frozenset((x,y) for x,hx in enumerate(hs) for y in range(hx))
    layer={tuple(hs):[]}; seen={tuple(hs)}
    best=None
    for d in range(0,upper):
        for h,tail in layer.items():
            if h in memo and d+memo[h]<upper and (best is None or d+memo[h]<len(best)):
                head=small_word(h)
                if head is None: continue
                s=({(0,0)},set())
                for x in head+tail:
                    s=apply(s,x)
                    if s is None: break
                if s and frozenset(s[0])==tcells: best=head+tail
        if best is not None and len(best)<=d+1: break
        nl={}
        for h,tail in layer.items():
            for p,letter in undo_with_letters(h):
                if p in seen: continue
                seen.add(p); nl[p]=[letter]+tail
        layer=nl
        if not layer: break
    return best
if __name__=='__main__':
    W,Hb=5,8
    stats={'доказано учеником':0,'улучшил учитель':0,'не нашёл':0}; tt=0; n=0
    for word,hs in problems(502,30,5,7):
        n+=1
        signal.alarm(60)
        try: r=learned_reduce(word)
        except TO: r=word
        finally: signal.alarm(0)
        if len(r)==lower(hs): stats['доказано учеником']+=1; continue
        t0=time.time(); signal.alarm(60)
        try: b=teacher2(hs,len(r))
        except TO: b=None
        finally: signal.alarm(0)
        tt+=time.time()-t0
        if b and len(b)<len(r): stats['улучшил учитель']+=1; print(f'{hs}: ученик {len(r)} → учитель {len(b)}',flush=True)
        else: stats['не нашёл']+=1
    print(stats, f'время учителя всего {tt:.0f} с')
