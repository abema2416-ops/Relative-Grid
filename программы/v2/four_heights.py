# Claim: (A) 3 stretches give at most 4 distinct heights; (B) exactly 4 distinct heights in 3 stretches
# only for a set {1,p,q,pq}. Tested on exact tables and on all known chains (<=3 steps).
import pickle
def good(s):
    s=sorted(s); return len(s)==4 and s[0]==1 and s[1]*s[2]==s[3]
data={}
for fn in ('../r36.txt','../r45.txt'):
    for line in open(fn):
        a,b=line.split(':'); data[tuple(map(int,a.split()))]=int(b)
ex=dict(data); big={}
for fn in ('solved_struct.pkl','solved_struct2.pkl'):
    for h,w in pickle.load(open(fn,'rb')): big[tuple(h)]=min(len(w),big.get(tuple(h),99))
for name,d in (('точные таблицы',ex),('большие фигуры (цепочки)',big)):
    three=[h for h,l in d.items() if l<=3]
    four=[h for h in three if len(set(h))==4]
    print(name,': фигур',len(d),'; за <=3 действия',len(three),'; из них с 4 разными высотами',len(four),'; не вида {1,p,q,pq}:',[h for h in four if not good(set(h))][:5],'; с 5+ высотами:',sum(len(set(h))>4 for h in three))
print('таблица, 4 разные высоты: ℓ при неподходящем наборе:',sorted({l for h,l in ex.items() if len(set(h))==4 and not good(set(h))}))
exec(open('backsolve.py').read())
for h in [(1,2,3,4),(1,2,6,24),(1,4,9,16),(1,3,6,10),(2,3,5,7),(3,5,8,13),(1,3,5,7),(2,5,8,11),(1,3,7,15),(1,3,9,27),(2,4,8,16),(1,2,4,8,16),(1,3,9,27,81)]:
    r=backsolve(h,maxL=5,tlimit=20); n=len(set(h)); lo=4 if n>=5 or (n==4 and not good(set(h))) else 3
    print(h,'снизу',lo,'сверху',len(r[0]) if r else None,'ТОЧНО' if r and len(r[0])==lo else '',flush=True)
