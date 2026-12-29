module

public import Mathlib.Basic.Real.Basic
public import Mathlib.Data.Fintype.Card
public import Mathlib.Data.Finset.Card
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Data.Fintype.BigOperators
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

@[expose] public section
noncomputable section
namespace MimeticLab.Separation

open Finset

/-! M6m. Selection is uniform on a nonempty marked subset. The empty
subset gives uniform selection from the roster. The feasible families are
predicates so that the same conclusions can be tested with and without quotas. -/

variable {P : Type*} [Fintype P] [DecidableEq P]

def law (s : Finset P) (i : P) : ℝ :=
  if s = ∅ then 1 / (Fintype.card P : ℝ) else if i ∈ s then 1 / (s.card : ℝ) else 0

theorem probability [Nonempty P] (s : Finset P) :
    (∀ i, 0 ≤ law s i) ∧ (∑ i, law s i) = 1 := by
  constructor
  · intro i
    unfold law
    split_ifs <;> positivity
  · by_cases hs : s = ∅
    · have hn : (0 : ℝ) < Fintype.card P := by exact_mod_cast Fintype.card_pos
      simp [law, hs, Finset.sum_const, nsmul_eq_mul, hn.ne']
    · have hh : (0 : ℝ) < s.card := by
        exact_mod_cast Finset.card_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hs)
      simp only [law, hs, ↓reduceIte]
      rw [sum_ite_mem univ s (fun _ => (1 : ℝ) / s.card)]
      simp [Finset.sum_const, nsmul_eq_mul, hh.ne']

theorem fallback : law (univ : Finset P) = law (∅ : Finset P) := by
  funext i
  have h : (univ : Finset P) ≠ ∅ := nonempty_iff_ne_empty.mp ⟨i, mem_univ i⟩
  simp [law, h]

abbrev Family (P : Type*) := Finset P → Prop

def Separated (A B : Family P) : Prop :=
  ∀ s, A s → ∀ t, B t → law s ≠ law t

def Higher (A B : Family P) (i : P) : Prop :=
  ∀ s, A s → ∀ t, B t → law t i < law s i

def Direction (A B : Family P) : Prop :=
  ∃ i, Higher A B i ∨ Higher B A i

def Margin (A B : Family P) (i : P) (d : ℝ) : Prop :=
  ∀ s, A s → ∀ t, B t → law t i + d ≤ law s i

def Guarantees (A B : Family P) (d : ℝ) : Prop :=
  ∃ i, Margin A B i d ∨ Margin B A i d

/-- Independent binary flags. A membership interval encodes every completion. -/
structure Column (P : Type*) where
  required : Finset P
  allowed : Finset P
  valid : required ⊆ allowed

def Column.family (a : Column P) : Family P :=
  fun s => a.required ⊆ s ∧ s ⊆ a.allowed

theorem direction_separates {A B : Family P} (h : Direction A B) : Separated A B := by
  obtain ⟨i, h | h⟩ := h
  · intro s hs t ht e
    exact (h s hs t ht).ne (congrFun e.symm i)
  · intro s hs t ht e
    exact (h t ht s hs).ne (congrFun e i)

theorem positive_direction {A B : Family P} {d : ℝ}
    (hd : 0 < d) (h : Guarantees A B d) : Direction A B := by
  obtain ⟨i, h | h⟩ := h
  · exact ⟨i, Or.inl fun s hs t ht => by linarith [h s hs t ht]⟩
  · exact ⟨i, Or.inr fun s hs t ht => by linarith [h s hs t ht]⟩

theorem conflict (a b : Column P) (h : Separated a.family b.family) :
    (∃ i ∈ a.required, i ∉ b.allowed) ∨ (∃ i ∈ b.required, i ∉ a.allowed) := by
  by_cases hab : a.required ⊆ b.allowed
  · by_cases hba : b.required ⊆ a.allowed
    · let s := a.required ∪ b.required
      have ha : a.family s := ⟨subset_union_left, union_subset a.valid hba⟩
      have hb : b.family s := ⟨subset_union_right, union_subset hab b.valid⟩
      exact (h s ha s hb rfl).elim
    · exact Or.inr (not_subset.mp hba)
  · exact Or.inl (not_subset.mp hab)

def gap (n : ℕ) : ℝ := 1 / ((n : ℝ) * ((n : ℝ) - 1))

theorem gap_arithmetic {n : ℕ} (hn : 2 ≤ n) :
    0 < gap n ∧ gap n ≤ 1 / (n : ℝ) ∧
      1 / (n : ℝ) + gap n = 1 / ((n : ℝ) - 1) := by
  have h : (2 : ℝ) ≤ n := by exact_mod_cast hn
  have hn' : (0 : ℝ) < n := by linarith
  have hsub : (0 : ℝ) < (n : ℝ) - 1 := by linarith
  unfold gap
  refine ⟨by positivity, one_div_le_one_div_of_le hn' ?_, ?_⟩
  · nlinarith
  · field_simp
    ring

/-- A forced mark versus a forced absence. The fallback is the only
way for the second rule to give this person positive probability. -/
theorem conflict_margin (a b : Column P) (hn : 2 ≤ Fintype.card P)
    (h : Separated a.family b.family) (i : P) (ha : i ∈ a.required)
    (hb : i ∉ b.allowed) : Margin a.family b.family i (gap (Fintype.card P)) := by
  intro s hs t ht
  have his : i ∈ s := hs.1 ha
  have hit : i ∉ t := fun hi => hb (ht.2 hi)
  have sne : s ≠ ∅ := nonempty_iff_ne_empty.mp ⟨i, his⟩
  have pos : (0 : ℝ) < s.card := by exact_mod_cast Finset.card_pos.mpr ⟨i, his⟩
  have ar := gap_arithmetic hn
  by_cases et : t = ∅
  · have lt : s.card < Fintype.card P := by
      refine lt_of_le_of_ne (card_le_univ s) ?_
      intro he
      exact h s hs t ht (by rw [et, eq_univ_of_card s he, fallback])
    have le : (s.card : ℝ) + 1 ≤ Fintype.card P := by exact_mod_cast Nat.succ_le_of_lt lt
    simp only [law, et, sne, his, ↓reduceIte, ar.2.2]
    have hle : (s.card : ℝ) ≤ (Fintype.card P : ℝ) - 1 := by linarith
    exact one_div_le_one_div_of_le pos hle
  · simp only [law, et, hit, sne, his, ↓reduceIte, zero_add]
    have hle : (s.card : ℝ) ≤ (Fintype.card P : ℝ) := by exact_mod_cast card_le_univ s
    exact ar.2.1.trans (one_div_le_one_div_of_le pos hle)

/-- L963, lower bound. The chosen person and orientation precede both completions. -/
theorem guaranteed_gap (a b : Column P) (hn : 2 ≤ Fintype.card P)
    (h : Separated a.family b.family) :
    Guarantees a.family b.family (gap (Fintype.card P)) := by
  rcases conflict a b h with ⟨i, ha, hb⟩ | ⟨i, hb, ha⟩
  · exact ⟨i, Or.inl (conflict_margin a b hn h i ha hb)⟩
  · have rev : Separated b.family a.family := fun t ht s hs => (h s hs t ht).symm
    exact ⟨i, Or.inr (conflict_margin b a hn rev i hb ha)⟩

/-- L962. On a singleton all completions give the same law. -/
theorem separation_iff (a b : Column P) :
    Separated a.family b.family ↔ Direction a.family b.family := by
  refine ⟨fun h => ?_, direction_separates⟩
  by_cases hn : 2 ≤ Fintype.card P
  · exact positive_direction (gap_arithmetic hn).1 (guaranteed_gap a b hn h)
  have same (s : Finset P) : law s = law (∅ : Finset P) := by
    by_cases hs : s = ∅
    · rw [hs]
    have hp := Finset.card_pos.mpr (nonempty_iff_ne_empty.mpr hs)
    have hu := card_le_univ s
    rw [eq_univ_of_card s (by omega), fallback]
  exact (h a.required ⟨Subset.rfl, a.valid⟩ b.required ⟨Subset.rfl, b.valid⟩
    ((same a.required).trans (same b.required).symm)).elim

/-! Sharpness. Leave every bit free except for p and q on the left
and p on the right. These are two fixed columns for the entire argument. -/

def left (p q : P) (h : p ≠ q) : Column P :=
  ⟨{p}, univ.erase q, by simp [h]⟩

def right (p : P) : Column P :=
  ⟨∅, univ.erase p, empty_subset _⟩

theorem example_separated (p q : P) (h : p ≠ q) :
    Separated (left p q h).family (right p).family := by
  intro s hs t ht e
  have hp : p ∈ s := hs.1 (by simp [left])
  have hq : q ∉ s := fun m => notMem_erase q univ (hs.2 m)
  have hn : p ∉ t := fun m => notMem_erase p univ (ht.2 m)
  have sn : s ≠ ∅ := nonempty_iff_ne_empty.mp ⟨p, hp⟩
  by_cases te : t = ∅
  · have hcard : 0 < Fintype.card P := (Finset.card_pos.mpr ⟨p, hp⟩).trans_le (card_le_univ s)
    have neq : (Fintype.card P : ℝ) ≠ 0 := by positivity
    simpa [law, sn, hq, te, neq] using (congrFun e q).symm
  · have hcard : 0 < s.card := Finset.card_pos.mpr ⟨p, hp⟩
    have neq : (s.card : ℝ) ≠ 0 := by positivity
    simpa [law, sn, te, hp, hn, neq] using congrFun e p

/-- For each putative witness choose legal completions that bound the gap
in both orientations. They may depend on the proposed person. -/
theorem example_ceiling (p q : P) (h : p ≠ q) (i : P) :
    ∃ s, (left p q h).family s ∧ ∃ t, (right p).family t ∧
      law s i ≤ law t i + gap (Fintype.card P) ∧
      law t i ≤ law s i + gap (Fintype.card P) := by
  have hn : 2 ≤ Fintype.card P := Fintype.one_lt_card_iff.mpr ⟨p, q, h⟩
  have pos := (gap_arithmetic hn).1
  have empty : (right p).family ∅ := ⟨Subset.rfl, empty_subset _⟩
  have single : (left p q h).family {p} := ⟨Subset.rfl, (left p q h).valid⟩
  by_cases ip : i = p
  · subst i
    refine ⟨univ.erase q, ⟨(left p q h).valid, Subset.rfl⟩, ∅, empty, ?_⟩
    have hp : p ∈ (univ : Finset P).erase q := by simp [h]
    have ne := nonempty_iff_ne_empty.mp (show (univ.erase q).Nonempty from ⟨p, hp⟩)
    have h1 : 1 ≤ Fintype.card P := by omega
    have he : law (univ.erase q) p = law ∅ p + gap (Fintype.card P) := by
      simp only [law, ne, hp, ↓reduceIte, card_erase_of_mem (mem_univ q),
        card_univ, Nat.cast_sub h1, Nat.cast_one]
      exact (gap_arithmetic hn).2.2.symm
    rw [he]
    exact ⟨le_rfl, by linarith⟩
  by_cases h2 : Fintype.card P = 2
  · refine ⟨{p}, single, ∅, empty, ?_⟩
    norm_num [law, ip, h2, gap]
  · have hlt : ({i, p} : Finset P).card < (univ : Finset P).card := by
      rw [card_pair ip, card_univ]
      omega
    obtain ⟨r, _, hr⟩ := exists_mem_notMem_of_card_lt_card hlt
    have rp : r ≠ p := fun hrp => hr (by simp [hrp])
    have ir : i ≠ r := fun hir => hr (by simp [hir])
    have same : law {p} i = law {r} i := by simp [law, ip, ir]
    refine ⟨{p}, single, {r}, ⟨empty_subset _, by simp [right, rp]⟩, ?_⟩
    rw [same]
    exact ⟨by linarith, by linarith⟩

/-- L963, attainment. Even the best choice of person and orientation
cannot improve the bound for this pair of columns. -/
theorem sharp (hn : 2 ≤ Fintype.card P) :
    ∃ a b : Column P, Separated a.family b.family ∧
      Guarantees a.family b.family (gap (Fintype.card P)) ∧
      ∀ d, Guarantees a.family b.family d → d ≤ gap (Fintype.card P) := by
  obtain ⟨p, q, h⟩ := Fintype.one_lt_card_iff.mp hn
  have sep := example_separated p q h
  refine ⟨left p q h, right p, sep, guaranteed_gap _ _ hn sep, ?_⟩
  rintro d ⟨i, hi⟩
  obtain ⟨s, hs, t, ht, st, ts⟩ := example_ceiling p q h i
  rcases hi with hi | hi
  · linarith [hi s hs t ht]
  · linarith [hi t ht s hs]

/-! The comparison law is the all-clear fallback. A known number of marks
couples the previously independent unknowns. -/

def quota (k : ℕ) : Family P := fun s => s.card = k
def clear : Family P := fun s => s = ∅

theorem quota_separated {k : ℕ} (hk : 0 < k) (hn : k < Fintype.card P) :
    Separated (quota k : Family P) clear := by
  intro s hs t ht e
  change s.card = k at hs
  change t = ∅ at ht
  have hlt : s.card < (univ : Finset P).card := by rwa [card_univ, hs]
  obtain ⟨i, _, hi⟩ := exists_mem_notMem_of_card_lt_card hlt
  have sn := nonempty_iff_ne_empty.mp (Finset.card_pos.mp (hs.symm ▸ hk : 0 < s.card))
  have pos := hk.trans hn
  have ne : (Fintype.card P : ℝ) ≠ 0 := by positivity
  simpa [law, ht, sn, hi, ne] using (congrFun e i).symm

/-- Both strict inequalities have actual witnesses satisfying the quota. -/
theorem quota_reversals {k : ℕ} (hk : 0 < k) (hn : k < Fintype.card P) (i : P) :
    (∃ s, quota k s ∧ law s i < law ∅ i) ∧
    (∃ t, quota k t ∧ law ∅ i < law t i) := by
  have room : k ≤ (univ.erase i).card := by
    rw [card_erase_of_mem (mem_univ i), card_univ]
    omega
  have hkr : (0 : ℝ) < k := by exact_mod_cast hk
  have hnr : (k : ℝ) < Fintype.card P := by exact_mod_cast hn
  constructor
  · obtain ⟨s, sub, hs⟩ := exists_subset_card_eq room
    have hi : i ∉ s := fun m => notMem_erase i univ (sub m)
    have sn := nonempty_iff_ne_empty.mp (Finset.card_pos.mp (hs.symm ▸ hk : 0 < s.card))
    refine ⟨s, hs, ?_⟩
    simp only [law, sn, hi, ↓reduceIte]
    exact one_div_pos.mpr (hkr.trans hnr)
  · obtain ⟨u, sub, hu⟩ := exists_subset_card_eq ((Nat.sub_le k 1).trans room)
    have hi : i ∉ u := fun m => notMem_erase i univ (sub m)
    have ht : (insert i u).card = k := by rw [card_insert_of_notMem hi, hu]; omega
    refine ⟨insert i u, ht, ?_⟩
    simp only [law, insert_ne_empty, mem_insert_self, ↓reduceIte, ht]
    exact one_div_lt_one_div_of_lt hkr hnr

/-- L964. Every interior quota gives separated laws without a direction. -/
theorem quota_counterexample {k : ℕ} (hk : 0 < k) (hn : k < Fintype.card P) :
    Separated (quota k : Family P) clear ∧ ¬ Direction (quota k : Family P) clear := by
  refine ⟨quota_separated hk hn, ?_⟩
  rintro ⟨i, hi⟩
  obtain ⟨⟨s, hs, below⟩, ⟨t, ht, above⟩⟩ := quota_reversals hk hn i
  rcases hi with hi | hi
  · exact below.not_ge (hi s hs ∅ rfl).le
  · exact above.not_ge (hi ∅ rfl t ht).le

end MimeticLab.Separation
