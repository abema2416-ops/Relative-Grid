import statistics
from run import *
def batch(seeds,mem,depth=3):
    out=[live('АДВ-Оракул',s,mem,depth) for s in seeds]
    return statistics.mean(d for d,_ in out),sum(c=='выжила' for _,c in out),{c:sum(1 for _,x in out if x==c) for c in set(x for _,x in out)}
test=range(2000,2020)
fresh=batch(test,Memory())
trained=Memory();[live('АДВ-Оракул',s,trained) for s in range(1000,1020)]
exp=batch(test,trained)
print(f"новорождённая (без памяти): {fresh[0]:.1f} дней, дожили {fresh[1]}/20, {fresh[2]}")
print(f"опытная (помнит 20 жизней): {exp[0]:.1f} дней, дожили {exp[1]}/20, {exp[2]}")
for d in (1,2,3):
    m=Memory();[live('АДВ-Оракул',s,m,d) for s in range(1000,1020)]
    r=batch(test,m,d); print(f"Оракул думает на {d} шаг(а) вперёд: {r[0]:.1f} дней, дожили {r[1]}/20")
