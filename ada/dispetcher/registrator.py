# РЕГИСТРАТОР: переводит текстовую задачу в КОД отношений, из кода — в уравнения, и находит, ЧТО СПРАШИВАЮТ.
#   Текст → предложения → каждое предложение сверяется с образцами своего языка → код вида
#   ПЛЮС(А, Б, 5)  «у А на 5 больше, чем у Б»      РАЗ(А, Б, 3)  «у А в 3 раза больше, чем у Б»
#   СУММА(15)     «вместе у них 15»                ВОПРОС(А)     «сколько у А?»
#   Код → уравнения → Диспетчер решает и проверяет. Если предложение не похоже ни на один образец,
#   Регистратор не угадывает: говорит, какую фразу он не понял (исход 4).
# Языки: русский, английский, узбекский. Слова, не нужные для отношений («яблок», «марок»), пропускаются.
import re, sys, os
sys.path.append(os.path.dirname(__file__))
from dispetcher import r_equation
W = r"([A-Za-zА-Яа-яЁёʻ']+)"
PATTERNS = {
 'русский': [
  (rf"у {W} на (\d+) \w* ?больше,? чем у {W}", lambda a, n, b: ('ПЛЮС', a, b, n)),
  (rf"у {W} на (\d+) \w* ?меньше,? чем у {W}", lambda a, n, b: ('ПЛЮС', a, b, '-' + n)),
  (rf"у {W} в (\d+) раза? больше \w* ?,? ?чем у {W}", lambda a, n, b: ('РАЗ', a, b, n)),
  (rf"вместе у них (\d+)", lambda n: ('СУММА', n)),
  (rf"сколько \w+ у {W}", lambda a: ('ВОПРОС', a))],
 'английский': [
  (rf"{W} has (\d+) more \w* ?than {W}", lambda a, n, b: ('ПЛЮС', a, b, n)),
  (rf"{W} has (\d+) fewer \w* ?than {W}", lambda a, n, b: ('ПЛЮС', a, b, '-' + n)),
  (rf"{W} has (\d+) times as many \w* ?as {W}", lambda a, n, b: ('РАЗ', a, b, n)),
  (rf"together they have (\d+)", lambda n: ('СУММА', n)),
  (rf"how many \w+ does {W} have", lambda a: ('ВОПРОС', a))],
 'узбекский': [
  (rf"{W}da {W}dan (\d+) ta ko'?p", lambda a, b, n: ('ПЛЮС', a, b, n)),
  (rf"{W}da {W}dan (\d+) marta ko'?p", lambda a, b, n: ('РАЗ', a, b, n)),
  (rf"ikkalasida jami (\d+)", lambda n: ('СУММА', n)),
  (rf"{W}da nechta", lambda a: ('ВОПРОС', a))],
}
def stem(w): return w.lower()[:3]          # «Аня», «Ани», «Ане» → одно имя
def language(text):
    t = text.lower()
    if re.search(r"[а-яё]", t): return 'русский'
    if re.search(r"\b(da|dan|nechta|jami|ko'p|marta)\b", t): return 'узбекский'
    return 'английский'
def register(text):
    lang = language(text); code, names, missed = [], {}, []
    for sent in re.split(r"[.?!]\s*", text):
        s = sent.strip().lower()
        if not s: continue
        for pat, make in PATTERNS[lang]:
            m = re.search(pat, s)
            if m:
                c = make(*m.groups()); code.append(c)
                for x in c[1:]:
                    if not re.fullmatch(r"-?\d+", x): names.setdefault(stem(x), x.capitalize())
                break
        else: missed.append(sent.strip())
    return lang, code, names, missed
def to_equations(code, names):
    v = {k: f'x{i}' for i, k in enumerate(names)}; eqs, ask = [], None
    for c in code:
        if c[0] == 'ПЛЮС': eqs.append(f'{v[stem(c[1])]} = {v[stem(c[2])]} + ({c[3]})')
        elif c[0] == 'РАЗ': eqs.append(f'{v[stem(c[1])]} = {c[3]}*{v[stem(c[2])]}')
        elif c[0] == 'СУММА': eqs.append(' + '.join(v.values()) + f' = {c[1]}')
        elif c[0] == 'ВОПРОС': ask = stem(c[1])
    return v, eqs, ask
def solve_text(text):
    lang, code, names, missed = register(text)
    print(f'ЗАДАЧА ({lang}): {text}')
    print('  код:   ' + '  '.join(f'{c[0]}(' + ', '.join(x.capitalize() if not re.fullmatch(r"-?\d+", x) else x for x in c[1:]) + ')' for c in code))
    if missed: print(f'  [4] Регистратор не понял фразу: «{missed[0]}» — угадывать запрещено\n'); return 4
    v, eqs, ask = to_equations(code, names)
    if ask is None: print('  [4] не нашёл, что спрашивают\n'); return 4
    print('  уравнения: ' + ';  '.join(eqs) + f'   (где ' + ', '.join(f'{x} — {names[k]}' for k, x in v.items()) + ')')
    t = {'неизвестные': ' '.join(v.values()), 'уравнения': eqs}
    code_, ans, check = r_equation(t)
    if code_ != 1: print(f'  [{code_}] {ans}\n'); return code_
    val = dict(p.split(' = ') for p in ans.split('; ')[0].split(', '))[v[ask]]
    from fractions import Fraction; fv = Fraction(val); sensible = fv >= 0 and fv.denominator == 1
    if not sensible:
        print(f'  [3] уравнения дают {val}, но предметов не бывает {val}: задача с такими числами не имеет решения в целых предметах\n'); return 3
    print(f'  [1] ОТВЕТ: у {names[ask]} — {val}.  Проверка: {check}'); print(); return 1
if __name__ == '__main__':
    tasks = [
     'У Ани на 5 яблок больше, чем у Бори. Вместе у них 15 яблок. Сколько яблок у Ани?',
     'У Вики в 3 раза больше марок, чем у Димы. Вместе у них 24. Сколько марок у Димы?',
     'Tom has 4 more books than Sam. Together they have 20. How many books does Tom have?',
     'Lily has 2 times as many cats as Max. Together they have 9. How many cats does Lily have?',
     "Alida Validan 6 ta ko'p olma bor. Ikkalasida jami 30. Alida nechta?",
     "Karimda Salimdan 4 marta ko'p qalam bor. Ikkalasida jami 25. Karimda nechta?",
     'Поезд вышел из Ташкента в 9 утра со скоростью 80 км/ч. Когда он приедет в Самарканд?',
     'У Ани на 3 конфеты меньше, чем у Бори. Вместе у них 8. Сколько конфет у Ани?',
    ]
    res = [solve_text(t) for t in tasks]
    print('Итог: ' + ', '.join(f'исход {k} — {res.count(k)}' for k in (1, 2, 3, 4)))
