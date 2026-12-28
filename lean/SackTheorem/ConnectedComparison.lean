module

public import SackTheorem.MissingComparison
public import Mathlib.Data.Finset.Powerset
public import Mathlib.Data.Finset.Max
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

@[expose] public section
noncomputable section
namespace MimeticLab.ConnectedComparison

open Finset MissingComparison

/-! M6i. An assignment S names the marked people, each with one stable flag.
An arbitrary joint family lists the allowed assignments. A quota counts people,
even if a person is eligible in many events. -/

variable {P : Type*}

def excess (B : ℝ) (c : P → ℝ) (S : Finset P) : ℝ := B - ∑ p ∈ S, c p

section Rosters

variable {ι : Type*} [Fintype ι] [DecidableEq P]
  (E : ι → Event) (w : ι → ℝ) (R : ι → Finset P)

def coefficient (p : P) : ℝ :=
  ∑ i, if p ∈ R i then w i / (((E i).r : ℝ) + (R i).card) else 0

def linked (S : Finset P) : ℝ :=
  total E w (fun i => (R i).card) (fun i => (S ∩ R i).card)

/-- L919. Collect the terms for each distinct person in the M6h score. -/
theorem regroup (hw : ∀ i, 0 ≤ w i) :
    (∀ p, 0 ≤ coefficient E w R p) ∧
    ∀ S, linked E w R S =
      excess (upper E w (fun i => (R i).card)) (coefficient E w R) S := by
  constructor
  · intro p
    refine sum_nonneg fun i _ => ?_
    split
    · exact div_nonneg (hw i) (by positivity)
    · exact le_rfl
  intro S
  unfold linked excess coefficient upper total
  rw [sum_comm (s := S), ← sum_sub_distrib]
  refine sum_congr rfl fun i _ => ?_
  have h : S.filter (fun p => p ∈ R i) = S ∩ R i := by ext; simp
  rw [← sum_filter, h, sum_const, nsmul_eq_mul]
  simp only [score, Pi.zero_apply, Nat.cast_zero]
  ring

/-- L921. Under linkage alone, marking all or none still realizes the
two fixed-size expressions from M6h. -/
theorem old_endpoints [Fintype P] :
    linked E w R univ = lower E w (fun i => (R i).card) ∧
    linked E w R ∅ = upper E w (fun i => (R i).card) := by
  simp [linked, lower, upper, Pi.zero_def]

end Rosters

variable (F : Finset (Finset P)) (f : Finset P → ℝ)

/-- An interval containing every permitted score, with witnesses at both ends. -/
structure Sharp (l u : ℝ) : Prop where
  inside : ∀ S ∈ F, l ≤ f S ∧ f S ≤ u
  left : ∃ S ∈ F, f S = l
  right : ∃ S ∈ F, f S = u

/-- L920. Inconsistent restrictions have no sharp interval. -/
theorem feasible_iff : (∃ l u, Sharp F f l u) ↔ F.Nonempty := by
  constructor
  · rintro ⟨_, _, h⟩
    obtain ⟨S, hS, _⟩ := h.left
    exact ⟨S, hS⟩
  intro h
  obtain ⟨A, ha, hmin⟩ := exists_min_image F f h
  obtain ⟨B, hb, hmax⟩ := exists_max_image F f h
  exact ⟨_, _, fun S hs => ⟨hmin S hs, hmax S hs⟩, ⟨A, ha, rfl⟩, ⟨B, hb, rfl⟩⟩

variable {F f} {G : Finset (Finset P)} {l u l' u' : ℝ}

/-- L920. Extra restrictions nest the bounds whenever both families have witnesses. -/
theorem nested (h : Sharp F f l u) (g : Sharp G f l' u') (sub : G ⊆ F) :
    l ≤ l' ∧ u' ≤ u := by
  obtain ⟨S, hs, rfl⟩ := g.left
  obtain ⟨T, ht, rfl⟩ := g.right
  exact ⟨(h.inside S (sub hs)).1, (h.inside T (sub ht)).2⟩

/-- L920. These are strict sign tests with no interpolation between scores. -/
theorem directions (h : Sharp F f l u) :
    ((∀ S ∈ F, 0 < f S) ↔ 0 < l) ∧ ((∀ S ∈ F, f S < 0) ↔ u < 0) ∧
    (((∃ S ∈ F, f S < 0) ∧ (∃ S ∈ F, 0 < f S)) ↔ l < 0 ∧ 0 < u) := by
  obtain ⟨A, ha, rfl⟩ := h.left
  obtain ⟨B, hb, rfl⟩ := h.right
  refine ⟨⟨fun k => k A ha, fun k S hs => k.trans_le (h.inside S hs).1⟩,
    ⟨fun k => k B hb, fun k S hs => (h.inside S hs).2.trans_lt k⟩, ?_⟩
  constructor
  · rintro ⟨⟨S, hs, hn⟩, ⟨T, ht, hp⟩⟩
    exact ⟨(h.inside S hs).1.trans_lt hn, hp.trans_le (h.inside T ht).2⟩
  · exact fun k => ⟨⟨A, ha, k.1⟩, ⟨B, hb, k.2⟩⟩

variable (B : ℝ) (c : P → ℝ)

private lemma reverse_inclusion (hc : ∀ p, 0 ≤ c p) {S T : Finset P} (h : S ⊆ T) :
    excess B c T ≤ excess B c S :=
  sub_le_sub_left (sum_le_sum_of_subset_of_nonneg h fun p _ _ => hc p) _

section Linked

variable [Fintype P]

/-- L921. The two extremal assignments are jointly consistent across all rosters. -/
theorem free (hc : ∀ p, 0 ≤ c p) :
    Sharp univ.powerset (excess B c) (excess B c univ) (excess B c ∅) := by
  refine ⟨fun S _ => ⟨reverse_inclusion B c hc (subset_univ S),
    reverse_inclusion B c hc (empty_subset S)⟩, ⟨univ, by simp, rfl⟩, ⟨∅, by simp, rfl⟩⟩

omit [Fintype P] in
private lemma vanishes (hc : ∀ p, 0 ≤ c p) (S : Finset P) :
    (∑ p ∈ S, c p) = 0 ↔ ∀ p, 0 < c p → p ∉ S := by
  rw [sum_eq_zero_iff_of_nonneg fun p _ => hc p]
  constructor
  · exact fun h p hp hin => hp.ne' (h p hin)
  · intro h p hin
    exact le_antisymm (le_of_not_gt fun hp => h p hp hin) (hc p)

/-- L921. Only positive coefficients matter for the survival of the old extrema. -/
theorem survival [DecidableEq P] (hc : ∀ p, 0 ≤ c p) (A : Finset (Finset P)) :
    ((∃ S ∈ A, excess B c S = excess B c univ) ↔
      ∃ S ∈ A, ∀ p, 0 < c p → p ∈ S) ∧
    ((∃ S ∈ A, excess B c S = excess B c ∅) ↔
      ∃ S ∈ A, ∀ p, 0 < c p → p ∉ S) := by
  constructor
  · refine exists_congr fun S => and_congr_right fun _ => ?_
    have h := vanishes c hc (univ \ S)
    rw [sum_sdiff_eq_sub (subset_univ S), sub_eq_zero] at h
    rw [excess, excess, sub_right_inj, eq_comm, h]
    simp
  · refine exists_congr fun S => and_congr_right fun _ => ?_
    rw [excess, excess, sub_right_inj, sum_empty, vanishes c hc]

/-- L922. Resolving a single hidden person changes only the appropriate
endpoint, even when the person occurs in many different rosters. -/
theorem reveal [DecidableEq P] (hc : ∀ p, 0 ≤ c p) (p : P) :
    let a := excess B c univ
    let b := excess B c ∅
    Sharp (univ.powerset.filter fun S => p ∉ S) (excess B c) (a + c p) b ∧
    Sharp (univ.powerset.filter fun S => p ∈ S) (excess B c) a (b - c p) ∧
    (b - a) - (b - (a + c p)) = c p ∧ (b - a) - ((b - c p) - a) = c p := by
  have clear : excess B c (univ.erase p) = excess B c univ + c p := by
    unfold excess
    linarith [sum_erase_add univ c (mem_univ p)]
  have marked : excess B c {p} = excess B c ∅ - c p := by simp [excess]
  refine ⟨⟨?_, ⟨_, by simp, clear⟩, ⟨∅, by simp, rfl⟩⟩,
    ⟨?_, ⟨univ, by simp, rfl⟩, ⟨_, by simp, marked⟩⟩, by ring, by ring⟩
  · intro S hs
    have h := (mem_filter.mp hs).2
    rw [← clear]
    exact ⟨reverse_inclusion B c hc (subset_erase.mpr ⟨subset_univ _, h⟩),
      reverse_inclusion B c hc (empty_subset _)⟩
  · intro S hs
    rw [← marked]
    exact ⟨reverse_inclusion B c hc (subset_univ _),
      reverse_inclusion B c hc (singleton_subset_iff.mpr (mem_filter.mp hs).2)⟩

end Linked

/-- A top set may split a tie at the cutoff. -/
def Ranked (S : Finset P) : Prop := ∀ i ∈ S, ∀ j ∉ S, c j ≤ c i

section Exchange

variable [DecidableEq P]

/-- For equal sizes the two differences have equal cardinality. All terms
in the first difference dominate all terms in the second one. -/
private lemma ranked_sum {S T : Finset P} (rank : Ranked c S) (size : S.card = T.card) :
    ∑ p ∈ T, c p ≤ ∑ p ∈ S, c p := by
  have diff : ∑ p ∈ T \ S, c p ≤ ∑ p ∈ S \ T, c p := by
    have he := card_sdiff_comm size
    by_cases h : (T \ S).Nonempty
    · obtain ⟨p, hp, hmax⟩ := exists_max_image _ c h
      apply (sum_le_card_nsmul _ _ (c p) hmax).trans
      rw [← he]
      exact card_nsmul_le_sum _ _ _ fun i hi =>
        rank i (mem_sdiff.mp hi).1 p (mem_sdiff.mp hp).2
    · have ht := not_nonempty_iff_eq_empty.mp h
      have hs := card_eq_zero.mp (he.trans (by rw [ht, card_empty]))
      simp [ht, hs]
  have hS := sum_sdiff (f := c) (inter_subset_left (s₁ := S) (s₂ := T))
  have hT := sum_sdiff (f := c) (inter_subset_right (s₁ := S) (s₂ := T))
  have eS : S \ (S ∩ T) = S \ T := by ext; simp
  have eT : T \ (S ∩ T) = T \ S := by ext; simp
  rw [eS] at hS
  rw [eT] at hT
  linarith

/-- Conversely, exchanging one included and one excluded person tests
every necessary pairwise inequality. -/
private lemma best_iff (S : Finset P) :
    (∀ T : Finset P, T.card = S.card → ∑ p ∈ T, c p ≤ ∑ p ∈ S, c p) ↔ Ranked c S := by
  refine ⟨?_, fun rank _ he => ranked_sum c rank he.symm⟩
  intro h i hi j hj
  have hout : j ∉ S.erase i := fun he => hj (mem_of_mem_erase he)
  have hsize : (insert j (S.erase i)).card = S.card := by
    rw [card_insert_of_notMem hout, card_erase_of_mem hi]
    have := card_pos.mpr (show S.Nonempty from ⟨i, hi⟩)
    omega
  have hle := h _ hsize
  rw [sum_insert hout] at hle
  linarith [sum_erase_add S c hi]

end Exchange

def quota (P : Type*) [Fintype P] (q : ℕ) : Finset (Finset P) :=
  univ.powersetCard q

variable [Fintype P] [DecidableEq P] {q : ℕ}

omit [DecidableEq P] in
private lemma in_quota (S : Finset P) : S ∈ quota P q ↔ S.card = q := by
  simp [quota]

/-- L923. Every minimizing assignment is top-ranked and every maximizing
assignment is bottom-ranked. The reverse implications include all ties. -/
theorem optimizers (h : Sharp (quota P q) (excess B c) l u)
    {S : Finset P} (hs : S ∈ quota P q) :
    (excess B c S = l ↔ Ranked c S) ∧
    (excess B c S = u ↔ Ranked (fun p => -c p) S) := by
  have size := (in_quota S).mp hs
  rw [← best_iff, ← best_iff]
  constructor
  · constructor
    · intro he T ht
      have le := (h.inside T ((in_quota T).mpr (ht.trans size))).1
      rw [← he] at le
      unfold excess at le
      linarith
    · intro opt
      obtain ⟨A, ha, hA⟩ := h.left
      have ha' := opt A (((in_quota A).mp ha).trans size.symm)
      apply le_antisymm _ (h.inside S hs).1
      rw [← hA]
      exact sub_le_sub_left ha' B
  · constructor
    · intro he T ht
      have le := (h.inside T ((in_quota T).mpr (ht.trans size))).2
      rw [← he] at le
      rw [sum_neg_distrib, sum_neg_distrib, neg_le_neg_iff]
      unfold excess at le
      linarith
    · intro opt
      obtain ⟨A, ha, hA⟩ := h.right
      have ha' := opt A (((in_quota A).mp ha).trans size.symm)
      rw [sum_neg_distrib, sum_neg_distrib, neg_le_neg_iff] at ha'
      apply le_antisymm (h.inside S hs).2
      rw [← hA]
      exact sub_le_sub_left ha' B

/-- L923. A feasible quota admits sharp witnesses using the q largest and
q smallest coefficients. No enumeration of the possible scores is required. -/
theorem quota_bounds (hq : q ≤ Fintype.card P) :
    ∃ A D : Finset P, A.card = q ∧ D.card = q ∧
      Ranked c A ∧ Ranked (fun p => -c p) D ∧
      Sharp (quota P q) (excess B c) (B - ∑ p ∈ A, c p) (B - ∑ p ∈ D, c p) := by
  have ne : (quota P q).Nonempty := powersetCard_nonempty.mpr (by simpa using hq)
  obtain ⟨l, u, h⟩ := (feasible_iff _ (excess B c)).mpr ne
  obtain ⟨A, ha, hl⟩ := h.left
  obtain ⟨D, hd, hu⟩ := h.right
  refine ⟨A, D, (in_quota A).mp ha, (in_quota D).mp hd,
    (optimizers B c h ha).1.mp hl, (optimizers B c h hd).2.mp hu, ?_⟩
  rw [← hl, ← hu] at h
  exact h

/-- L924. At an interior quota, equality across a cut forces global equality. -/
theorem point (h : Sharp (quota P q) (excess B c) l u) :
    l = u ↔ q = 0 ∨ q = Fintype.card P ∨ ∀ i j, c i = c j := by
  obtain ⟨A, ha, hl⟩ := h.left
  have size := (in_quota A).mp ha
  obtain ⟨top, bot⟩ := optimizers B c h ha
  constructor
  · intro he
    by_cases h0 : q = 0
    · exact Or.inl h0
    by_cases hm : q = Fintype.card P
    · exact Or.inr (Or.inl hm)
    have eq (i : P) (hi : i ∈ A) (j : P) (hj : j ∉ A) : c i = c j := by
      have hneg := bot.mp (hl.trans he) i hi j hj
      exact le_antisymm (neg_le_neg_iff.mp hneg) (top.mp hl i hi j hj)
    obtain ⟨a, ha'⟩ := card_pos.mp (show 0 < A.card by omega)
    have lt : A.card < (univ : Finset P).card := by
      rw [card_univ]
      have := card_le_univ A
      omega
    obtain ⟨b, _, hb⟩ := exists_mem_notMem_of_card_lt_card lt
    have const (i : P) : c i = c b := by
      by_cases hi : i ∈ A
      · exact eq i hi b hb
      · exact (eq a ha' i hi).symm.trans (eq a ha' b hb)
    exact Or.inr (Or.inr fun i j => (const i).trans (const j).symm)
  · intro cases
    apply hl.symm.trans
    apply bot.mpr
    intro i hi j hj
    rcases cases with empty | full | same
    · rw [card_eq_zero.mp (size.trans empty)] at hi
      exact (notMem_empty i hi).elim
    · rw [(card_eq_iff_eq_univ A).mp (size.trans full)] at hj
      exact (hj (mem_univ _)).elim
    · exact le_of_eq (congrArg Neg.neg (same j i))

section Consequences

variable {ι : Type*} [Fintype ι] (E : ι → Event) (w : ι → ℝ) (R : ι → Finset P)

/-- L921. State the comparison directly in the event coordinates of M6h. -/
theorem linked_bounds (hw : ∀ i, 0 ≤ w i) :
    Sharp univ.powerset (linked E w R) (lower E w (fun i => (R i).card))
      (upper E w (fun i => (R i).card)) := by
  obtain ⟨hc, formula⟩ := regroup E w R hw
  obtain ⟨hl, hu⟩ := old_endpoints E w R
  rw [← hl, ← hu, funext formula]
  exact free _ _ hc

/-- L923. Ranked sums give sharp bounds for the direct roster scores. -/
theorem linked_quota (hw : ∀ i, 0 ≤ w i) (hq : q ≤ Fintype.card P) :
    let base := upper E w (fun i => (R i).card)
    let cost := coefficient E w R
    ∃ A D : Finset P, A.card = q ∧ D.card = q ∧
      Ranked cost A ∧ Ranked (fun p => -cost p) D ∧
      Sharp (quota P q) (linked E w R) (base - ∑ p ∈ A, cost p) (base - ∑ p ∈ D, cost p) := by
  rw [funext (regroup E w R hw).2]
  exact quota_bounds _ _ hq

end Consequences

end MimeticLab.ConnectedComparison
