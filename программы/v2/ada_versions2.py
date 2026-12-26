# АДА, версии с самоисправлением: каждая версия учится на всём, что видела, затем экзаменуется на
# НОВОЙ таблице. Сломанные правила убиваются, таблица с ошибками уходит в учёбу (журнал), следующая
# версия получает новую способность. Финальный экзамен — таблицы, которых ни одна версия не видела.
exec(open('ada_versions2_head.py').read().replace("te = {h: l for h, l in te.items() if h not in tr}", ""))
STAGES = [['r36.txt', 'r45.txt'], ['ex_5x5.txt'], ['ex_4x6.txt'], ['ex_3x9.txt'], ['ex_6x4.txt'], ['ex_5x6.txt'], ['ex_4x7.txt']]
FINAL = [f for f in ['ex_7x3.txt', 'ex_3x11.txt', 'ex_4x8.txt'] if os.path.exists(f) and os.path.getsize(f) > 0]
CAP = [('альфа', KEYS1, FLAGS1, VAL_CONST, 2), ('бета', KEYS1, FLAGS1, VAL_CONST, 2), ('гамма', KEYS2, FLAGS2, VAL_CONST, 2),
       ('дельта', KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 2), ('эпсилон', KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3),
       ('дзета', KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3)]
pc = lambda m: bin(m).count('1')
def mine(D, keys, flags, vals, k, maxrules=40):
    Hs = list(D); Ls = [D[h] for h in Hs]; Fs = [feats(h) for h in Hs]; ALL = (1 << len(Hs)) - 1
    def mask(p): 
        m = 0
        for i, F in enumerate(Fs):
            if p(F): m |= 1 << i
        return m
    A = []
    for key in keys:
        vs = sorted({F[key] for F in Fs})
        for c in vs:
            A.append((f'{key}={c}', lambda F, key=key, c=c: F[key] == c))
            if c != vs[0]: A.append((f'{key}≥{c}', lambda F, key=key, c=c: F[key] >= c))
            if c != vs[-1]: A.append((f'{key}≤{c}', lambda F, key=key, c=c: F[key] <= c))
    for f in flags: A += [(f, lambda F, f=f: F[f] == 1), ('не ' + f, lambda F, f=f: F[f] == 0)]
    AM = [(n, p, mask(p)) for n, p in A]
    corr = []
    for vn, vf in vals:
        m = 0
        for i, F in enumerate(Fs):
            if vf(F) == Ls[i]: m |= 1 << i
        corr.append((vn, vf, m))
    cand = []
    for r in range(1, k + 1):
        for c in itertools.combinations(range(len(AM)), r):
            m = ALL
            for j in c: m &= AM[j][2]
            if pc(m) < 20: continue
            for vn, vf, cm in corr:
                if m & ~cm == 0: cand.append((pc(m), c, vn, vf, m)); break
    cand.sort(key=lambda x: -x[0]); out = []; cov = 0
    for sup, c, vn, vf, m in cand:
        if pc(m & ~cov) < 20: continue
        preds = [AM[j][1] for j in c]
        out.append((' и '.join(AM[j][0] for j in c), lambda F, preds=preds: all(p(F) for p in preds), vn, vf)); cov |= m
        if len(out) >= maxrules: break
    return out, pc(cov) / len(Hs)
def run(rules, D):
    ans = {}
    for h in D:
        F = feats(h)
        for nm, p, vn, vf in rules:
            if p(F): ans[h] = (vf(F), nm); break
    wrong = [(h, ans[h][0], D[h], ans[h][1]) for h in ans if ans[h][0] != D[h]]
    return len(ans), wrong
def hardest(D):
    mx = max(D.values()); return {h: l for h, l in D.items() if l == mx}, mx
seen = {}; log = []; final = {}; [final.update(load(f)) for f in FINAL]
for i, (vname, keys, flags, vals, k) in enumerate(CAP):
    for f in (STAGES[i] if i < len(STAGES) else []): seen.update(load(f))
    exam_files = STAGES[i + 1] if i + 1 < len(STAGES) else None
    rules, cov = mine(seen, keys, flags, vals, k)
    line = f'{vname:8s} учёба {len(seen):6d} фигур, правил {len(rules):2d}, покрыто {cov:5.1%}'
    if exam_files:
        ex = {}; [ex.update(load(f)) for f in exam_files]; ex = {h: l for h, l in ex.items() if h not in seen}
        got, wrong = run(rules, ex)
        line += f' | экзамен {exam_files[0][3:-4]}: ответила {got}/{len(ex)}, ОШИБОК {len(wrong)}'
        if wrong:
            killed = sorted({w[3] for w in wrong})
            line += f'; убито правил {len(killed)} (напр. «{killed[0]}»: {wrong[0][0]} даёт {wrong[0][2]}, а она сказала {wrong[0][1]})'
        log.append({'v': vname, 'train': len(seen), 'rules': len(rules), 'cov': cov, 'exam': exam_files[0], 'answered': got, 'n': len(ex), 'wrong': len(wrong)})
    print(line, flush=True)
# финал: всё видено — финальные правила учатся на всём и сдают экзамен на нетронутых таблицах
for f in sum(STAGES, []): seen.update(load(f))
rules, cov = mine(seen, KEYS2, FLAGS2, VAL_CONST + VAL_FORM, 3)
final = {h: l for h, l in final.items() if h not in seen}
got, wrong = run(rules, final); hd, mx = hardest(final); hg, hw = run(rules, hd)
print(f'\nФИНАЛ (итоговая версия, учёба {len(seen)} фигур, правил {len(rules)}, покрыто {cov:.1%})')
print(f'  нетронутые таблицы {[f[3:-4] for f in FINAL]}: ответила {got}/{len(final)} ({got/len(final):.1%}), ОШИБОК {len(wrong)}')
print(f'  самые трудные там (ℓ = {mx}): {len(hd)} фигур, ответила {hg}, ошибок {len(hw)}')
for w in wrong[:6]: print('   ошибка:', w)
json.dump({'log': log, 'final': {'answered': got, 'n': len(final), 'wrong': len(wrong), 'hard': [len(hd), hg, len(hw)]},
           'rules': [(nm, vn) for nm, p, vn, vf in rules]}, open('ada_versions2.json', 'w'), ensure_ascii=False, indent=1)
