import Setka.Core
/-!
# Фигуры за два растяжения — отрезки и гребёнки (теорема `thm:comb`)

Если фигура получена из одной клетки двумя растяжениями (второе — с правилом П3),
то это отрезок или гребёнка: отрезок вдоль оси `i` («спинка») и зубцы одной длины,
отходящие от части клеток спинки в одну сторону вдоль другой оси `j`.
-/
namespace Setka.Core

variable {n : Nat}

theorem upd_upd (b : Pt n) (i : Fin n) (v w : Int) : upd (upd b i v) i w = upd b i w := by
  funext k; by_cases h : k = i <;> simp [upd, h]

theorem upd_inj {b : Pt n} {i : Fin n} {v w : Int} (h : upd b i v = upd b i w) : v = w := by
  have := congrFun h i; simpa using this

theorem dir_sq {s : Int} (hs : Dir s) (u : Int) : s * (s * u) = u := by
  rcases hs with rfl | rfl <;> omega

/-- Отрезок вдоль оси `i`. -/
def IsSeg (O : Obj n) : Prop :=
  ∃ (b : Pt n) (i : Fin n) (lo hi : Int), lo ≤ hi ∧ ∀ x, O x ↔ ∃ v, lo ≤ v ∧ v ≤ hi ∧ x = upd b i v

/-- Отрезок в «s-координатах»: позиция u, клетка `upd b i (s*u)`. -/
def SegS (O : Obj n) (b : Pt n) (i : Fin n) (s U0 U1 : Int) : Prop :=
  ∀ x, O x ↔ ∃ u, U0 ≤ u ∧ u ≤ U1 ∧ x = upd b i (s * u)

theorem isSeg_of_segS {O : Obj n} {b : Pt n} {i : Fin n} {s U0 U1 : Int} (hs : Dir s)
    (h01 : U0 ≤ U1) (h : SegS O b i s U0 U1) : IsSeg O := by
  rcases hs with rfl | rfl
  · refine ⟨b, i, U0, U1, h01, fun x => ?_⟩
    rw [h x]; constructor
    · rintro ⟨u, h1, h2, rfl⟩; exact ⟨u, h1, h2, by simp⟩
    · rintro ⟨v, h1, h2, rfl⟩; exact ⟨v, h1, h2, by simp⟩
  · refine ⟨b, i, -U1, -U0, by omega, fun x => ?_⟩
    rw [h x]; constructor
    · rintro ⟨u, h1, h2, rfl⟩; exact ⟨-u, by omega, by omega, by congr 1; omega⟩
    · rintro ⟨v, h1, h2, rfl⟩; exact ⟨-v, by omega, by omega, by congr 1; omega⟩

theorem segS_of_isSeg {O : Obj n} {b : Pt n} {i : Fin n} {lo hi s : Int} (hs : Dir s) (hlh : lo ≤ hi)
    (h : ∀ x, O x ↔ ∃ v, lo ≤ v ∧ v ≤ hi ∧ x = upd b i v) :
    SegS O b i s (min (s * lo) (s * hi)) (max (s * lo) (s * hi)) := by
  intro x; rw [h x]
  rcases hs with rfl | rfl
  · constructor
    · rintro ⟨v, h1, h2, rfl⟩; exact ⟨v, by omega, by omega, by congr 1; omega⟩
    · rintro ⟨u, h1, h2, rfl⟩; exact ⟨u, by omega, by omega, by congr 1; omega⟩
  · constructor
    · rintro ⟨v, h1, h2, rfl⟩; exact ⟨-v, by omega, by omega, by congr 1; omega⟩
    · rintro ⟨u, h1, h2, rfl⟩; exact ⟨-u, by omega, by omega, by congr 1; omega⟩

/-- Первый шаг: растяжение одной клетки — отрезок. -/
theorem first_step (c : Pt n) (Z : Obj n) (i : Fin n) (s : Int) (hs : Dir s) (f : Nat) (hf : 2 ≤ f)
    (a : Int) (ha : Anchor (single c) Z i s a) :
    SegS (stretch (single c) Z i s f a) c i s (s * c i) (s * c i + (f - 1 : Nat)) := by
  obtain ⟨⟨e, he, hz, hea⟩, _⟩ := ha
  simp only [single] at he; subst he
  intro x
  simp only [stretch, single]
  constructor
  · rintro (⟨rfl, hn⟩ | ⟨c', rfl, _, j, hj, rfl⟩)
    · exact absurd hz hn
    · refine ⟨s * c' i + j, by omega, by omega, ?_⟩
      rw [hea, Int.sub_self, Int.mul_zero, Int.add_zero]
  · rintro ⟨u, h1, h2, rfl⟩
    refine Or.inr ⟨e, rfl, hz, (u - s * e i).toNat, by omega, ?_⟩
    rw [hea, Int.sub_self, Int.mul_zero, Int.add_zero, Int.toNat_of_nonneg (by omega)]
    congr 2; omega

/-- Деление с остатком: `m = f*q + r`, `0 ≤ r < f`, и `q < m` при `m ≥ 1`, `f ≥ 2`. -/
theorem divmod (m : Int) (f : Nat) (hf : 2 ≤ f) (hm : 0 ≤ m) :
    ∃ q r : Int, m = f * q + r ∧ 0 ≤ r ∧ r < f ∧ 0 ≤ q ∧ (1 ≤ m → q < m) := by
  have hf0 : (0 : Int) < f := by omega
  refine ⟨m / f, m % f, (Int.mul_ediv_add_emod m f).symm, Int.emod_nonneg _ (by omega),
    Int.emod_lt_of_pos _ hf0, Int.ediv_nonneg hm (by omega), fun h1 => ?_⟩
  have e := Int.mul_ediv_add_emod m f
  have r0 := Int.emod_nonneg m (show (f : Int) ≠ 0 by omega)
  have q0 : 0 ≤ m / f := Int.ediv_nonneg hm (by omega)
  have : (2 : Int) * (m / f) ≤ f * (m / f) := Int.mul_le_mul_of_nonneg_right (by omega) q0
  omega

/-- Второй шаг вдоль той же оси (с П3) снова даёт отрезок. -/
theorem same_axis {O : Obj n} {b : Pt n} {i : Fin n} {s U0 U1 : Int} (hs : Dir s) (hseg : SegS O b i s U0 U1)
    (Z : Obj n) (f : Nat) (hf : 2 ≤ f) (a : Int) (ha : Anchor O Z i s a) (hp : P3 O Z i s f a) :
    SegS (stretch O Z i s f a) b i s U0 (a + f * (U1 - a + 1) - 1) ∧ U0 ≤ a + f * (U1 - a + 1) - 1 := by
  obtain ⟨⟨e, he, hze, hea⟩, hmin⟩ := ha
  obtain ⟨ue, hue1, hue2, rfl⟩ := (hseg e).1 he
  have hea' : ue = a := by rw [upd_same, dir_sq hs] at hea; exact hea
  subst hea'
  -- клетка спинки в s-координате u
  have pos : ∀ u, s * (upd b i (s * u)) i = u := fun u => by rw [upd_same, dir_sq hs]
  -- (A) все клетки с u ≥ a входят в группу
  have hA : ∀ m : Nat, ∀ u, u - ue = m → U0 ≤ u → u ≤ U1 → Z (upd b i (s * u)) := by
    intro m
    induction m using Nat.strongRecOn with
    | _ m ih =>
      intro u hu h0 h1
      by_cases hm0 : m = 0
      · have : u = ue := by omega
        subst this; exact hze
      obtain ⟨q, r, hqr, hr0, hrf, hq0, hqm⟩ := divmod (m : Int) f hf (by omega)
      have hq' := hqm (by omega)
      have hzq : Z (upd b i (s * (ue + q))) :=
        ih q.toNat (by omega) (ue + q) (by omega) (by omega) (by omega)
      refine Classical.byContradiction fun hz => ?_
      apply hp _ ((hseg _).2 ⟨u, h0, h1, rfl⟩) hz
      refine ⟨upd b i (s * (ue + q)), (hseg _).2 ⟨ue + q, by omega, by omega, rfl⟩, hzq, r.toNat, by omega, ?_⟩
      rw [upd_upd, pos, show ue + q - ue = q by omega]; congr 1; congr 1; rw [Int.toNat_of_nonneg hr0]; omega
  have hf0 : (0 : Int) < f := by omega
  have key : ue ≤ ue + f * (U1 - ue + 1) - 1 := by
    have : (f : Int) * 1 ≤ f * (U1 - ue + 1) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    omega
  refine ⟨fun x => ?_, by omega⟩
  constructor
  · rintro (⟨hx, hzx⟩ | ⟨c, hc, hzc, j, hj, rfl⟩)
    · obtain ⟨u, h0, h1, rfl⟩ := (hseg x).1 hx
      have : u < ue := by
        refine Classical.byContradiction fun hlt => ?_; exact hzx (hA (u - ue).toNat u (by omega) h0 h1)
      exact ⟨u, h0, by omega, rfl⟩
    · obtain ⟨u, h0, h1, rfl⟩ := (hseg c).1 hc
      have hu := hmin _ hc hzc; rw [pos] at hu
      refine ⟨ue + f * (u - ue) + j, ?_, ?_, ?_⟩
      · have : 0 ≤ (f : Int) * (u - ue) := Int.mul_nonneg (by omega) (by omega)
        omega
      · have : (f : Int) * (u - ue) ≤ f * (U1 - ue) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
        have e2 : (f : Int) * (U1 - ue + 1) = f * (U1 - ue) + f := by rw [Int.mul_add, Int.mul_one]
        omega
      · rw [upd_upd, pos]
  · rintro ⟨p, h0, h1, rfl⟩
    by_cases hpa : p < ue
    · refine Or.inl ⟨(hseg _).2 ⟨p, h0, by omega, rfl⟩, fun hz => ?_⟩
      have := hmin _ ((hseg _).2 ⟨p, h0, by omega, rfl⟩) hz; rw [pos] at this; omega
    · obtain ⟨q, r, hqr, hr0, hrf, hq0, _⟩ := divmod (p - ue) f hf (by omega)
      have hqU : q ≤ U1 - ue := by
        refine Classical.byContradiction fun hgt => ?_
        have : (f : Int) * (U1 - ue + 1) ≤ f * q := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
        omega
      refine Or.inr ⟨upd b i (s * (ue + q)), (hseg _).2 ⟨ue + q, by omega, by omega, rfl⟩,
        hA q.toNat (ue + q) (by omega) (by omega) (by omega), r.toNat, by omega, ?_⟩
      rw [upd_upd, pos, show ue + q - ue = q by omega]; congr 1; congr 1; rw [Int.toNat_of_nonneg hr0]; omega

/-- Гребёнка: спинка — отрезок `[lo, hi]` вдоль оси `i` через `b`; зубцы длины `g` вдоль оси `j`
в сторону `s` от клеток спинки с позициями из `T` (хотя бы одной). -/
def IsComb (O : Obj n) : Prop :=
  ∃ (b : Pt n) (i j : Fin n) (lo hi s : Int) (g : Nat) (T : Int → Prop),
    i ≠ j ∧ lo ≤ hi ∧ Dir s ∧ 1 ≤ g ∧ (∃ v, lo ≤ v ∧ v ≤ hi ∧ T v) ∧
    ∀ x, O x ↔ (∃ v, lo ≤ v ∧ v ≤ hi ∧ x = upd b i v) ∨
      (∃ v, lo ≤ v ∧ v ≤ hi ∧ T v ∧ ∃ m : Nat, 1 ≤ m ∧ m ≤ g ∧ x = upd (upd b i v) j (b j + s * m))

/-- Второй шаг вдоль другой оси даёт гребёнку. -/
theorem other_axis {O : Obj n} {b : Pt n} {i : Fin n} {lo hi : Int} (hlh : lo ≤ hi)
    (hseg : ∀ x, O x ↔ ∃ v, lo ≤ v ∧ v ≤ hi ∧ x = upd b i v)
    (Z : Obj n) (j : Fin n) (hij : i ≠ j) (s : Int) (hs : Dir s) (f : Nat) (hf : 2 ≤ f) (a : Int)
    (ha : Anchor O Z j s a) : IsComb (stretch O Z j s f a) := by
  obtain ⟨⟨e, he, hze, hea⟩, _⟩ := ha
  obtain ⟨ve, h1, h2, rfl⟩ := (hseg e).1 he
  have hji : j ≠ i := fun h => hij h.symm
  have hbj : ∀ v, (upd b i v) j = b j := fun v => upd_other b v hji
  have hea' : a = s * b j := by rw [← hea, hbj]
  subst hea'
  refine ⟨b, i, j, lo, hi, s, f - 1, fun v => Z (upd b i v), hij, hlh, hs, by omega,
    ⟨ve, h1, h2, hze⟩, fun x => ?_⟩
  have img : ∀ v (k : Nat), upd (upd b i v) j (s * (s * b j + f * (s * (upd b i v) j - s * b j) + k))
      = upd (upd b i v) j (b j + s * k) := by
    intro v k; rw [hbj]; congr 1; rcases hs with rfl | rfl <;> simp <;> omega
  have self : ∀ v, upd (upd b i v) j (b j) = upd b i v := by
    intro v; rw [← hbj v, upd_self]
  constructor
  · rintro (⟨hx, _⟩ | ⟨c, hc, hzc, k, hk, rfl⟩)
    · exact Or.inl ((hseg x).1 hx)
    · obtain ⟨v, h1, h2, rfl⟩ := (hseg c).1 hc
      rw [img]
      by_cases hk0 : k = 0
      · subst hk0; left; exact ⟨v, h1, h2, by simp [self]⟩
      · right; exact ⟨v, h1, h2, hzc, k, by omega, by omega, rfl⟩
  · rintro (⟨v, h1, h2, rfl⟩ | ⟨v, h1, h2, hT, m, hm1, hm2, rfl⟩)
    · by_cases hz : Z (upd b i v)
      · exact Or.inr ⟨upd b i v, (hseg _).2 ⟨v, h1, h2, rfl⟩, hz, 0, by omega, by rw [img]; simp [self]⟩
      · exact Or.inl ⟨(hseg _).2 ⟨v, h1, h2, rfl⟩, hz⟩
    · exact Or.inr ⟨upd b i v, (hseg _).2 ⟨v, h1, h2, rfl⟩, hT, m, by omega, by rw [img]⟩

/-- **Фигуры за два растяжения.** Из одной клетки два растяжения (второе с П3) дают отрезок
или гребёнку. -/
theorem two_stretches (c : Pt n) (Z₁ : Obj n) (i₁ : Fin n) (s₁ : Int) (f₁ : Nat) (a₁ : Int)
    (hs₁ : Dir s₁) (hf₁ : 2 ≤ f₁) (ha₁ : Anchor (single c) Z₁ i₁ s₁ a₁)
    (Z₂ : Obj n) (i₂ : Fin n) (s₂ : Int) (f₂ : Nat) (a₂ : Int)
    (hs₂ : Dir s₂) (hf₂ : 2 ≤ f₂) (ha₂ : Anchor (stretch (single c) Z₁ i₁ s₁ f₁ a₁) Z₂ i₂ s₂ a₂)
    (hp₂ : P3 (stretch (single c) Z₁ i₁ s₁ f₁ a₁) Z₂ i₂ s₂ f₂ a₂) :
    IsSeg (stretch (stretch (single c) Z₁ i₁ s₁ f₁ a₁) Z₂ i₂ s₂ f₂ a₂) ∨
    IsComb (stretch (stretch (single c) Z₁ i₁ s₁ f₁ a₁) Z₂ i₂ s₂ f₂ a₂) := by
  have h1 := first_step c Z₁ i₁ s₁ hs₁ f₁ hf₁ a₁ ha₁
  obtain ⟨b, i, lo, hi, hlh, hseg⟩ := isSeg_of_segS hs₁ (by omega) h1
  -- ось первого шага совпадает с осью отрезка `i` (b = c)
  by_cases hax : i₂ = i
  · subst hax
    left
    have hS := segS_of_isSeg (s := s₂) hs₂ hlh hseg
    obtain ⟨hS2, hle⟩ := same_axis hs₂ hS Z₂ f₂ hf₂ a₂ ha₂ hp₂
    exact isSeg_of_segS hs₂ hle hS2
  · right
    exact other_axis hlh hseg Z₂ i₂ (fun h => hax h.symm) s₂ hs₂ f₂ hf₂ a₂ ha₂

end Setka.Core
