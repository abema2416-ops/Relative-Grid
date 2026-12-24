# Правило для l_rel по фигуре: число разных высот + арифметика высот + теорема 28 (crit3.crit).
# Подобрано по ширинам 4..6; ширина 7 - независимая проверка. Это приближение, а не теорема; только для малых ширин.
from crit3 import crit
def prod(H): return 1 in H and any(p*q in H for p in H for q in H if 1<p<q)
def rule(H):
    k=len(H); return k + (1 not in H and k<=3) - prod(H)
def predict(h):
    r=rule(set(h)); return min(r,3) if crit(h) else max(r,4)
