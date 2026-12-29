module

public import SackTheorem.Separation
public import Mathlib.Analysis.LocallyConvex.Separation
public import Mathlib.Analysis.Convex.Topology
public import Mathlib.Analysis.Convex.Combination
public import Mathlib.Data.Finset.Powerset
public import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

@[expose] public section
noncomputable section
namespace MimeticLab.ChoiceTest

open Finset
open MimeticLab.Separation (law probability)

variable {P : Type*} [Fintype P]

/-! The observation is one person. A score assigns a real number to each
possible observation. In Higher the score is fixed before either law is known. -/

abbrev Vector (P : Type*) := P → ℝ
abbrev Laws (P : Type*) := Set (Vector P)

def Higher (A B : Laws P) (f : Vector P → ℝ) : Prop :=
  ∀ p ∈ A, ∀ q ∈ B, f q < f p

def mean (w p : Vector P) : ℝ := ∑ i, p i * w i

def Detect (A B : Laws P) : Prop := ∃ w, Higher A B (mean w)

def Person (A B : Laws P) : Prop :=
  ∃ i, Higher A B (fun p => p i) ∨ Higher B A (fun p => p i)

def mass (g : Finset P) (p : Vector P) : ℝ := ∑ i ∈ g, p i

def Group (A B : Laws P) : Prop :=
  ∃ g, Higher A B (mass g) ∨ Higher B A (mass g)

variable {A B : Laws P}

omit [Fintype P] in
theorem person_group (h : Person A B) : Group A B := by
  obtain ⟨i, hi⟩ := h
  refine ⟨{i}, ?_⟩
  simpa [Higher, mass] using hi

def flag [DecidableEq P] (g : Finset P) (i : P) : ℝ := if i ∈ g then 1 else 0

theorem indicator [DecidableEq P] (g : Finset P) : mean (flag g) = mass g := by
  funext p
  simp [mean, flag, mul_ite, sum_ite_mem, mass]

theorem group_iff [DecidableEq P] (g : Finset P) :
    Higher A B (mass g) ↔ Higher A B (mean (flag g)) := by rw [indicator]

theorem reverse {w : Vector P} (h : Higher B A (mean w)) : Higher A B (mean (-w)) := by
  intro p hp q hq
  simpa [mean] using neg_lt_neg (h q hq p hp)

theorem group_score (h : Group A B) : Detect A B := by
  classical
  obtain ⟨g, h | h⟩ := h
  · exact ⟨flag g, (group_iff g).mp h⟩
  · exact ⟨-flag g, reverse ((group_iff g).mp h)⟩

/-! Strictness examples. The four names are 0, 1, 2, 3. All vectors
come directly from the uniform-support rule in M6m. -/

def west : Laws (Fin 4) := {law {0}, law {1}}
def east : Laws (Fin 4) := {law {2}, law {3}}

theorem group_only : Higher west east (mass {0, 1}) ∧ ¬ Person west east := by
  constructor
  · norm_num [Higher, west, east, mass, law]
  · rintro ⟨i, h⟩
    fin_cases i <;> norm_num [Higher, west, east, law] at h

def high : Laws (Fin 4) := {law {2}, law {1, 3}}
def low : Laws (Fin 4) := {law {1}, law {0, 2}}

theorem score_only :
    Higher high low (mean ![0, 1, 2, 3]) ∧ ¬ Group high low := by
  constructor
  · norm_num [Higher, high, low, mean, Fin.sum_univ_four, law]
  · rintro ⟨g, h⟩
    rw [group_iff, group_iff] at h
    simp only [Higher, high, low, mean, Fin.sum_univ_four] at h
    norm_num [law, flag] at h
    split_ifs at h <;> norm_num at h

/-! Arbitrary mixtures. Lift each strict comparison through the two convex
hulls, then turn a separating functional back into per-person scores. -/

theorem linear_mean (w : Vector P) : IsLinearMap ℝ (mean w) := by
  constructor
  · intro x y
    simp [mean, add_mul, sum_add_distrib]
  · intro a x
    simp [mean, Finset.mul_sum, mul_assoc]

theorem mixtures {w : Vector P} (h : Higher A B (mean w)) :
    Higher (convexHull ℝ A) (convexHull ℝ B) (mean w) := by
  intro p hp q hq
  have aux (y : Vector P) (hy : y ∈ B) : mean w y < mean w p := by
    exact convexHull_min (fun x hx => h x hx y hy)
      (convex_halfSpace_gt (linear_mean w) (mean w y)) hp
  exact convexHull_min (fun y hy => aux y hy)
    (convex_halfSpace_lt (linear_mean w) (mean w p)) hq

theorem weights (f : StrongDual ℝ (Vector P)) : ∃ w, mean w = ⇑f := by
  classical
  let e := fun i j : P => if j = i then (1 : ℝ) else 0
  refine ⟨fun i => f (e i), ?_⟩
  funext p
  have rep : ∑ i, p i • e i = p := by
    ext j
    simp [e, Finset.sum_apply, mul_ite]
  calc
    mean (fun i => f (e i)) p = f (∑ i, p i • e i) := by
      simp [mean, map_sum]
    _ = f p := by rw [rep]

/-- L970. The theorem also holds for arbitrary finite sets of real vectors. -/
theorem score_iff (ha : A.Finite) (hb : B.Finite) :
    Detect A B ↔ Disjoint (convexHull ℝ A) (convexHull ℝ B) := by
  constructor
  · rintro ⟨w, hw⟩
    exact Set.disjoint_left.mpr fun {p} hp hq => (lt_irrefl _ (mixtures hw p hp p hq))
  · intro h
    obtain ⟨f, u, v, hu, huv, hv⟩ := geometric_hahn_banach_compact_closed
      (convex_convexHull ℝ B) (hb.isCompact_convexHull ℝ)
      (convex_convexHull ℝ A) (ha.isCompact_convexHull ℝ).isClosed h.symm
    obtain ⟨w, hw⟩ := weights f
    refine ⟨w, ?_⟩
    rw [hw]
    intro p hp q hq
    exact (hu q (subset_convexHull ℝ B hq)).trans
      (huv.trans (hv p (subset_convexHull ℝ A hp)))

theorem indistinguishable (ha : A.Finite) (hb : B.Finite) :
    ¬ Detect A B ↔ ∃ p, p ∈ convexHull ℝ A ∧ p ∈ convexHull ℝ B := by
  rw [score_iff ha hb, Set.not_disjoint_iff]

/-! The checks are chosen together, before their outcomes. Each attainable
answer pattern has its own permissible score. Both rules allow the same records. -/

section Plans

variable {X I : Type*} (D : Set X) (a b : X → Vector P) (read : I → X → Bool)

def cell (J : Finset I) (x : X) : Set X :=
  {y ∈ D | ∀ i ∈ J, read i y = read i x}

def Works (J : Finset I) : Prop :=
  ∀ x ∈ D, Detect (a '' cell D read J x) (b '' cell D read J x)

def Ambiguous (U : Set X) : Prop :=
  ∃ p, p ∈ convexHull ℝ (a '' U) ∧ p ∈ convexHull ℝ (b '' U)

def Splits (J : Finset I) (U : Set X) : Prop :=
  ∃ i ∈ J, ∃ x ∈ U, ∃ y ∈ U, read i x ≠ read i y

def Covers (J : Finset I) : Prop :=
  ∀ U ⊆ D, U.Nonempty → Ambiguous a b U → Splits read J U

theorem plan_iff (hd : D.Finite) (J : Finset I) :
    Works D a b read J ↔ Covers D a b read J := by
  constructor
  · intro ok U sub ne amb
    obtain ⟨x, hx⟩ := ne
    by_contra fail
    have inc : U ⊆ cell D read J x := by
      intro y hy
      exact ⟨sub hy, fun i hi => by
        by_contra bad
        exact fail ⟨i, hi, y, hy, x, hx, bad⟩⟩
    obtain ⟨w, hw⟩ := ok x (sub hx)
    apply (indistinguishable ((hd.subset sub).image a) ((hd.subset sub).image b)).mpr amb
    exact ⟨w, fun u hu v hv => hw u (Set.image_mono inc hu) v (Set.image_mono inc hv)⟩
  · intro cover x hx
    have sub : cell D read J x ⊆ D := fun _ h => h.1
    by_contra fail
    have amb := (indistinguishable ((hd.subset sub).image a)
      ((hd.subset sub).image b)).mp fail
    obtain ⟨i, hi, y, hy, z, hz, e⟩ :=
      cover _ sub ⟨x, hx, fun _ _ => rfl⟩ amb
    exact e ((hy.2 i hi).trans (hz.2 i hi).symm)

def Feasible (ok : Finset I → Prop) (budget : ℕ) : Prop :=
  ∃ J, J.card ≤ budget ∧ ok J

/-- Equality of all feasible budgets also covers infeasibility at every budget. -/
theorem budget_iff (hd : D.Finite) (m : ℕ) :
    Feasible (Works D a b read) m ↔ Feasible (Covers D a b read) m := by
  simp only [Feasible, plan_iff D a b read hd]

def Minimum (ok : Finset I → Prop) (m : ℕ) : Prop :=
  Feasible ok m ∧ ∀ k < m, ¬ Feasible ok k

theorem minimum_iff (hd : D.Finite) (m : ℕ) :
    Minimum (Works D a b read) m ↔ Minimum (Covers D a b read) m := by
  simp only [Minimum, budget_iff D a b read hd]

end Plans

/-! The hidden record is a k-subset. A check reveals one membership bit.
Uniform choice is a mixture over all k-subsets by equal inclusion counts. -/

section Quota

variable [DecidableEq P] [Nonempty P] {k : ℕ}

def records (P : Type*) (k : ℕ) : Set (Finset P) := {s | s.card = k}

def uniform (_s : Finset P) : Vector P := law ∅

def checkBit (i : P) (s : Finset P) : Bool := decide (i ∈ s)

omit [Nonempty P] in
theorem coordinate_total (hk : 0 < k) (i : P) :
    ∑ s ∈ (univ : Finset P).powersetCard k, law s i =
      (Nat.choose (Fintype.card P - 1) (k - 1) : ℝ) * (1 / (k : ℝ)) := by
  have c := card_filter_powersetCard_subset ({i} : Finset P) univ k
    (subset_univ _) (by rw [card_singleton]; omega)
  calc
    _ = ∑ s ∈ (univ : Finset P).powersetCard k,
        if ({i} : Finset P) ⊆ s then (1 : ℝ) / k else 0 := by
      apply sum_congr rfl
      intro s hs
      have hc := (mem_powersetCard.mp hs).2
      have ne : s ≠ ∅ := nonempty_iff_ne_empty.mp (card_pos.mp (by omega))
      simp [law, ne, hc]
    _ = _ := by
      rw [← sum_filter, sum_const, c]
      simp [nsmul_eq_mul]

theorem quota_mixture (hk : 0 < k) (hn : k < Fintype.card P) :
    law (∅ : Finset P) ∈ convexHull ℝ (law '' records P k) := by
  let T := (univ : Finset P).powersetCard k
  obtain ⟨s, _, hs⟩ := exists_subset_card_eq
    (show k ≤ (univ : Finset P).card by simpa using hn.le)
  have hsT : s ∈ T := mem_powersetCard.mpr ⟨subset_univ _, hs⟩
  have ht : (0 : ℝ) < T.card := by exact_mod_cast (card_pos.mpr ⟨s, hsT⟩)
  let w := fun _ : Finset P => (T.card : ℝ)⁻¹
  let avg : Vector P := ∑ t ∈ T, w t • law t
  have hw : ∑ t ∈ T, w t = 1 := by simp [w, sum_const, nsmul_eq_mul, ht.ne']
  have mem : avg ∈ convexHull ℝ (law '' records P k) := by
    refine (convex_convexHull ℝ _).sum_mem (t := T) (w := w) (z := law)
      (fun t _ => by unfold w; positivity) hw ?_
    intro t h
    exact subset_convexHull ℝ _ ⟨t, (mem_powersetCard.mp h).2, rfl⟩
  have total : ∑ i, avg i = 1 := by
    simp only [avg, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
    rw [sum_comm]
    simp_rw [← Finset.mul_sum, (probability _).2, mul_one]
    exact hw
  have same (i j : P) : avg i = avg j := by
    simp only [avg, w, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, ← Finset.mul_sum]
    rw [show ∑ s ∈ T, law s i = ∑ s ∈ T, law s j from
      (coordinate_total hk i).trans (coordinate_total hk j).symm]
  have eq : avg = law ∅ := by
    funext i
    have he : (Fintype.card P : ℝ) * avg i = 1 := by
      simpa [sum_const, nsmul_eq_mul] using
        (show ∑ _j : P, avg i = 1 from
          (sum_congr rfl (fun j _ => same i j)).trans total)
    have hpos : (0 : ℝ) < Fintype.card P := by exact_mod_cast Fintype.card_pos
    simp only [law, ↓reduceIte]
    exact (eq_div_iff hpos.ne').mpr ((mul_comm _ _).trans he)
  rwa [eq] at mem

def quotaWorks (P : Type*) [Fintype P] [DecidableEq P] (k : ℕ) :=
  Works (records P k) law uniform checkBit

theorem zero_fails (hk : 0 < k) (hn : k < Fintype.card P) :
    ¬ quotaWorks P k ∅ := by
  obtain ⟨s, _, hs⟩ := exists_subset_card_eq
    (show k ≤ (univ : Finset P).card by simpa using hn.le)
  intro ok
  have h := ok s hs
  have e : cell (records P k) checkBit ∅ s = records P k := by
    ext t
    simp [cell]
  rw [e] at h
  obtain ⟨w, hw⟩ := h
  have hu : law (∅ : Finset P) ∈ convexHull ℝ (uniform '' records P k) :=
    subset_convexHull ℝ _ ⟨s, hs, rfl⟩
  exact (lt_irrefl _ (mixtures hw _ (quota_mixture hk hn) _ hu))

omit [Nonempty P] in
theorem one_works (hk : 0 < k) (hn : k < Fintype.card P) (i : P) :
    quotaWorks P k {i} := by
  intro s _
  apply group_score
  apply person_group
  refine ⟨i, ?_⟩
  have pos : (0 : ℝ) < k := by exact_mod_cast hk
  have lt : (k : ℝ) < Fintype.card P := by exact_mod_cast hn
  by_cases hi : i ∈ s
  · left
    rintro _ ⟨t, ht, rfl⟩ _ ⟨u, _, rfl⟩
    have jt : i ∈ t := by simpa [checkBit, hi] using ht.2 i (by simp)
    have hc : t.card = k := ht.1
    have ne : t ≠ ∅ := nonempty_iff_ne_empty.mp ⟨i, jt⟩
    simpa [uniform, law, jt, ne, hc] using one_div_lt_one_div_of_lt pos lt
  · right
    rintro _ ⟨u, _, rfl⟩ _ ⟨t, ht, rfl⟩
    have jt : i ∉ t := by simpa [checkBit, hi] using ht.2 i (by simp)
    have hc : t.card = k := ht.1
    have ne : t ≠ ∅ := nonempty_iff_ne_empty.mp (card_pos.mp (by omega))
    simpa [uniform, law, jt, ne] using one_div_pos.mpr (pos.trans lt)

theorem quota_minimum (hk : 0 < k) (hn : k < Fintype.card P) :
    Minimum (quotaWorks P k) 1 := by
  obtain ⟨i⟩ := ‹Nonempty P›
  refine ⟨⟨{i}, by simp, one_works hk hn i⟩, ?_⟩
  rintro m hm ⟨J, hJ, h⟩
  have e : J = ∅ := card_eq_zero.mp (by omega)
  exact zero_fails hk hn (e ▸ h)

end Quota

end MimeticLab.ChoiceTest
