# Try to refute conjecture E: on big reliefs with known chains (upper bounds), E(H) must never exceed the chain length.
import pickle, signal, time, random
exec(open('emeasure.py').read().rsplit("if __name__=='__main__':",1)[0])
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
data=[]
for fn in ('solved_struct.pkl','solved_struct2.pkl'):
    data+= [(tuple(h),len(w)) for h,w in pickle.load(open(fn,'rb'))]
data=list(dict(data).items()); random.seed(2); random.shuffle(data)
done=0; viol=[]; tight=0; slow=0; t0=time.time()
for h,L in data:
    if time.time()-t0>540: break
    lb2=int(len(h)>=2)+int(max(h)>=2)
    try:
        signal.setitimer(signal.ITIMER_REAL,2.0); e=E(h,maxd=L); signal.setitimer(signal.ITIMER_REAL,0)
    except TO:
        signal.setitimer(signal.ITIMER_REAL,0); slow+=1; continue
    done+=1
    if e is None: viol.append((h,L,'E>'+str(L)))      # E not reached within L steps: E > L
    elif max(e,lb2)==L: tight+=1
print(f'проверено {done} фигур (не успели за 2 с: {slow}); нарушений E > длины цепочки: {len(viol)}; совпало с цепочкой: {tight}',viol[:5])
