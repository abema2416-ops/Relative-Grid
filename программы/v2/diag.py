exec(open('teacher2.py').read().split("if __name__=='__main__':")[0])
W,Hb=5,8
c={'доказано':0,'учитель нашёл короче':0,'учитель короче не нашёл':0}
for word,hs in problems(1002,20,5,7):
    signal.alarm(60)
    try: r=learned_reduce(word)
    except TO: r=word
    finally: signal.alarm(0)
    lb=lower(hs)
    if len(r)==lb: c['доказано']+=1; continue
    signal.alarm(60)
    try: b=teacher2(hs,len(r))
    except TO: b=None
    finally: signal.alarm(0)
    if b and len(b)<len(r): c['учитель нашёл короче']+=1; print(hs,'ученик',len(r),'учитель',len(b),'нижняя',lb)
    else: c['учитель короче не нашёл']+=1; print(hs,'ученик',len(r),'нижняя оценка',lb,'— короче не найдено')
print(c)
