import pymorphy3, wordfreq, re, time, collections
t0=time.time();m=pymorphy3.MorphAnalyzer()
P={'NOUN':'с','ADJF':'п','ADJS':'п','COMP':'п','VERB':'г','INFN':'г','PRTF':'г','PRTS':'г','GRND':'г','NUMR':'ч','ADVB':'н','NPRO':'м','PRED':'н','PREP':'р','CONJ':'з','PRCL':'к','INTJ':'м'}
cyr=re.compile(r'^[а-яё-]+$')
# 1) все начальные формы из словаря OpenCorpora
lem={}
n=0
for word,tag,normal,para_id,idx in m.iter_known_word_parses():
    n+=1
    if not cyr.match(normal) or len(normal)<2: continue
    pos=P.get(tag.POS,'?')
    if normal not in lem: lem[normal]=[pos,0.0]
print('форм в словаре',n,'начальных форм',len(lem),round(time.time()-t0),'с')
# 2) частоты из wordfreq: формы → начальная форма
fr=wordfreq.get_frequency_dict('ru');forms={}
for w,f in fr.items():
    if not cyr.match(w) or len(w)<2: continue
    p=m.parse(w)[0];nf=p.normal_form
    if nf in lem: lem[nf][1]+=f
    elif cyr.match(nf): lem[nf]=[P.get(p.tag.POS,'?'),f]
    if nf!=w and f>2e-7: forms[w]=nf
print('с частотами',sum(1 for v in lem.values() if v[1]>0),'форм→начальная',len(forms),round(time.time()-t0),'с')
order=sorted(lem.items(),key=lambda kv:-kv[1][1]);rank={w:i+1 for i,(w,_) in enumerate(order)}
with open('lemmas.tsv','w') as f:
    for w in sorted(lem): f.write(f"{w}\t{lem[w][0]}\t{rank[w]}\n")
with open('forms.tsv','w') as f:
    for w in sorted(forms): f.write(f"{w}\t{forms[w]}\n")
