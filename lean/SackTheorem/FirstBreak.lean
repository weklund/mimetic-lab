module

public import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
L321. Finite stopped experiments. While all twelve support one target,
the next pair is drawn independently from two fixed ballot laws. The
experiment either continues on two keep votes or pays once on the first
break. It makes no assumptions about ballots after the stopping time.
-/

@[expose] public section

namespace MimeticLab.FirstBreak

noncomputable section

inductive Vote where
  | keep | blank | flip

open Vote

/-- The three probabilities after averaging over the voter's fresh private sign. -/
structure Law where
  k : ℝ
  z : ℝ
  r : ℝ
  keep_nonneg : 0 ≤ k
  blank_nonneg : 0 ≤ z
  flip_nonneg : 0 ≤ r
  total : k + z + r = 1

def draw (P : Law) (f : Vote → ℝ) : ℝ :=
  P.k * f keep + P.z * f blank + P.r * f flip

abbrev Pay := Vote → Vote → ℝ

/-- Enumerate all nine paired votes. Only (keep,keep) can continue the spell. -/
def step (A B : Law) (pay : Pay) (continuation : ℝ) : ℝ :=
  draw A fun x => draw B fun y =>
    match x, y with
    | keep, keep => continuation
    | _, _ => pay x y

def nonePaid : Pay := fun _ _ => 0
def anyBreak : Pay := fun _ _ => 1
def onlyA : Pay
  | .blank, .keep | .flip, .keep => 1
  | _, _ => 0
def onlyB : Pay
  | .keep, .blank | .keep, .flip => 1
  | _, _ => 0
def joint : Pay
  | .keep, _ | _, .keep => 0
  | _, _ => 1
def flipA : Pay
  | .flip, .keep => 1
  | _, _ => 0
def flipB : Pay
  | .keep, .flip => 1
  | _, _ => 0

variable (A B : Law)

/-- Survival pays one only on reaching the end without a break. -/
def survive : ℕ → ℝ
  | 0 => 1
  | n + 1 => step A B nonePaid (survive n)

/-- Pay only on the first break, and only if that break is at tick n+1. -/
def firstAt (pay : Pay) : ℕ → ℝ
  | 0 => step A B pay 0
  | n + 1 => step A B nonePaid (firstAt pay n)

/-- Pay at the first break up to and including the given deadline. -/
def byTime (pay : Pay) : ℕ → ℝ
  | 0 => 0
  | n + 1 => step A B pay (byTime pay n)

/-- The time factor common to all break types, including at survival rate one. -/
def exposure : ℕ → ℝ
  | 0 => 0
  | n + 1 => 1 + A.k * B.k * exposure n

theorem blank_mass (P : Law) : P.z = 1 - P.k - P.r := by linarith [P.total]

theorem step_split (pay : Pay) (v : ℝ) :
    step A B pay v = step A B pay 0 + A.k * B.k * v := by
  simp [step, draw]
  ring

theorem continue_mass (v : ℝ) : step A B nonePaid v = A.k * B.k * v := by
  simp [step, draw, nonePaid, mul_assoc]

theorem survival (n : ℕ) : survive A B n = (A.k * B.k)^n := by
  induction n with
  | zero => simp [survive]
  | succ n ih => rw [survive, continue_mass, ih, pow_succ, mul_comm]

theorem timed (pay : Pay) (n : ℕ) :
    firstAt A B pay n = (A.k * B.k)^n * step A B pay 0 := by
  induction n with
  | zero => simp [firstAt]
  | succ n ih =>
    rw [firstAt, continue_mass, ih, pow_succ]
    ring

theorem cumulative (pay : Pay) (n : ℕ) :
    byTime A B pay n = exposure A B n * step A B pay 0 := by
  induction n with
  | zero => simp [byTime, exposure]
  | succ n ih =>
    rw [byTime, step_split, ih, exposure]
    ring

theorem break_mass : step A B anyBreak 0 = 1 - A.k * B.k := by
  simp [step, draw, anyBreak, blank_mass]
  ring

theorem first_break (n : ℕ) :
    firstAt A B anyBreak n = (A.k * B.k)^n * (1 - A.k * B.k) := by
  rw [timed, break_mass]

theorem total_mass (n : ℕ) : survive A B n + byTime A B anyBreak n = 1 := by
  induction n with
  | zero => simp [survive, byTime]
  | succ n ih =>
    rw [survive, continue_mass, byTime, step_split, break_mass]
    rw [← sub_eq_of_eq_add' ih.symm]
    ring

theorem first_types (n : ℕ) :
    firstAt A B onlyA n = (A.k * B.k)^n * ((1 - A.k) * B.k) ∧
    firstAt A B onlyB n = (A.k * B.k)^n * (A.k * (1 - B.k)) ∧
    firstAt A B joint n = (A.k * B.k)^n * ((1 - A.k) * (1 - B.k)) ∧
    firstAt A B flipA n = (A.k * B.k)^n * (A.r * B.k) ∧
    firstAt A B flipB n = (A.k * B.k)^n * (A.k * B.r) := by
  simp only [timed]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    congr 1 <;> simp [step, draw, onlyA, onlyB, joint, flipA, flipB, blank_mass] <;> ring

theorem partition (n : ℕ) :
    firstAt A B anyBreak n =
      firstAt A B onlyA n + firstAt A B onlyB n + firstAt A B joint n := by
  obtain ⟨ha, hb, hj, _, _⟩ := first_types A B n
  rw [first_break, ha, hb, hj]
  ring

/-- The common time factor cancels only for a positive conditioning mass. -/
theorem share (left right : Pay) (n : ℕ)
    (positive : 0 < byTime A B left n + byTime A B right n) :
    byTime A B right n / (byTime A B left n + byTime A B right n) =
    step A B right 0 / (step A B left 0 + step A B right 0) := by
  rw [cumulative, cumulative, ← mul_add] at positive
  have h := (mul_ne_zero_iff.mp positive.ne').1
  rw [cumulative, cumulative, ← mul_add, mul_div_mul_left _ _ h]

theorem departure_share (n : ℕ)
    (positive : 0 < byTime A B onlyA n + byTime A B onlyB n) :
    byTime A B onlyB n / (byTime A B onlyA n + byTime A B onlyB n) =
      A.k * (1 - B.k) / ((1 - A.k) * B.k + A.k * (1 - B.k)) := by
  rw [share A B onlyA onlyB n positive]
  have ha : step A B onlyA 0 = (1 - A.k) * B.k := by
    simp [step, draw, onlyA, blank_mass]
    ring
  have hb : step A B onlyB 0 = A.k * (1 - B.k) := by
    simp [step, draw, onlyB, blank_mass]
  rw [ha, hb]

theorem reversal_share (n : ℕ)
    (positive : 0 < byTime A B flipA n + byTime A B flipB n) :
    byTime A B flipB n / (byTime A B flipA n + byTime A B flipB n) =
      A.k * B.r / (A.r * B.k + A.k * B.r) := by
  rw [share A B flipA flipB n positive]
  simp [step, draw, flipA, flipB]

end
end MimeticLab.FirstBreak
