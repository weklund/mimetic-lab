module

public import Mathlib.Basic.Real.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring
public import Mathlib.Algebra.BigOperators.Group.Finset.Basic
public import Mathlib.Data.Fintype.BigOperators

@[expose] public section

noncomputable section
namespace MimeticLab.RepeatedEvidence

/-! I6. A record is latent after the channel acts. The public pair stays visible.
All expressions are finite masses. Linearity holds even without normalization. -/

variable {A B C : Type} [Fintype A] {n : ℕ}

/-- A kernel on the *whole* transcript can use the public observation.
It has no further access to the original cue. -/
def observe (p : A → B → ℝ) (K : A → B → (Fin n → C) → ℝ)
    (b : B) (z : Fin n → C) : ℝ :=
  ∑ a, p a b * K a b z

/-- L730. The same postprocessing preserves equality for every finite n,
including zero. No independence between the transcript entries is needed. -/
theorem common_channel {p q : A → B → ℝ} (h : ∀ a b, p a b = q a b)
    (K : A → B → (Fin n → C) → ℝ) : observe p K = observe q K := by
  rw [show p = q from funext (fun a => funext (h a))]

def flip (e : ℝ) (a b : Bool) : ℝ := if a = b then 1-e else e

/-- True is S, false is GS. In C the display d and cue x are independent
fair bits. GS copies with probability 16/35, else follows x with 2/3. -/
def align (s x d : Bool) : ℝ :=
  if s then (if x = d then 6/7 else 3/5)
  else 16/35 + 19/35 * (if x = d then 2/3 else 1/3)

def record (s : Bool) (h : ℝ) (r : Bool) (dy : Bool × Bool) : ℝ :=
  ∑ x : Bool, (1/4 : ℝ) * flip h x r *
    (if dy.2 = dy.1 then align s x dy.1 else 1 - align s x dy.1)

theorem witness (r : Bool) (dy : Bool × Bool) :
    record true (4/27) r dy = record false 0 r dy := by
  obtain ⟨d, y⟩ := dy
  cases r <;> cases d <;> cases y <;>
    norm_num [record, Fintype.sum_bool, flip, align]

/-- The I5 coincidence persists even for channels which use earlier answers. -/
theorem all_lengths (K : Bool → Bool × Bool → (Fin n → C) → ℝ) :
    observe (record true (4/27)) K = observe (record false 0) K :=
  common_channel witness K

/-- Two conditionally independent readings of one record. -/
def two (s : Bool) (h e : ℝ) (z w d y : Bool) : ℝ :=
  ∑ r : Bool, record s h r (d,y) * (flip e r z * flip e r w)

abbrev PairLaw := Bool → Bool → Bool → Bool → ℝ

def disagree (p : PairLaw) : ℝ :=
  ∑ d : Bool, ∑ y : Bool, (p true false d y + p false true d y)

/-- At D = true, difference in alignment conditional on Z confirming vs
conflicting. Each conditioning cell has probability 1/4. -/
def contrast (p : PairLaw) : ℝ :=
  4 * ((p true true true true + p true false true true) -
       (p false true true true + p false false true true))

theorem disagreement (s : Bool) (h e : ℝ) :
    disagree (two s h e) = 2*e*(1-e) := by
  cases s <;> norm_num [disagree, two, record, flip, align, Fintype.sum_bool] <;> ring

theorem identifies_rate {e f : ℝ} (he : e < 1/2) (hf : f < 1/2)
    (heq : 2*e*(1-e) = 2*f*(1-f)) : e = f := by
  have hz : (e-f)*(1-e-f) = 0 := by linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right (by linarith))

theorem conditioning_mass (s : Bool) (h e : ℝ) (z : Bool) :
    (∑ w : Bool, ∑ y : Bool, two s h e z w true y) = 1/4 := by
  cases z <;> norm_num [two, record, flip, Fintype.sum_bool] <;> ring

theorem attenuation (s : Bool) (h e : ℝ) :
    contrast (two s h e) = (if s then 27/105 else 19/105) * (1-2*h) * (1-2*e) := by
  cases s <;> norm_num [contrast, two, record, flip, align, Fintype.sum_bool] <;> ring

/-- L731. Even allowing *different* downstream rates, the complete pair
laws first intersect at a common upper bound of 4/27 on the shared error. -/
theorem sharp_boundary (b : ℝ) :
    (∃ h g e f : ℝ, 0 ≤ h ∧ h ≤ b ∧ 0 ≤ g ∧ g ≤ b ∧
      0 ≤ e ∧ e < 1/2 ∧ 0 ≤ f ∧ f < 1/2 ∧ two true h e = two false g f) ↔
    4/27 ≤ b := by
  constructor
  · rintro ⟨h, g, e, f, _, hb, hg, _, _, he, _, hf, eq⟩
    have rates := congrArg disagree eq
    rw [disagreement, disagreement] at rates
    obtain rfl := identifies_rate he hf rates
    have co := congrArg contrast eq
    rw [attenuation, attenuation] at co
    have hco := mul_right_cancel₀ (show (1 : ℝ) - 2*e ≠ 0 by linarith) co
    norm_num at hco
    linarith
  · intro hb
    refine ⟨4/27, 0, 0, 0, by norm_num, hb, le_rfl, by linarith,
      le_rfl, by norm_num, le_rfl, by norm_num, ?_⟩
    funext z w d y
    simp only [two, witness]

/-- L732. A separate measurement reads X itself, bypassing R. Its marginal
already distinguishes the rules, so any joint law retaining it does too. -/
theorem direct_separation {a : ℝ} (ha : a < 1/2) : record true a ≠ record false a := by
  intro eq
  have cell := congrFun (congrFun eq true) (true, true)
  norm_num [record, flip, align, Fintype.sum_bool] at cell
  linarith

end MimeticLab.RepeatedEvidence
