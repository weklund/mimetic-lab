module

public import Mathlib.Algebra.Order.Group.Abs
public import Mathlib.Algebra.Order.Ring.Int

@[expose] public section

namespace MimeticLab.ExclusionSets

/-! A fixed roster has people a, b, c. Each opportunity yields a subset.
Keep the five counts for the non-pair subsets, plus the number of pairs.
Every allocation of the latter among ab, ac and bc is permitted. -/

structure Seen where
  empty : ℕ
  a : ℕ
  b : ℕ
  c : ℕ
  allThree : ℕ
  pairs : ℕ

structure Split where
  ab : ℕ
  ac : ℕ
  bc : ℕ

def Fits (h : Seen) (x : Split) : Prop :=
  x.ab + x.ac + x.bc = h.pairs

def single (h : Seen) : ℤ := (h.a : ℤ) - h.b

def total (h : Seen) (x : Split) : ℤ :=
  ((h.a + x.ab + x.ac + h.allThree : ℕ) : ℤ) -
    ((h.b + x.ab + x.bc + h.allThree : ℕ) : ℤ)

def Attained (h : Seen) (z : ℤ) : Prop :=
  ∃ x, Fits h x ∧ total h x = z

variable (h : Seen)

/-- Neither joint inclusion nor joint absence contributes to the margin. -/
theorem decompose (x : Split) :
    total h x = single h + (x.ac : ℤ) - x.bc := by
  unfold total single
  omega

theorem bounds {x : Split} (hx : Fits h x) :
    single h - (h.pairs : ℤ) ≤ total h x ∧ total h x ≤ single h + h.pairs := by
  rw [decompose]
  unfold Fits at hx
  omega

/-- L984. Use ac or bc for the desired shift and put the remaining pairs in ab. -/
theorem attained_iff (z : ℤ) :
    Attained h z ↔ single h - (h.pairs : ℤ) ≤ z ∧ z ≤ single h + h.pairs := by
  constructor
  · rintro ⟨x, hx, rfl⟩
    exact bounds h hx
  · rintro ⟨lo, hi⟩
    by_cases pos : single h ≤ z
    · let k := (z - single h).toNat
      refine ⟨⟨h.pairs - k, k, 0⟩, ?_, ?_⟩
      · simp only [Fits, k]
        omega
      · rw [decompose]
        simp only [k]
        omega
    · let k := (single h - z).toNat
      refine ⟨⟨h.pairs - k, 0, k⟩, ?_, ?_⟩
      · simp only [Fits, k]
        omega
      · rw [decompose]
        simp only [k]
        omega

theorem endpoints :
    Attained h (single h - (h.pairs : ℤ)) ∧ Attained h (single h + h.pairs) := by
  rw [attained_iff, attained_iff]
  omega

/-- L985. Strict advantage on the retained singletons must exceed the pair count. -/
theorem positive_iff :
    (∀ x, Fits h x → 0 < total h x) ↔ (h.pairs : ℤ) < single h := by
  constructor
  · intro he
    obtain ⟨x, hx, eq⟩ := (endpoints h).1
    have := he x hx
    omega
  · intro hs x hx
    have := bounds h hx
    omega

theorem negative_iff :
    (∀ x, Fits h x → total h x < 0) ↔ single h < -(h.pairs : ℤ) := by
  constructor
  · intro he
    obtain ⟨x, hx, eq⟩ := (endpoints h).2
    have := he x hx
    omega
  · intro hs x hx
    have := bounds h hx
    omega

theorem tie_iff : Attained h 0 ↔ |single h| ≤ (h.pairs : ℤ) := by
  rw [attained_iff, abs_le]
  omega

end MimeticLab.ExclusionSets
