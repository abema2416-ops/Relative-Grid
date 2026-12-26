# Продолжение: версии эта, тета, … экзаменуются на самых трудных свежих таблицах (4×8, затем 6×5).
# Новая способность эты (вывод из ошибок альфы–дзеты: правила ломались на НОВОЙ ширине):
#   правило принимается, только если оно встречается и верно на нескольких разных ширинах.
exec(open('ada_versions2.py').read().split('seen = {}; log = []')[0])
def mine_w(D, keys, flags, vals, k, minw):
    rules, cov = mine(D, keys, flags, vals, k, maxrules=80)
    out = []
    Fs = {h: feats(h) for h in D}
    for nm, p, vn, vf in rules:
        widths = {len(h) for h in D if p(Fs[h])}
        if len(widths) >= minw: out.append((nm, p, vn, vf))
    return out
seen = {}
for f in sum(STAGES, []) + ['ex_7x3.txt', 'ex_3x11.txt']: seen.update(load(f))
exams = [f for f in ['ex_4x8.txt', 'ex_6x5.txt'] if os.path.exists(f) and os.path.getsize(f) > 0]
VER = [('эта', 2), ('тета', 3), ('йота', 4), ('каппа', 5)]
print('учёба:', len(seen), 'фигур; экзамены:', exams)
for ex_f in exams:
    ex = {h: l for h, l in load(ex_f).items() if h not in seen}
    hd, mx = hardest(ex)
    print(f'\n=== экзамен {ex_f[3:-4]}: {len(ex)} новых фигур, самые трудные ℓ={mx}: {len(hd)}')
    for vname, minw in VER:
        rules = mine_w(seen, KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3, minw)
        got, wrong = run(rules, ex); hg, hw = run(rules, hd)
        print(f'  {vname:6s} (правило верно минимум на {minw} ширинах) правил {len(rules):2d} | ответила {got}/{len(ex)} ({got/len(ex):5.1%}), ОШИБОК {len(wrong)} | трудные: {hg}/{len(hd)}, ошибок {len(hw)}', flush=True)
        if wrong: print('       напр.:', wrong[0])
    seen.update(ex)   # учится на этой таблице (вместе с ошибками) перед следующим экзаменом
