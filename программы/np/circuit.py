# First tiny "computer" from bodies: a circuit  OUT = AND(IN1, IN2), with a wire step on each input.
# Row 0:  X . Y . Z . . U . . . V . .      U and V are the inputs (they must step up, out of the row).
# Y needs U gone, Z needs V gone, X needs Y and Z gone.  Checked by full search.
import itertools
import trap
trap.W, trap.H = 14, 3
from trap import moves, reach
names='XYZUV'
S=(frozenset({(0,0)}),frozenset({(2,0)}),frozenset({(4,0)}),frozenset({(7,0)}),frozenset({(11,0)}))
T=(frozenset({(2,0),(3,0),(4,0)}),frozenset({(6,0),(7,0),(8,0)}),frozenset({(10,0),(11,0),(12,0)}),
   frozenset({(7,1),(7,2)}),frozenset({(11,1),(11,2)}))
def pic(st): return '\n'.join(''.join(next((names[k] for k in range(5) if (x,y) in st[k]), '.') for x in range(14)) for y in (2,1,0))
print('start\n'+pic(S)); print('target\n'+pic(T)); print('shortest build:', reach(S,T,6))
def go(st,k):   # the move that puts body k on its target, if possible now
    return next((t for i,t in moves(st) if i==k and t[k]==T[k]), None)
# try every order of the 5 "home" moves; record which orders work
ok=[]
for order in itertools.permutations(range(5)):
    st=S
    for k in order:
        st=go(st,k)
        if st is None: break
    if st==T: ok.append(''.join(names[k] for k in order))
print('orders that work:', len(ok), 'of 120')
print('X is always after Y and Z:', all(o.index('X')>max(o.index('Y'),o.index('Z')) for o in ok))
print('Y is always after U, Z after V:', all(o.index('Y')>o.index('U') and o.index('Z')>o.index('V') for o in ok))
print('every order that respects these rules works:', len(ok)==sum(1 for o in itertools.permutations('XYZUV')
      if o.index('X')>max(o.index('Y'),o.index('Z')) and o.index('Y')>o.index('U') and o.index('Z')>o.index('V')))
