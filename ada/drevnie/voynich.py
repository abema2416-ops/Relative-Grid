# МАНУСКРИПТ ВОЙНИЧА (XV век). Текст: запись Такахаси в алфавите EVA (репозиторий alephmembeth/voynich).
# Честно: тут НЕТ «Ядра» в виде равенств — никто не знает, что там написано. Поэтому АДА не переводит,
# а ищет УСТРОЙСТВО текста и сравнивает его с настоящим языком (английский текст лицензии GPL-3)
# и с двумя видами подделки: (1) те же буквы, перемешанные случайно; (2) те же слова в случайном порядке.
import math, re, collections, random
V = open('/home/claude/alephmembeth/voynich/analysis/takahashi_clean.txt').read()
E = open('/usr/share/common-licenses/GPL-3').read()
def words(t, latin=False):
    return re.findall(r"[a-z]+", t.lower()) if latin else [w for w in re.findall(r"[A-Za-z]+", t)]
def H1(ws):
    c = collections.Counter(ch for w in ws for ch in w + ' '); n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())
def H2(ws):
    s = ' '.join(ws); pairs = collections.Counter(zip(s, s[1:])); first = collections.Counter(s[:-1]); n = sum(pairs.values())
    return -sum(v / n * math.log2(v / first[a]) for (a, b), v in pairs.items())
def zipf(ws):
    f = sorted(collections.Counter(ws).values(), reverse=True)[:300]
    xs = [math.log(i + 1) for i in range(len(f))]; ys = [math.log(v) for v in f]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx)**2 for x in xs)
def repeats(ws): return sum(a == b for a, b in zip(ws, ws[1:])) / len(ws) * 100
def positional(ws, thr=0.9):
    st, en, mid, tot = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for w in ws:
        for i, ch in enumerate(w):
            tot[ch] += 1
            if i == 0: st[ch] += 1
            elif i == len(w) - 1: en[ch] += 1
            else: mid[ch] += 1
    S = [ch for ch in tot if tot[ch] > 100 and st[ch] / tot[ch] >= thr]
    Ee = [ch for ch in tot if tot[ch] > 100 and en[ch] / tot[ch] >= thr]
    return S, Ee
def report(name, ws):
    L = [len(w) for w in ws]; m = sum(L) / len(L); sd = (sum((x - m)**2 for x in L) / len(L))**.5
    S, Ee = positional(ws)
    return [name, len(ws), len(set(ws)), round(H1(ws), 2), round(H2(ws), 2), round(zipf(ws), 2), round(m, 2), round(sd, 2), round(repeats(ws), 2), ''.join(S) or '—', ''.join(Ee) or '—']
vw = words(V); ew = words(E, True); r = random.Random(1)
letters = list(''.join(vw)); r.shuffle(letters); it = iter(letters); fake1 = [''.join(next(it) for _ in w) for w in vw]
fake2 = vw[:]; r.shuffle(fake2)
rows = [report('Войнич', vw), report('английский (GPL-3)', ew), report('Войнич: буквы перемешаны', fake1), report('Войнич: слова перемешаны', fake2)]
head = ['текст', 'слов', 'разных', 'H1 бит', 'H2 бит', 'наклон Ципфа', 'длина', 'разброс', 'повтор подряд %', 'буквы только в начале', 'буквы только в конце']
print(' | '.join(head))
for rr in rows: print(' | '.join(map(str, rr)))
# слово-«скелет»: Войнич известен строением «приставка-середина-окончание»
ends = collections.Counter(w[-2:] for w in vw if len(w) > 2).most_common(6); starts = collections.Counter(w[:2] for w in vw if len(w) > 2).most_common(6)
print('\nчастые начала слов:', starts); print('частые окончания:', ends)
top = collections.Counter(vw).most_common(10); print('частые слова:', top)
