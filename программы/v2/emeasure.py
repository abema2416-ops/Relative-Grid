# E(H): least number of "expressions" that produce every height, starting from {1}.
# Relaxed state = numbers present that are <= M = max(H), plus a flag "some number > M exists".
# One step adds:
#   U(a,f): a+f(h-a) for every present h>a            (upward stretch from level a)
#   D(m,f): f*min(h,m)+max(h-m,0) for every present h  (downward stretch of the whole relief)
#   T(k)  : k, if some present number is >= k          (sideways copy of the lowest k rows)
# Adding more numbers never hurts the relaxed goal H ⊆ S, so U and D act on all present numbers.
# Numbers > M matter only as sources for T, which the flag records.
def E(H, maxd=8):
    M=max(H); H=frozenset(H)|{1}
    def nxt(st):
        S,big=st; out=set()
        def add(vals):
            vals=list(vals); nb=big or any(v>M for v in vals)
            out.add((S|frozenset(v for v in vals if v<=M), nb))
        top=M if big else max(S)
        for a in range(0,max(S)):
            for f in range(2,M+2): add(a+f*(h-a) for h in S if h>a)
        for m in range(1,max(S)+1):
            for f in range(2,M+2): add(f*min(h,m)+max(h-m,0) for h in S)
        for k in range(2,top+1): out.add((S|{k},big))
        return out
    level={(frozenset({1}),False)}; seen=set(level)
    for d in range(0,maxd+1):
        if any(H<=S for S,_ in level): return d
        nl=set()
        for st in level:
            for t in nxt(st):
                if t not in seen: seen.add(t); nl.add(t)
        level=nl
    return None
