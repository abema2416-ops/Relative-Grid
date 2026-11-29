import Setka.Core
/-!
# Склейки поверх клеток: ℓ ≤ ℓ_cell + 2 (утверждение 42, верхняя часть)

Объект со склейками — пара (клетки, склейки). Шаги β₊(K) и β₋(K) меняют только склейки.
Главная лемма: из любого набора склеек на тех же клетках в любой другой допустимый набор
можно перейти не более чем за 2 шага β (сначала β₋ лишних, потом β₊ недостающих).
Отсюда: если цепочка строит клетки `O` (с какими-то склейками), то объект `(O, S)`
строится цепочкой длиннее не больше чем на 2.
-/
namespace Setka.Core

variable {n : Nat}

/-- Склейки как множество неупорядоченных пар: симметричное отношение. -/
abbrev Glue (n : Nat) := Pt n → Pt n → Prop

/-- Допустимые склейки: только между клетками объекта (соседство задаётся отношением `nb`). -/
def Admissible (nb : Pt n → Pt n → Prop) (O : Obj n) (S : Glue n) : Prop :=
  ∀ p q, S p q → O p ∧ O q ∧ nb p q ∧ S q p

/-- Шаг β₊(K): добавить непустой набор K допустимых несклеенных пар. -/
def BetaPlus (nb : Pt n → Pt n → Prop) (O : Obj n) (S S' : Glue n) : Prop :=
  ∃ K : Glue n, (∃ p q, K p q) ∧ (∀ p q, K p q → O p ∧ O q ∧ nb p q ∧ ¬ S p q ∧ K q p) ∧
    ∀ p q, S' p q ↔ S p q ∨ K p q

/-- Шаг β₋(K): убрать непустой набор K имеющихся склеек. -/
def BetaMinus (S S' : Glue n) : Prop :=
  ∃ K : Glue n, (∃ p q, K p q) ∧ (∀ p q, K p q → S p q ∧ K q p) ∧
    ∀ p q, S' p q ↔ S p q ∧ ¬ K p q

/-- Достижимость за не более чем `k` шагов β (клетки не меняются). -/
inductive BReach (nb : Pt n → Pt n → Prop) (O : Obj n) : Glue n → Glue n → Nat → Prop
  | refl (S : Glue n) (k : Nat) : BReach nb O S S k
  | plus {S S' S'' : Glue n} {k : Nat} : BetaPlus nb O S S' → BReach nb O S' S'' k →
      BReach nb O S S'' (k + 1)
  | minus {S S' S'' : Glue n} {k : Nat} : BetaMinus S S' → BReach nb O S' S'' k →
      BReach nb O S S'' (k + 1)

/-- Равные как отношения склейки совпадают. -/
theorem glue_ext {S T : Glue n} (h : ∀ p q, S p q ↔ T p q) : S = T :=
  funext fun p => funext fun q => propext (h p q)

/-- Запас по числу шагов не мешает. -/
theorem BReach.mono {nb : Pt n → Pt n → Prop} {O : Obj n} {S T : Glue n} {k m : Nat}
    (h : BReach nb O S T k) (hk : k ≤ m) : BReach nb O S T m := by
  induction h generalizing m with
  | refl S k => exact BReach.refl S m
  | plus hb _ ih =>
    obtain ⟨m', rfl⟩ : ∃ m', m = m' + 1 := ⟨m - 1, by omega⟩
    exact BReach.plus hb (ih (by omega))
  | minus hb _ ih =>
    obtain ⟨m', rfl⟩ : ∃ m', m = m' + 1 := ⟨m - 1, by omega⟩
    exact BReach.minus hb (ih (by omega))

/-- **Не более двух шагов β** переводят любые допустимые склейки на клетках `O`
в любые другие допустимые. -/
theorem beta_two (nb : Pt n → Pt n → Prop) (O : Obj n) (S₀ S : Glue n)
    (h₀ : Admissible nb O S₀) (h : Admissible nb O S) : BReach nb O S₀ S 2 := by
  classical
  -- промежуточное состояние: S₀ ∩ S
  let M : Glue n := fun p q => S₀ p q ∧ S p q
  -- шаг 2: из M в S добавлением S \ S₀ (если оно непусто)
  have toS : BReach nb O M S 1 := by
    by_cases hne : ∃ p q, S p q ∧ ¬ S₀ p q
    · refine BReach.plus (S' := S) ⟨fun p q => S p q ∧ ¬ S₀ p q, ?_, ?_, ?_⟩ (BReach.refl S 0)
      · obtain ⟨p, q, h1, h2⟩ := hne; exact ⟨p, q, h1, h2⟩
      · intro p q ⟨h1, h2⟩
        obtain ⟨hp, hq, hn, hs⟩ := h p q h1
        exact ⟨hp, hq, hn, fun hm => h2 hm.1, hs, fun h3 => h2 (h₀ q p h3).2.2.2⟩
      · intro p q; constructor
        · intro hs; by_cases h0 : S₀ p q
          · exact Or.inl ⟨h0, hs⟩
          · exact Or.inr ⟨hs, h0⟩
        · rintro (⟨_, hs⟩ | ⟨hs, _⟩) <;> exact hs
    · have : M = S := glue_ext fun p q => by
        constructor
        · exact fun hm => hm.2
        · intro hs; refine ⟨?_, hs⟩
          exact Classical.byContradiction fun h0 => hne ⟨p, q, hs, h0⟩
      rw [this]; exact BReach.refl S 1
  -- шаг 1: из S₀ в M удалением S₀ \ S (если оно непусто)
  by_cases hne : ∃ p q, S₀ p q ∧ ¬ S p q
  · refine BReach.minus (S' := M) ⟨fun p q => S₀ p q ∧ ¬ S p q, ?_, ?_, ?_⟩ toS
    · obtain ⟨p, q, h1, h2⟩ := hne; exact ⟨p, q, h1, h2⟩
    · intro p q ⟨h1, h2⟩
      exact ⟨h1, (h₀ p q h1).2.2.2, fun h3 => h2 (h q p h3).2.2.2⟩
    · intro p q; constructor
      · intro ⟨h0, hs⟩; exact ⟨h0, fun hk => hk.2 hs⟩
      · intro ⟨h0, hk⟩
        exact ⟨h0, Classical.byContradiction fun hs => hk ⟨h0, hs⟩⟩
  · have : S₀ = M := glue_ext fun p q => by
      constructor
      · intro h0; exact ⟨h0, Classical.byContradiction fun hs => hne ⟨p, q, h0, hs⟩⟩
      · exact fun hm => hm.1
    rw [this]
    exact toS.mono (by omega)

end Setka.Core
