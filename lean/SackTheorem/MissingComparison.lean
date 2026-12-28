module

public import Mathlib.Algebra.Order.Archimedean.Real.Basic
public import Mathlib.Data.Fintype.BigOperators
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

@[expose] public section

noncomputable section
namespace MimeticLab.MissingComparison

/-! M6h. The selected person is included among the r known markers.
The hidden size d and marked count x can vary together across events.
The weights stay fixed. No probability law on completions is needed. -/

structure Event where
  y : ℕ
  r : ℕ
  k : ℕ
  a : ℕ
  positive : 0 < r
  bit : y ≤ 1
  included : y ≤ k
  others : k - y ≤ r - 1

lemma Event.le (e : Event) : e.k ≤ e.r := by
  have := e.positive
  have := e.bit
  have := e.others
  omega

def score (e : Event) (d x : ℕ) : ℝ :=
  e.y - ((e.k : ℝ) + x) / ((e.r : ℝ) + d)

private lemma local_bounds (e : Event) {d x m : ℕ} (hd : d ≤ m) (hx : x ≤ d) :
    score e m m ≤ score e d x ∧ score e d x ≤ score e m 0 := by
  have hr : 0 < (e.r : ℝ) := by exact_mod_cast e.positive
  have hk : (e.k : ℝ) ≤ e.r := by exact_mod_cast e.le
  have hm : (d : ℝ) ≤ m := by exact_mod_cast hd
  have hxd : (x : ℝ) ≤ d := by exact_mod_cast hx
  simp only [score, Nat.cast_zero, add_zero, sub_le_sub_iff_left]
  constructor
  · rw [div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith only [mul_nonneg (sub_nonneg.mpr hm) (sub_nonneg.mpr hk),
      mul_nonneg (sub_nonneg.mpr hxd) (show 0 ≤ (e.r : ℝ) + m by positivity)]
  · rw [div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith only [mul_nonneg (Nat.cast_nonneg (α := ℝ) e.k) (sub_nonneg.mpr hm),
      mul_nonneg (Nat.cast_nonneg (α := ℝ) x) (show 0 ≤ (e.r : ℝ) + m by positivity)]

variable {ι : Type*} [Fintype ι] (E : ι → Event) (w : ι → ℝ) (M : ι → ℕ)

def total (d x : ι → ℕ) : ℝ := ∑ i, w i * score (E i) (d i) (x i)
def lower : ℝ := total E w M M
def upper : ℝ := total E w M 0

def Feasible (z : ℝ) : Prop :=
  ∃ d x : ι → ℕ, (∀ i, (E i).a ≤ d i ∧ d i ≤ M i ∧ x i ≤ d i) ∧ total E w d x = z

/-- L909. Finite sharp bounds, including unknown but capped group sizes. -/
theorem sharp (hw : ∀ i, 0 ≤ w i) (ha : ∀ i, (E i).a ≤ M i) :
    (∀ z, Feasible E w M z → lower E w M ≤ z ∧ z ≤ upper E w M) ∧
    Feasible E w M (lower E w M) ∧ Feasible E w M (upper E w M) := by
  refine ⟨?_, ⟨M, M, fun i => ⟨ha i, le_rfl, le_rfl⟩, rfl⟩,
    ⟨M, 0, fun i => ⟨ha i, le_rfl, Nat.zero_le _⟩, rfl⟩⟩
  rintro _ ⟨d, x, h, rfl⟩
  have b := fun i => local_bounds (E i) (h i).2.1 (h i).2.2
  exact ⟨Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (b i).1 (hw i),
    Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (b i).2 (hw i)⟩

/-- Weighted fraction of a completion counted by c. -/
def gap (d c : ι → ℕ) : ℝ := ∑ i, w i * ((c i : ℝ) / ((E i).r + (d i : ℝ)))

private lemma gap_facts (hw : ∀ i, 0 ≤ w i) (d c : ι → ℕ) :
    0 ≤ gap E w d c ∧ (gap E w d c = 0 ↔ ∀ i, 0 < w i → c i = 0) := by
  have hn (i : ι) (_ : i ∈ Finset.univ) :
      0 ≤ w i * ((c i : ℝ) / ((E i).r + (d i : ℝ))) :=
    mul_nonneg (hw i) (by positivity)
  unfold gap
  refine ⟨Finset.sum_nonneg hn, ?_⟩
  rw [Finset.sum_eq_zero_iff_of_nonneg hn]
  constructor
  · intro h i hi
    have hr : (0 : ℝ) < (E i).r := by exact_mod_cast (E i).positive
    by_contra hc
    have hp : 0 < (c i : ℝ) := by exact_mod_cast Nat.pos_of_ne_zero hc
    exact (ne_of_gt (by positivity)) (h i (Finset.mem_univ _))
  · intro h i _
    rcases (hw i).eq_or_lt with hi | hi
    · rw [← hi, zero_mul]
    · simp [h i hi]

/-- L910. The width depends only on coverage. -/
theorem width (hw : ∀ i, 0 ≤ w i) :
    upper E w M - lower E w M = gap E w M M ∧
    (upper E w M = lower E w M ↔ ∀ i, 0 < w i → M i = 0) := by
  have h : upper E w M - lower E w M = gap E w M M := by
    unfold upper lower total gap
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [score, Pi.zero_apply, Nat.cast_zero]
    ring
  exact ⟨h, by rw [← sub_eq_zero, h, (gap_facts E w hw M M).2]⟩

/-- L911. A sign change need not imply an attainable zero. -/
theorem signs (hw : ∀ i, 0 ≤ w i) (ha : ∀ i, (E i).a ≤ M i) :
    ((∀ z, Feasible E w M z → 0 < z) ↔ 0 < lower E w M) ∧
    ((∀ z, Feasible E w M z → z < 0) ↔ upper E w M < 0) ∧
    (((∃ z, Feasible E w M z ∧ z < 0) ∧ (∃ z, Feasible E w M z ∧ 0 < z)) ↔
      lower E w M < 0 ∧ 0 < upper E w M) := by
  obtain ⟨b, hl, hu⟩ := sharp E w M hw ha
  refine ⟨⟨fun h => h _ hl, fun h z hz => h.trans_le (b z hz).1⟩,
    ⟨fun h => h _ hu, fun h z hz => (b z hz).2.trans_lt h⟩, ?_⟩
  constructor
  · rintro ⟨⟨x, hx, hneg⟩, ⟨y, hy, hpos⟩⟩
    exact ⟨(b x hx).1.trans_lt hneg, hpos.trans_le (b y hy).2⟩
  · exact fun h => ⟨⟨_, hl, h.1⟩, ⟨_, hu, h.2⟩⟩

def Y : ℝ := ∑ i, w i * (E i).y
def T : ℝ := ∑ i, w i

def Uncapped (z : ℝ) : Prop :=
  ∃ d x : ι → ℕ, (∀ i, (E i).a ≤ d i ∧ x i ≤ d i) ∧ total E w d x = z

/-- The distances to the two limits count all clear and all marked slots. -/
private lemma distances (d x : ι → ℕ) (hx : ∀ i, x i ≤ d i) :
    total E w d x - (Y E w - T w) =
      gap E w d (fun i => ((E i).r - (E i).k) + (d i - x i)) ∧
    Y E w - total E w d x = gap E w d (fun i => (E i).k + x i) := by
  unfold total Y T gap
  constructor
  · rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hr : 0 < ((E i).r : ℝ) := by exact_mod_cast (E i).positive
    simp only [score, Nat.cast_add, Nat.cast_sub (E i).le, Nat.cast_sub (hx i)]
    field_simp
    ring
  · rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [score, Nat.cast_add]
    ring

private lemma gap_bound (hw : ∀ i, 0 ≤ w i) (t : ℕ) (c : ι → ℕ)
    (hc : ∀ i, c i ≤ (E i).r) :
    gap E w (fun i => (E i).a + t * (E i).r) c ≤ T w / (1 + t) := by
  unfold gap T
  rw [div_eq_mul_inv, Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  have hr : 0 < ((E i).r : ℝ) := by exact_mod_cast (E i).positive
  simp only [Nat.cast_add, Nat.cast_mul]
  rw [← one_div (1 + (t : ℝ))]
  apply mul_le_mul_of_nonneg_left _ (hw i)
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  have h : (c i : ℝ) ≤ (E i).r := by exact_mod_cast hc i
  nlinarith only [mul_le_mul_of_nonneg_right h (show (0 : ℝ) ≤ 1 + t by positivity),
    Nat.cast_nonneg (α := ℝ) (E i).a]

/-- L912. Arbitrarily close finite witnesses at both ends. -/
theorem approximate (hw : ∀ i, 0 ≤ w i) {ε : ℝ} (hε : 0 < ε) :
    (∃ z, Uncapped E w z ∧ z < Y E w - T w + ε) ∧
    (∃ z, Uncapped E w z ∧ Y E w - ε < z) := by
  obtain ⟨t, ht⟩ := exists_nat_gt (T w / ε)
  have hsmall : T w / (1 + t) < ε := by
    rw [div_lt_iff₀ (by positivity)]
    rw [div_lt_iff₀ hε] at ht
    linarith
  let d := fun i => (E i).a + t * (E i).r
  refine ⟨⟨_, ⟨d, d, fun i => ⟨Nat.le_add_right _ _, le_rfl⟩, rfl⟩, ?_⟩,
    ⟨_, ⟨d, 0, fun i => ⟨Nat.le_add_right _ _, Nat.zero_le _⟩, rfl⟩, ?_⟩⟩
  · rw [add_comm, ← sub_lt_iff_lt_add, (distances E w d d fun _ => le_rfl).1]
    exact lt_of_le_of_lt (gap_bound E w hw t _ (fun i => by simp)) hsmall
  · rw [sub_lt_comm, (distances E w d 0 fun _ => Nat.zero_le _).2]
    exact lt_of_le_of_lt (gap_bound E w hw t _ (fun i => by simpa using (E i).le)) hsmall

/-- L912. Universal bounds and precise conditions for finite attainment. -/
theorem uncapped (hw : ∀ i, 0 ≤ w i) :
    (∀ z, Uncapped E w z → Y E w - T w ≤ z ∧ z ≤ Y E w) ∧
    (Uncapped E w (Y E w - T w) ↔ ∀ i, 0 < w i → (E i).k = (E i).r) ∧
    (Uncapped E w (Y E w) ↔ ∀ i, 0 < w i → (E i).k = 0) := by
  let a := fun i => (E i).a
  refine ⟨?_, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
  · rintro _ ⟨d, x, h, rfl⟩
    obtain ⟨l, u⟩ := distances E w d x fun i => (h i).2
    constructor
    · rw [← sub_nonneg, l]
      exact (gap_facts E w hw d _).1
    · rw [← sub_nonneg, u]
      exact (gap_facts E w hw d _).1
  · rintro ⟨d, x, h, hz⟩ i hi
    have l := (distances E w d x fun j => (h j).2).1
    rw [hz, sub_self] at l
    have hz' := (gap_facts E w hw d _).2.mp l.symm i hi
    have := (E i).le
    omega
  · intro h
    refine ⟨a, a, fun _ => ⟨le_rfl, le_rfl⟩, ?_⟩
    rw [← sub_eq_zero, (distances E w a a fun _ => le_rfl).1,
      (gap_facts E w hw a _).2]
    intro i hi
    simp [h i hi]
  · rintro ⟨d, x, h, hz⟩ i hi
    have u := (distances E w d x fun j => (h j).2).2
    rw [hz, sub_self] at u
    have hz' := (gap_facts E w hw d _).2.mp u.symm i hi
    omega
  · intro h
    refine ⟨a, 0, fun i => ⟨le_rfl, Nat.zero_le _⟩, ?_⟩
    rw [eq_comm, ← sub_eq_zero, (distances E w a 0 fun _ => Nat.zero_le _).2,
      (gap_facts E w hw a _).2]
    intro i hi
    simp [h i hi]

/-- L912. The bounds are optimal among all lower and upper bounds. -/
theorem limits (hw : ∀ i, 0 ≤ w i) :
    IsGLB {z | Uncapped E w z} (Y E w - T w) ∧ IsLUB {z | Uncapped E w z} (Y E w) := by
  have b := (uncapped E w hw).1
  refine ⟨⟨fun z hz => (b z hz).1, ?_⟩, ⟨fun z hz => (b z hz).2, ?_⟩⟩
  · intro z hz
    by_contra! h
    obtain ⟨x, hx, hlt⟩ := (approximate E w hw (sub_pos.mpr h)).1
    have : z ≤ x := hz hx
    linarith
  · intro z hz
    by_contra! h
    obtain ⟨x, hx, hlt⟩ := (approximate E w hw (sub_pos.mpr h)).2
    have : x ≤ z := hz hx
    linarith

/-- Move one marker from the missing to the observed part of a fixed roster. -/
def Event.reveal (e : Event) (b : ℕ) (hb : b ≤ 1) : Event where
  y := e.y
  r := e.r + 1
  k := e.k + b
  a := e.a - 1
  positive := Nat.succ_pos _
  bit := e.bit
  included := e.included.trans (Nat.le_add_right _ _)
  others := by
    have := e.positive
    have := e.others
    omega

/-- L913. At a fixed total size, the observed bit chooses which endpoint moves. -/
theorem reveal (e : Event) (v : ℝ) (m b : ℕ) (hb : b ≤ 1) (ha : e.a = m + 1) :
    let f := e.reveal b hb
    let n := (e.r : ℝ) + e.a
    let l := v * score e e.a e.a
    let u := v * score e e.a 0
    let l' := v * score f f.a f.a
    let u' := v * score f f.a 0
    l' - l = v * (1 - b) / n ∧ u - u' = v * b / n ∧ (u - l) - (u' - l') = v / n := by
  simp only [Event.reveal, score, ha, Nat.add_sub_cancel, Nat.cast_add,
    Nat.cast_one, Nat.cast_zero, add_assoc, add_comm (1 : ℝ) (m : ℝ)]
  constructor
  · ring
  constructor <;> ring

end MimeticLab.MissingComparison
