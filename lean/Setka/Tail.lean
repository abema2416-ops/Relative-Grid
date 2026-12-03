/-! Правило хвоста (основной текст 2.3, лемма 9.4) и общее правило кусков (теорема 9.5).

Рассматривается одна прямая вдоль оси растяжения; позиции клеток — целые числа (уже умноженные на направление s).
Кусок занимает позиции u … v, соседние клетки куска склеены. Растяжение с закреплённой стороной a и коэффициентом f ≥ 2
переводит клетку группы с позицией x в клетки с позициями a + f(x − a) + j, 0 ≤ j < f; клетки вне группы стоят на месте.

П5 для склейки соседей x, x+1, из которых ровно одна в группе: образы должны коснуться по стороне, лежащей на образе
старой общей стороны при аффинном растяжении T(p) = a + f(p − a). Старая сторона стоит на уровне x + 1, её образ — на уровне
a + f(x + 1 − a). Клетка с позицией p и клетка с позицией q = p + 1 касаются стороной на уровне q. -/
namespace Setka.Tail

/-- Склейка x — x+1, где x в группе, а x+1 нет: какой-то образ x касается неподвижной x+1 по стороне на уровне T. -/
def SurvR (f a : Int) (G : Int → Prop) (x : Int) : Prop :=
  G x → ¬ G (x + 1) → ∃ j, 0 ≤ j ∧ j < f ∧
    ((a + f * (x - a) + j + 1 = x + 1 ∧ x + 1 = a + f * (x + 1 - a)) ∨
     (a + f * (x - a) + j = x + 2 ∧ x + 2 = a + f * (x + 1 - a)))

/-- Склейка x — x+1, где x+1 в группе, а x нет: какой-то образ x+1 касается неподвижной x по стороне на уровне T. -/
def SurvL (f a : Int) (G : Int → Prop) (x : Int) : Prop :=
  ¬ G x → G (x + 1) → ∃ j, 0 ≤ j ∧ j < f ∧
    ((a + f * (x + 1 - a) + j = x + 1 ∧ x + 1 = a + f * (x + 1 - a)) ∨
     (a + f * (x + 1 - a) + j + 1 = x ∧ x = a + f * (x + 1 - a)))

theorem two_mul_le {f t : Int} (hf : 2 ≤ f) (ht : 0 ≤ t) : 2 * t ≤ f * t :=
  Int.mul_le_mul_of_nonneg_right hf ht

/-- Хвост замкнут вперёд: если x в группе, а x+1 — склеенный сосед, то x+1 тоже в группе. -/
theorem forward {f a x : Int} {G : Int → Prop} (hf : 2 ≤ f) (ha : a ≤ x) (hG : G x)
    (h5 : SurvR f a G x) : G (x + 1) := by
  apply Classical.byContradiction; intro hn
  obtain ⟨j, hj0, hjf, hc⟩ := h5 hG hn
  have h1 := two_mul_le hf (show 0 ≤ x + 1 - a by omega)
  have h2 := two_mul_le hf (show 0 ≤ x - a by omega)
  rcases hc with ⟨_, e⟩ | ⟨e1, e2⟩
  · omega
  · -- из e2: f·(x+1−a) = x+2−a, отсюда x = a и f = 2; тогда образы x — это позиции x и x+1, а не x+2
    have hx : x = a := by omega
    subst hx
    have hf2 : f = 2 := by
      have : f * (x + 1 - x) = f := by rw [show x + 1 - x = 1 by omega, Int.mul_one]
      omega
    have : f * (x - x) = 0 := by rw [show x - x = 0 by omega, Int.mul_zero]
    omega

/-- Начало хвоста: если x+1 в группе, а x — склеенный сосед вне группы, то x+1 = a. -/
theorem start {f a x : Int} {G : Int → Prop} (hf : 2 ≤ f) (ha : a ≤ x + 1) (hn : ¬ G x) (hG : G (x + 1))
    (h5 : SurvL f a G x) : x + 1 = a := by
  obtain ⟨j, hj0, hjf, hc⟩ := h5 hn hG
  have h1 := two_mul_le hf (show 0 ≤ x + 1 - a by omega)
  rcases hc with ⟨_, e⟩ | ⟨_, e⟩ <;> omega

/-- Правило хвоста. Кусок занимает позиции u … v, все соседи в нём склеены и для каждой склейки выполнено П5;
    все клетки группы на прямой стоят не левее a. Если группа задевает кусок, то в нём она — ровно позиции от max(u, a) до v. -/
theorem tail {f a u v : Int} {G : Int → Prop} (hf : 2 ≤ f)
    (hanchor : ∀ y, G y → a ≤ y)
    (hR : ∀ x, u ≤ x → x < v → SurvR f a G x)
    (hL : ∀ x, u ≤ x → x < v → SurvL f a G x)
    (hmeet : ∃ y, u ≤ y ∧ y ≤ v ∧ G y) :
    ∀ x, u ≤ x → x ≤ v → (G x ↔ (u ≤ x ∧ a ≤ x)) := by
  obtain ⟨y, hyu, hyv, hy⟩ := hmeet
  have hay := hanchor y hy
  -- спускаемся от y вниз до m = max(u, a): по правилу начала каждая предыдущая клетка тоже в группе
  have down : ∀ n : Nat, u ≤ y - n → a ≤ y - n → G (y - n) := by
    intro n
    induction n with
    | zero => intro _ _; simpa using hy
    | succ k ih =>
      intro hu' ha'
      have hk : G (y - k) := ih (by omega) (by omega)
      apply Classical.byContradiction; intro hn
      have hz : y - ((k + 1 : Nat) : Int) + 1 = y - (k : Int) := by omega
      have hk' : G (y - ((k + 1 : Nat) : Int) + 1) := by rw [hz]; exact hk
      have := start (x := y - ((k + 1 : Nat) : Int)) (G := G) hf (by omega) hn hk' (hL _ hu' (by omega))
      omega
  -- поднимаемся от m до v: хвост замкнут вперёд
  have m_in : ∀ m, u ≤ m → a ≤ m → m ≤ y → G m := by
    intro m hm1 hm2 hm3
    have := down (y - m).toNat (by omega) (by omega)
    rwa [show y - ((y - m).toNat : Int) = m by omega] at this
  intro x hxu hxv
  constructor
  · intro hx; exact ⟨hxu, hanchor x hx⟩
  · rintro ⟨_, hax⟩
    -- m = max(u, a) ≤ y, и от m все позиции до v в группе
    have hm : G (max u a) := m_in (max u a) (by omega) (by omega) (by omega)
    have up : ∀ n : Nat, max u a + n ≤ v → G (max u a + n) := by
      intro n
      induction n with
      | zero => intro _; simpa using hm
      | succ k ih =>
        intro hk
        have := forward (x := max u a + k) (G := G) hf (by omega) (ih (by omega)) (hR _ (by omega) (by omega))
        rwa [show max u a + ↑k + 1 = max u a + ↑(k + 1) by omega] at this
    have := up (x - max u a).toNat (by omega)
    rwa [show max u a + ((x - max u a).toNat : Int) = x by omega] at this

/-- Шаг по кускам: группа на куске — пусто или хвост от max(u, a). Это и есть общее правило кусков на одной прямой:
    любое допустимое растяжение выбирает в каждом куске только «брать или не брать», а сам хвост определён уровнем a. -/
theorem piece_step {f a u v : Int} {G : Int → Prop} (hf : 2 ≤ f)
    (hanchor : ∀ y, G y → a ≤ y)
    (hR : ∀ x, u ≤ x → x < v → SurvR f a G x)
    (hL : ∀ x, u ≤ x → x < v → SurvL f a G x) :
    (∀ x, u ≤ x → x ≤ v → ¬ G x) ∨ (∀ x, u ≤ x → x ≤ v → (G x ↔ max u a ≤ x)) := by
  by_cases hm : ∃ y, u ≤ y ∧ y ≤ v ∧ G y
  · right; intro x hxu hxv
    have := tail hf hanchor hR hL hm x hxu hxv
    constructor
    · intro hx; have := this.mp hx; omega
    · intro hx; exact this.mpr (by omega)
  · left; intro x hxu hxv hx; exact hm ⟨x, hxu, hxv, hx⟩

end Setka.Tail
