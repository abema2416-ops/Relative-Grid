# Open question: can 3,5,11,9,19,29 be built in 4 actions? Exhaustive BACKWARD search to depth 4 over
# ALL undo steps of the alphabet {U, D, H, HL, T, TL} (no beam, no pruning; seams P5 ignored, which can
# only ADD paths). Reaching (1,) or a small relief with known l within the budget would give a candidate;
# if nothing is reachable, no 4-action chain exists in this alphabet (through reliefs).
import time
exec(open('bidir3.py').read().split('random.seed(7); n=0; rows=[]')[0])
memo={}
for fn in ('/home/claude/np/r36.txt','/home/claude/np/r45.txt'):
    for line in open(fn):
        hs,l=line.split(':'); memo[tuple(map(int,hs.split()))]=int(l)
memo[(1,)]=0
target=(3,5,11,9,19,29); L=4
layer={target}; seen={target}; t0=time.time(); hits=[]
for d in range(0,L+1):
    for h in layer:
        if h in memo and d+memo[h]<=L: hits.append((d,h,memo[h]))
    print(f'глубина {d}: фигур {len(layer)}, всего просмотрено {len(seen)}, кандидатов {len(hits)}, {time.time()-t0:.0f} с',flush=True)
    if d==L: break
    nl=set()
    for h in layer:
        for p,l in undo_with_letters(h):
            if p not in seen: seen.add(p); nl.add(p)
    layer=nl
print('ИТОГ:', 'кандидаты на 4 действия: '+str(hits[:10]) if hits else 'ни одной цепочки из 4 действий в этом алфавите (через рельефы) — значит, нужно 5')
