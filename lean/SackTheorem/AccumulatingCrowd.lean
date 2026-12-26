module

public import Mathlib.Basic.Real.Basic
public import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.Linarith

/-!
C3d, L130. A position is replaced on each visit. Either target can be
oriented as +1. The scheduled actor excludes their own position. The
decision is deterministic even at a tie, where the actor abstains.
-/

@[expose] public section

namespace MimeticLab.AccumulatingCrowd

variable {V : Type} [Fintype V] [DecidableEq V]

def Legal (s : V → ℤ) : Prop := ∀ j, -1 ≤ s j ∧ s j ≤ 1

def lead (s : V → ℤ) : ℤ := ∑ j, s j

noncomputable def choose (z : ℝ) : ℤ := if 0 < z then 1 else if z < 0 then -1 else 0

noncomputable def step (f : ℤ → ℝ) (s : V → ℤ) (i : V) (x : ℝ) (j : V) : ℤ :=
  if j = i then choose (x + f (lead s - s i)) else s j

/-- The public lead changes by the difference between new and old positions. -/
theorem replace_position (f : ℤ → ℝ) (s : V → ℤ) (i : V) (x : ℝ) :
    lead (step f s i x) = lead s - s i + choose (x + f (lead s - s i)) := by
  have other : ∑ j ∈ Finset.univ.erase i, step f s i x j =
      ∑ j ∈ Finset.univ.erase i, s j := by
    apply Finset.sum_congr rfl
    intro j hj
    simp [step, (Finset.mem_erase.mp hj).1]
  have a := Finset.sum_erase_add _ (step f s i x) (Finset.mem_univ i)
  have b := Finset.sum_erase_add _ s (Finset.mem_univ i)
  rw [other, show step f s i x i = _ from ite_eq_left rfl] at a
  unfold lead at *
  omega

variable {f : ℤ → ℝ} {k : ℤ}

/-- A strict pressure bound beats even the most adverse allowed private input. -/
structure Dominates (f : ℤ → ℝ) (k : ℤ) : Prop where
  positive : 0 < k
  strong : ∀ d, k ≤ d → 1 < f d

theorem forced (law : Dominates f k) {s : V → ℤ} (legal : Legal s)
    (enough : k + 1 ≤ lead s) (i : V) {x : ℝ} (signal : -1 ≤ x ∧ x ≤ 1) :
    step f s i x i = 1 ∧ lead s ≤ lead (step f s i x) ∧ Legal (step f s i x) := by
  have cap := (legal i).2
  have pressure := law.strong (lead s - s i) (by omega)
  have yes : choose (x + f (lead s - s i)) = 1 := by
    have pos : 0 < x + f (lead s - s i) := by linarith [signal.1]
    simp [choose, pos]
  refine ⟨by simp [step, yes], ?_, ?_⟩
  · rw [replace_position, yes]
    omega
  · intro j
    by_cases h : j = i
    · subst j
      simp [step, yes]
    · simpa [step, h] using legal j

/-- State after t updates. The first visit uses schedule index zero. -/
noncomputable def run (f : ℤ → ℝ) (s : V → ℤ) (actor : ℕ → V) (input : ℕ → ℝ) : ℕ → V → ℤ
  | 0 => s
  | t + 1 => step f (run f s actor input t) (actor t) (input t)

variable {s : V → ℤ} {actor : ℕ → V} {input : ℕ → ℝ}

theorem self_sustaining (law : Dominates f k) (legal : Legal s)
    (enough : k + 1 ≤ lead s) (bounds : ∀ t, -1 ≤ input t ∧ input t ≤ 1)
    (actor : ℕ → V) (t : ℕ) :
    let r := run f s actor input
    Legal (r t) ∧ k + 1 ≤ lead (r t) ∧
    (∀ i, s i = 1 ∨ (∃ u < t, actor u = i) → r t i = 1) ∧
    r (t+1) (actor t) = 1 ∧ lead (r t) ≤ lead (r (t+1)) := by
  let r := run f s actor input
  have inv (n : ℕ) : Legal (r n) ∧ k + 1 ≤ lead (r n) ∧
      ∀ i, s i = 1 ∨ (∃ u < n, actor u = i) → r n i = 1 := by
    induction n with
    | zero =>
      refine ⟨legal, enough, ?_⟩
      simp [r, run]
    | succ n ih =>
      obtain ⟨yes, grows, ok⟩ := forced law ih.1 ih.2.1 (actor n) (bounds n)
      refine ⟨ok, le_trans ih.2.1 grows, ?_⟩
      intro i hi
      by_cases h : i = actor n
      · subst i
        exact yes
      · have prev : r n i = 1 := by
          apply ih.2.2
          rcases hi with init | ⟨u, lt, eq⟩
          · exact Or.inl init
          · have ne : u ≠ n := fun e => h (eq.symm.trans (congrArg actor e))
            exact Or.inr ⟨u, by omega, eq⟩
        change step f (r n) (actor n) (input n) i = 1
        simp [step, h, prev]
  obtain ⟨ok, lower, retained⟩ := inv t
  obtain ⟨yes, grows, _⟩ := forced law ok lower (actor t) (bounds t)
  exact ⟨ok, lower, retained, yes, grows⟩

/-- Coverage once suffices for every future time, regardless of visit order. -/
theorem unanimity_after_cover (law : Dominates f k) (legal : Legal s)
    (enough : k + 1 ≤ lead s) (bounds : ∀ t, -1 ≤ input t ∧ input t ≤ 1)
    {n : ℕ} (cover : ∀ i, ∃ u < n, actor u = i) :
    ∀ t ≥ n, ∀ i, run f s actor input t i = 1 := by
  intro t ht i
  obtain ⟨u, hu, eq⟩ := cover i
  exact (self_sustaining law legal enough bounds actor t).2.2.1 i
    (Or.inr ⟨u, lt_of_lt_of_le hu ht, eq⟩)

/-- At one less, a supporter can see too little pressure. Equality gives a tie. -/
theorem boundary (atK : lead s = k) {i : V} (support : s i = 1)
    (weak : f (k - 1) ≤ 1) :
    step f s i (-1) i ≤ 0 ∧ lead (step f s i (-1)) < k := by
  have nonpos : ¬ 0 < -1 + f (k - 1) := by linarith
  have changes : choose (-1 + f (k - 1)) ≤ 0 := by
    rw [choose, ite_eq_right nonpos]
    split <;> norm_num
  constructor
  · simpa [step, atK, support] using changes
  · rw [replace_position, atK, support]
    omega

end MimeticLab.AccumulatingCrowd
