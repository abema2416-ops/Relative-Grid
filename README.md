# Relative Grid

**English summary.** A system of actions on shapes made of lattice cells: stretch or compress part of a shape along one axis by an integer factor (α), delete cells (σ), glue or unglue touching cells (β). Each action has an information loss in bits; each shape has a number of actions needed to build it from one cell. Proven: every vanished cell costs at least 1 bit; cellular stretching equals the affine stretch exactly; in the plane stretching keeps the number of holes and one gluing changes it by at most 1; the factor problem R(H) behind reliefs is NP-hard (NP-hardness of the number of actions itself is not proven). The *segment rule* is exact up to three stretches and fails at four (an 11-cell counterexample); with a third kind of step, *shift* (the author's idea), its general form — the *piece rule* — is exact for any number of steps in any dimension (proved; the tail rule behind it is checked in Lean and on 30 million admissible stretches). Mixing the kinds of steps within one step is necessary: a 12-cell shape needs 5 steps without mixing instead of 4. With deletion σ the number of actions is exactly m or m+1 (m = number of axes the shape spans), so it is computable. In space with partial gluings: a formula for the Euler characteristic, the author's count of holes by pieces, and a new effect — a stretch can open a hole pinched at a point. Core formalized in Lean 4: 52 theorems without libraries (including the tail rule on a line) plus 9 with Mathlib (rank bound, tree method, exact loss count), no sorry.

**Main text 2.6 (24 pp., Russian):** [Русский](основной-текст/osnova-2.6.pdf). New in 2.6: limits of chains without Jordan measurability, infinite chains (when the limit exists; the telescopic tube), a Möbius band from one square in 7 actions with the rotation α° (impossible without rotation). **Main text 2.5 (22 pp.):** [English](основной-текст/osnova-en.pdf) · [Русский](основной-текст/osnova.pdf). **Read the paper:** [English](статья/setka-en.pdf) · [中文](статья/setka-zh.pdf) · [Русский](статья/setka.pdf). Author: Muhammad Zafarov. License: CC BY 4.0 (text), MIT (code). Questions, criticism and counterexamples are welcome — open an Issue.

---

# Относительная сетка

**Система операций над формами любой размерности.** Черновик, версия 1.18 (28 ноября 2026).

**Автор идеи и определений:** Зафаров Мухаммад.
Доказательства записаны с помощью ИИ-помощника (Claude).

## О чём это

Единый язык действий над объектами, разбитыми на ячейки сетки: растянуть или сжать (α), повернуть (α°),
уничтожить (σ), найти касания (γ), склеить и расклеить (β). Для каждого действия считается, сколько
информации (бит) оно теряет, и сколько действий нужно, чтобы построить форму.

## Что в репозитории

| Файл / папка | Что это |
|---|---|
| **`основной-текст/osnova-2.6.pdf`** | **Основной текст 2.6 (24 страницы), последняя версия. Новое: пределы цепочек без условия Жордана; бесконечные цепочки и предел трубы; лента Мёбиуса из одного квадрата за 7 действий с поворотом α° (без поворота нельзя). Начинать с него.** |
| `основной-текст/osnova.pdf` | Основной текст 2.5 (22 страницы), прежняя версия. |
| `основной-текст/osnova-en.pdf` | Main text 2.5 in English (21 pages). |
| `Относительная сетка — черновик 1.18.txt` | Рабочий журнал: полный черновик со всеми проверками и историей версий |
| `Относительная сетка — ядро и аудит.txt` | Строгое определение ядра; таблица: чем подтверждено каждое утверждение (Lean, текст, известный факт, перебор); строгие доказательства |
| **`ПРОСТО.md`** | **Вся теория простыми словами, на одну страницу.** |
| **`статья/setka-v7.pdf`, `статья/setka-v7.tex`** | **Статья, версия 7 (23 декабря 2026): логарифмический закон для одних растяжений, без расклейки: от ½·log₂N до 1,9·log₂N.** |
| **`статья/итоги-24-12.pdf`, `статья/итоги-24-12.md`** | **Итоги 24 декабря 2026: правило отмены для любой ширины; константа логарифмического закона равна 1 в любой размерности (лемма 4, теорема F); где рождаются трещины. Черновики: `статья/черновик-*.md`; сравнение с литературой: `сравнение-с-литературой.md`.** |
| `статья/setka-v6.pdf`, `статья/setka-v6.tex` | Статья, версия 6 (23 декабря 2026): удвоение длин прямых неверно и на плоскости (12 действий, 4096 длин); логарифмический закон для числа действий. Основной текст — `основной-текст/osnova-2.9.tex`. |
| `статья/setka-v5.pdf`, `статья/setka-v5.tex` | Статья, версия 5 (23 декабря 2026): выигрыш обходного пути не ограничен; любое число дыр — за 3 действия (окна — за 4); лемма о козырьках; в пространстве удвоения нет. Основной текст — `основной-текст/osnova-2.8.tex`. |
| `статья/setka-v4.pdf`, `статья/setka-v4.tex` | Статья, версия 4 (22 декабря 2026): доказаны нижние оценки для цепочек через рельефы, полностью описаны рельефы с четырьмя высотами за 3 действия, показано, что обходной путь бывает короче; гипотеза ℓ ≥ E(H) из версии 3 опровергнута. |
| `статья/setka-v3.pdf`, `статья/setka-v3.tex` | Статья, версия 3 (22 декабря 2026): гипотеза ℓ ≥ R(H) опровергнута (рельеф 3,5,11,9,19,29 за 5 действий при R = 6), мера выражений E(H), рельефы с двумя действиями (ширина 2 решена), вычисление ℓ через разрешимые классы. Основной текст — `основной-текст/osnova-2.7.tex` (исправлена оценка ℓ ≤ ℓ(B)+1+R(H)). Программы — `программы/v2`. |
| `статья/setka-v2.pdf`, `статья/setka-v2.tex` | Статья, версия 2 (20 декабря 2026): исправлена оценка сверху для рельефов, теорема о нижней оценке через R(H) для цепочек из целых столбиков, гипотеза ℓ ≥ R(H) с проверкой на 841 рельефе. Программы — `программы/v2`. |
| `статья/setka.pdf`, `статья/setka.tex` | Короткая статья в классическом виде (8 страниц): определения, теоремы с доказательствами, гипотезы, литература |
| `статья/setka-en.pdf` | Та же статья на английском |
| `статья/setka-zh.pdf` | Та же статья на китайском |
| `Относительная сетка — результаты счёта.txt` | Приложение: счёт на малых сетках |
| `рисунки/` | Рисунки 1–22 |
| `программы/` | Программы проверок (как запускать — раздел 12 теории) |
| `lean/` | Формальная запись ядра на Lean 4: 52 теоремы, без sorry, только стандартные аксиомы (файл `Setka/Core.lean` — строгая модель ядра; сборка: `lake build`, проверка аксиом: `lake env lean Check.lean`) |
| `lean-mathlib/` | Ещё 9 теорем на Lean 4 с библиотекой Mathlib: ранговая граница, метод деревьев, точный подсчёт прообразов |

## Специальная и общая система

- **Специальная** — только собственные правила и теоремы системы.
- **Общая** — специальная плюс подключённые формулы геометрии, топологии, теории узлов и других разделов
  (с указанием источников). Словарь понятий и список подключённых разделов — раздел 15 теории.

## Как дополнить

Система открыта для дополнений — см. [CONTRIBUTING.md](CONTRIBUTING.md).

## Лицензия

- Текст и рисунки — [CC BY 4.0](LICENSE): можно свободно копировать, изменять и использовать для любых целей,
  **обязательно указывая автора (Зафаров Мухаммад) и ссылку на этот репозиторий**.
- Программы и файлы Lean — [MIT](LICENSE-CODE).

## Как ссылаться

Зафаров Мухаммад. «Относительная сетка: система операций над формами любой размерности».
Черновик, версия 1.18, 28 ноября 2026. https://github.com/abema2416-ops/Relative-Grid
