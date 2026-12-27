module

public import Mathlib.Analysis.SpecialFunctions.Gamma.Beta

@[expose] public section

noncomputable section
open MeasureTheory
namespace MimeticLab.Identification

/-! The newest position is index 0. Each schedule is fixed before any ballots.
A step selects a subset of distinct earlier positions. The path law in L634–L639
is a mass function on ordered votes. See eval/models/i1.md for the observation design. -/

abbrev History (n : ℕ) := Fin n → Bool
abbrev Law (n : ℕ) := History n → ℝ

inductive Schedule : ℕ → Type where
  | start : Schedule 0
  | step {n : ℕ} (past : Schedule n) (seen : Finset (Fin n)) : Schedule (n+1)

open Schedule
variable {n : ℕ}

def full : (n : ℕ) → Schedule n
  | 0 => start
  | n+1 => step (full n) Finset.univ

def hidden : (n : ℕ) → Schedule n
  | 0 => start
  | n+1 => step (hidden n) ∅

def hit (x y : Bool) : ℝ := if x = y then 1 else 0

/-- One ticket per target and one per visible ballot. -/
def ticket (s : Finset (Fin n)) (h : History n) (b : Bool) : ℝ :=
  (1 + ∑ i ∈ s, hit b (h i)) / (2 + s.card)

def copy : {n : ℕ} → Schedule n → Law n
  | _, start, _ => 1
  | _, step p s, h => copy p (Fin.tail h) * ticket s (Fin.tail h) (h 0)

def pair (w : Law n) (i j : Fin n) : ℝ := ∑ h, w h * hit (h i) (h j)

def ConstantPairs (w : Law n) (c : ℝ) : Prop :=
  ∀ i j, i ≠ j → pair w i j = c

theorem ticket_sum (s : Finset (Fin n)) (h : History n) :
    ticket s h true + ticket s h false = 1 := by
  have hs : (∑ i ∈ s, hit true (h i)) + ∑ i ∈ s, hit false (h i) = (s.card : ℝ) := by
    rw [← Finset.sum_add_distrib]
    have one (i : Fin n) : hit true (h i) + hit false (h i) = 1 := by
      cases h i <;> simp [hit]
    simp_rw [one]
    simp
  unfold ticket
  rw [← add_div, div_eq_iff (by positivity)]
  linarith

private theorem splitSum (f : History (n+1) → ℝ) :
    ∑ h, f h = ∑ h : History n, (f (Fin.cons true h) + f (Fin.cons false h)) := by
  rw [← Equiv.sum_comp (Fin.consEquiv (fun _ : Fin (n+1) => Bool)) f,
    Fintype.sum_prod_type, Fintype.sum_bool, Finset.sum_add_distrib]
  rfl

theorem marginal (p : Schedule n) (s : Finset (Fin n)) (f : History n → ℝ) :
    ∑ h, copy (step p s) h * f (Fin.tail h) = ∑ h, copy p h * f h := by
  rw [splitSum]
  simp only [copy, Fin.tail_cons, Fin.cons_zero, ← add_mul, ← mul_add, ticket_sum, mul_one]

theorem total (p : Schedule n) : ∑ h, copy p h = 1 := by
  induction p with
  | start => simp [copy]
  | step p s ih => simpa [ih] using marginal p s (fun _ => 1)

theorem positive (p : Schedule n) (h : History n) : 0 < copy p h := by
  induction p with
  | start => simp [copy]
  | step p s ih =>
    rw [copy]
    refine mul_pos (ih _) (div_pos (add_pos_of_pos_of_nonneg one_pos ?_) (by positivity))
    exact Finset.sum_nonneg fun i _ => by unfold hit; split <;> norm_num

theorem earlier (p : Schedule n) (s : Finset (Fin n)) (i j : Fin n) :
    pair (copy (step p s)) i.succ j.succ = pair (copy p) i j :=
  marginal p s (fun h => hit (h i) (h j))

/-- Average the new draw against a specified earlier ballot, including self agreement. -/
theorem newest (p : Schedule n) (s : Finset (Fin n)) (i : Fin n) :
    pair (copy (step p s)) 0 i.succ * (2 + s.card) =
      1 + ∑ j ∈ s, pair (copy p) i j := by
  unfold pair
  rw [splitSum, Finset.sum_mul, ← total p, Finset.sum_comm (s := s), ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun h _ => ?_
  simp only [copy, Fin.tail_cons, Fin.cons_zero, Fin.cons_succ, ← Finset.mul_sum]
  have d : (2 + (s.card : ℝ)) ≠ 0 := by positivity
  cases h i <;> simp only [ticket, hit, ite_true, Bool.false_eq_true, Bool.true_eq_false,
      ite_false, mul_zero, zero_add, add_zero, mul_one] <;> field_simp

/-- Under constant pair agreement, a visible ballot contributes its own certain
match. A hidden ballot gets no such ticket. The two constraints conflict. -/
theorem pair_constraints (p : Schedule n) (s : Finset (Fin n)) (c : ℝ)
    (hc : ConstantPairs (copy (step p s)) c) (i : Fin n) :
    (i ∈ s → c = 2/3) ∧ (i ∉ s → c = 1/2) := by
  have e := newest p s i
  rw [hc _ _ (Fin.succ_ne_zero i).symm] at e
  have term (j : Fin n) : pair (copy p) i j = c + (if i = j then 1-c else 0) := by
    by_cases h : i = j
    · subst j
      simp [pair, hit, total]
    · rw [← earlier p s, hc _ _ (by simpa using h), ite_eq_right h, add_zero]
  simp_rw [term] at e
  rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul, Finset.sum_ite_eq] at e
  constructor
  · intro hi
    rw [ite_eq_left hi] at e
    linarith
  · intro hi
    rw [ite_eq_right hi] at e
    linarith

theorem endpoints (p : Schedule n) (c : ℝ) (hc : ConstantPairs (copy p) c) :
    p = full n ∨ p = hidden n := by
  suffices (c ≠ 1/2 → p = full n) ∧ (c ≠ 2/3 → p = hidden n) by
    by_cases h : c = 1/2
    · exact Or.inr (this.2 (by rw [h]; norm_num))
    · exact Or.inl (this.1 h)
  induction p with
  | start => exact ⟨fun _ => rfl, fun _ => rfl⟩
  | @step n p s ih =>
    have old : ConstantPairs (copy p) c := fun i j h =>
      (earlier p s i j).symm.trans (hc _ _ (by simpa using h))
    constructor
    · intro h
      have hs : s = Finset.univ := Finset.eq_univ_of_forall fun i =>
        by_contra fun hi => h ((pair_constraints p s c hc i).2 hi)
      rw [hs, (ih old).1 h, full]
    · intro h
      have hs : s = ∅ := Finset.eq_empty_iff_forall_notMem.mpr fun i hi =>
        h ((pair_constraints p s c hc i).1 hi)
      rw [hs, (ih old).2 h, hidden]

/-- Number choosing b, in any order. -/
def count (h : History n) (b : Bool) : ℕ := ∑ i, if b = h i then 1 else 0

theorem count_total (h : History n) : count h true + count h false = n := by
  unfold count
  rw [← Finset.sum_add_distrib]
  have one (i : Fin n) : (if true = h i then 1 else 0) + (if false = h i then 1 else 0) = 1 := by
    cases h i <;> simp
  simp_rw [one]
  simp

private theorem count_head (h : History (n+1)) (b : Bool) :
    count h b = (if b = h 0 then 1 else 0) + count (Fin.tail h) b := by
  unfold count
  rw [Fin.sum_univ_succ]
  rfl

private theorem ticket_full (h : History n) (b : Bool) :
    ticket Finset.univ h b = (1 + (count h b : ℝ)) / (2 + n) := by
  simp [ticket, hit, count]

/-- L634. The probability of a particular ordered path, without a binomial coefficient. -/
theorem full_mass (h : History n) :
    copy (full n) h =
      ((count h true).factorial : ℝ) * (count h false).factorial / (n+1).factorial := by
  induction n with
  | zero => simp [full, copy, count]
  | succ n ih =>
    rw [full, copy, ih, ticket_full, count_head h true, count_head h false,
        Nat.factorial_succ (n+1)]
    cases h 0 <;> simp only [Bool.true_eq_false, Bool.false_eq_true, ite_false, ite_true,
      zero_add, Nat.one_add, Nat.factorial_succ] <;> push_cast <;> rw [div_mul_div_comm] <;> ring

/-- Conditional on one common propensity, private draws are independent. -/
def iid (x : ℝ) (h : History n) : ℝ :=
  x ^ count h true * (1-x) ^ count h false

def judges (μ : Measure ℝ) (h : History n) : ℝ := ∫ x, iid x h ∂μ

def Shared (w : Law n) : Prop :=
  ∃ μ : Measure ℝ, IsProbabilityMeasure μ ∧ μ (Set.Icc 0 1) = 1 ∧ w = judges μ

private theorem binary_integral (a b : ℕ) :
    ∫ x : ℝ in (0 : ℝ)..1, x ^ a * (1-x) ^ b =
      (a.factorial : ℝ) * b.factorial / (a+b+1).factorial := by
  apply Complex.ofReal_inj.mp
  have e := Complex.betaIntegral_eq_Gamma_mul_div (a+1) (b+1)
    (by simp; positivity) (by simp; positivity)
  have d : (a : ℂ)+1+(b+1) = ((↑(a+b+1 : ℕ) : ℂ)+1) := by push_cast; ring
  rw [d, Complex.Gamma_nat_eq_factorial, Complex.Gamma_nat_eq_factorial,
      Complex.Gamma_nat_eq_factorial, Complex.betaIntegral] at e
  rw [← intervalIntegral.integral_ofReal]
  simpa only [add_sub_cancel_right, Complex.cpow_natCast, Complex.ofReal_mul,
    Complex.ofReal_div, Complex.ofReal_natCast, Complex.ofReal_pow, Complex.ofReal_sub,
    Complex.ofReal_one] using e

/-- L634. One uniform mixing distribution for every history and every group size. -/
theorem full_uniform (n : ℕ) :
    copy (full n) = judges (volume.restrict (Set.Ioc 0 1)) := by
  funext h
  unfold judges iid
  rw [← intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1), binary_integral,
      count_total, full_mass]

theorem hidden_fair (n : ℕ) :
    copy (hidden n) = judges (Measure.dirac (1/2)) := by
  funext h
  rw [judges, integral_dirac, iid, show (1:ℝ)-1/2 = 1/2 by norm_num, ← pow_add, count_total]
  induction n with
  | zero => simp [hidden, copy]
  | succ n ih => rw [hidden, copy, ih, pow_succ]; simp [ticket]

def SymmetricLaw (w : Law n) : Prop :=
  ∀ (σ : Equiv.Perm (Fin n)) (h : History n), w (h ∘ σ) = w h

theorem shared_symmetric {w : Law n} (hw : Shared w) : SymmetricLaw w := by
  obtain ⟨μ, _, _, rfl⟩ := hw
  intro σ h
  have hc (b : Bool) : count (h ∘ σ) b = count h b :=
    Equiv.sum_comp σ (fun i => if b = h i then 1 else 0)
  simp only [judges, iid, hc]

private theorem pair_perm {w : Law n} (hw : SymmetricLaw w) (σ : Equiv.Perm (Fin n))
    (i j : Fin n) : pair w (σ i) (σ j) = pair w i j := by
  refine Fintype.sum_equiv (σ.symm.arrowCongr (Equiv.refl Bool)) _ _ fun h => ?_
  change w h * hit (h (σ i)) (h (σ j)) = w (h ∘ σ) * hit (h (σ i)) (h (σ j))
  rw [hw]

/-- Symmetry is sufficient even without independence. -/
theorem constant_of_symmetric {w : Law n} (hw : SymmetricLaw w) :
    ∃ c, ConstantPairs w c := by
  by_cases ex : ∃ i j : Fin n, i ≠ j
  · obtain ⟨a,b,hab⟩ := ex
    refine ⟨pair w a b, fun i j hij => ?_⟩
    let σ := Equiv.swap a i
    have ha : σ a = i := Equiv.swap_apply_left a i
    have hne : i ≠ σ b := ha ▸ (show σ a ≠ σ b from σ.injective.ne hab)
    have h := pair_perm hw (σ.trans (Equiv.swap (σ b) j)) a b
    rwa [Equiv.trans_apply, Equiv.trans_apply, ha, Equiv.swap_apply_left,
      Equiv.swap_apply_of_ne_of_ne hne hij] at h
  · exact ⟨0, fun i j hij => (ex ⟨i,j,hij⟩).elim⟩

/-- L635. Equality of laws on ordered records for a fixed exogenous schedule. -/
theorem observational_equivalence (p : Schedule n) :
    Shared (copy p) ↔ p = full n ∨ p = hidden n := by
  constructor
  · intro h
    obtain ⟨c,hc⟩ := constant_of_symmetric (shared_symmetric h)
    exact endpoints p c hc
  · rintro (rfl|rfl)
    · refine ⟨volume.restrict (Set.Ioc 0 1), ?_, ?_, full_uniform n⟩
      · simp [isProbabilityMeasure_iff, Real.volume_Ioc]
      · rw [Measure.restrict_apply measurableSet_Icc,
          Set.inter_eq_self_of_subset_right Set.Ioc_subset_Icc_self]
        simp [Real.volume_Ioc]
    · refine ⟨Measure.dirac (1/2), inferInstance, ?_, hidden_fair n⟩
      norm_num [Measure.dirac_apply, Set.indicator]

/-- Give named voters uniformly random positions, independently of their pre-existing votes.
The input law can have arbitrary dependencies across people. -/
def shuffle (w : Law n) (h : History n) : ℝ :=
  (∑ σ : Equiv.Perm (Fin n), w (h ∘ σ)) / Fintype.card (Equiv.Perm (Fin n))

theorem shuffle_symmetric (w : Law n) : SymmetricLaw (shuffle w) := by
  intro σ h
  unfold shuffle
  exact congrArg (· / (Fintype.card (Equiv.Perm (Fin n)) : ℝ))
    (Equiv.sum_comp (Equiv.mulLeft σ) (fun τ => w (h ∘ τ)))

/-- L636. Under random assignment any fixed private votes, including heterogeneity,
can only match the copying law at a visibility endpoint. -/
theorem random_order (p : Schedule n) (w : Law n) (e : copy p = shuffle w) :
    p = full n ∨ p = hidden n := by
  obtain ⟨c,hc⟩ := constant_of_symmetric (shuffle_symmetric w)
  exact endpoints p c (e.symm ▸ hc)

theorem random_order_iff (p : Schedule n) :
    (∃ w : Law n, (∀ h, 0 ≤ w h) ∧ ∑ h, w h = 1 ∧ copy p = shuffle w) ↔
      p = full n ∨ p = hidden n := by
  constructor
  · rintro ⟨w, _, _, he⟩
    exact random_order p w he
  · intro hp
    have hs := shared_symmetric ((observational_equivalence p).mpr hp)
    refine ⟨copy p, fun h => (positive p h).le, total p, ?_⟩
    funext h
    have hn : (Fintype.card (Equiv.Perm (Fin n)) : ℝ) ≠ 0 := by positivity
    unfold SymmetricLaw at hs
    simp only [shuffle, hs, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    exact (mul_div_cancel_left₀ _ hn).symm

/-- L637. Each new voter sees only the immediate predecessor. -/
def chain : Schedule 3 := step (full 2) {0}

private theorem mixed_chain : ¬ (chain = full 3 ∨ chain = hidden 3) := by
  rintro (h|h)
  · exact (by decide : ({0} : Finset (Fin 2)) ≠ Finset.univ) (step.inj h).2
  · exact (by decide : ({0} : Finset (Fin 2)) ≠ ∅) (step.inj h).2

/-- A fair common signal. Voter 1 (middle) sees it perfectly.
The two endpoints independently follow that signal two times in three. -/
def expert (h : History 3) : ℝ :=
  ∑ b : Bool, (1/2 : ℝ) * hit (h 1) b *
    ((1 + hit (h 0) b)/3) * ((1 + hit (h 2) b)/3)

theorem chain_expert : copy chain = expert := by
  funext h
  simp [expert, chain, full, copy, ticket, Fin.tail_def,
    Fin.succ_zero_eq_one, Fin.succ_one_eq_two]
  cases h 0 <;> cases h 1 <;> cases h 2 <;> norm_num [hit]

theorem shuffled_chain_ne : copy chain ≠ shuffle expert :=
  fun e => mixed_chain (random_order chain expert e)

open scoped ENNReal

/-- L638. A single, preassigned mix for the tally comparison. -/
def blend (h : History 3) : ℝ := 7/9 * copy (full 3) h + 2/9 * copy (hidden 3) h

theorem blend_explicit :
    blend = judges ((7/9 : ℝ≥0∞) • (volume.restrict (Set.Ioc 0 1) : Measure ℝ) +
      (2/9 : ℝ≥0∞) • Measure.dirac (1/2)) := by
  let μ : Measure ℝ := volume.restrict (Set.Ioc 0 1)
  let ν : Measure ℝ := Measure.dirac (1/2)
  funext h
  have hμ : Integrable (fun x => iid x h) μ := by
    have hc : Continuous (fun x => iid x h) := by unfold iid; fun_prop
    exact (hc.integrableOn_Icc).mono_set Set.Ioc_subset_Icc_self
  have hν : Integrable (fun x => iid x h) ν := integrable_dirac (by finiteness)
  rw [blend, full_uniform, hidden_fair, judges, judges, judges,
    integral_add_measure (hμ.smul_measure (by finiteness)) (hν.smul_measure (by finiteness)),
    integral_smul_measure, integral_smul_measure]
  simp [ENNReal.toReal_div, μ, ν]

theorem blend_shared : Shared blend := by
  let μ : Measure ℝ := volume.restrict (Set.Ioc 0 1)
  let ν : Measure ℝ := Measure.dirac (1/2)
  have weights : (7/9 : ℝ≥0∞) + 2/9 = 1 := by
    rw [← ENNReal.toReal_eq_one_iff, ENNReal.toReal_add (by finiteness) (by finiteness)]
    norm_num [ENNReal.toReal_div]
  refine ⟨(7/9 : ℝ≥0∞) • μ + (2/9 : ℝ≥0∞) • ν, ?_, ?_, blend_explicit⟩
  · simpa [isProbabilityMeasure_iff, Measure.add_apply, Measure.smul_apply, μ, ν,
      Real.volume_Ioc] using weights
  · rw [Measure.add_apply, Measure.smul_apply, Measure.smul_apply]
    have hm : μ (Set.Icc 0 1) = 1 := by
      unfold μ
      rw [Measure.restrict_apply measurableSet_Icc,
        Set.inter_eq_self_of_subset_right Set.Ioc_subset_Icc_self]
      simp [Real.volume_Ioc]
    have hv : ν (Set.Icc 0 1) = 1 := by norm_num [ν, Measure.dirac_apply, Set.indicator]
    simpa [hm,hv] using weights

def tally (w : Law n) (k : ℕ) : ℝ := ∑ h, if count h true = k then w h else 0

theorem tally_exception :
    Shared blend ∧ tally (copy chain) = tally blend ∧ copy chain ≠ blend := by
  refine ⟨blend_shared, ?_, fun e => mixed_chain ((observational_equivalence chain).mp
    (e.symm ▸ blend_shared))⟩
  funext k
  simp only [tally, splitSum, Fintype.sum_unique, blend, chain, full, hidden, copy,
    Fin.tail_cons, Fin.cons_zero, ticket, Finset.sum_singleton, Fin.sum_univ_succ,
    count, Fin.cons_succ]
  norm_num [hit, Fin.sum_univ_succ]
  split_ifs <;> norm_num

/-- L639. The observer keeps the first vote even when the second voter cannot see it. -/
def second (w : Law 2) : ℝ := ∑ h, w h * hit true (h 0)

def disclosure (shown : Bool) : Law 2 :=
  if shown then copy (full 2) else copy (hidden 2)

def effect (arms : Bool → Law 2) : ℝ :=
  pair (arms true) 0 1 - pair (arms false) 0 1

theorem visibility_contrast (rival : Bool → Law 2) (fixed : rival true = rival false) :
    effect disclosure = 1/6 ∧ effect rival = 0 ∧
    second (disclosure true) = 1/2 ∧ second (disclosure false) = 1/2 := by
  simp only [effect, fixed, sub_self, disclosure, pair, second, splitSum,
    Fintype.sum_unique, full, hidden, copy, ticket]
  norm_num [hit]

/-! Post-review analyses of the three-person example. -/

def distance (p q : Law 3) : ℝ := (∑ h, |p h - q h|) / 2

/-- Centering the score puts every value in [-1/2,1/2]. -/
private def score (h : History 3) : ℝ :=
  (hit (h 0) (h 1) + hit (h 1) (h 2) - 2 * hit (h 0) (h 2)) / 3 + 1/6

private theorem score_mean (w : Law 3) (hw : SymmetricLaw w) (hn : ∑ h, w h = 1) :
    ∑ h, w h * score h = 1/6 := by
  obtain ⟨c, hc⟩ := constant_of_symmetric hw
  have e : ∑ h, w h * score h =
      (pair w 0 1 + pair w 1 2 - 2 * pair w 0 2) / 3 + (∑ h, w h) / 6 := by
    unfold pair
    rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib,
      Finset.sum_div, Finset.sum_div, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun h _ => by unfold score; ring
  rw [e, hn, hc 0 1 (by decide), hc 1 2 (by decide), hc 0 2 (by decide)]
  ring

/-- The shared mixture attains the lower bound over all exchangeable laws. -/
theorem nearest_blend :
    distance (copy chain) blend = 2/27 ∧
    ∀ w : Law 3, SymmetricLaw w → ∑ h, w h = 1 → 2/27 ≤ distance (copy chain) w := by
  constructor
  · simp only [distance, splitSum, Fintype.sum_unique, blend, chain, full, hidden, copy,
      Fin.tail_cons, Fin.cons_zero, ticket, Finset.sum_singleton, Fin.sum_univ_succ]
    norm_num [hit, Fin.sum_univ_succ]
  intro w hw hn
  have ec : ∑ h, copy chain h * score h = 13/54 := by
    simp only [splitSum, Fintype.sum_unique, score, chain, full, copy, ticket, Fin.tail_cons,
      Fin.cons_zero, Finset.sum_singleton, show (2 : Fin 3) = (1 : Fin 2).succ from rfl, Fin.cons_succ]
    norm_num [hit, Fin.sum_univ_succ]
  have le (h : History 3) :
      copy chain h * score h - w h * score h ≤ |copy chain h - w h| / 2 := by
    have bound : |score h| ≤ 1/2 := by
      unfold score
      cases h 0 <;> cases h 1 <;> cases h 2 <;> norm_num [hit]
    rw [← sub_mul]
    apply (le_abs_self _).trans
    rw [abs_mul, div_eq_mul_one_div]
    exact mul_le_mul_of_nonneg_left bound (abs_nonneg _)
  have h := Finset.sum_le_sum (s := Finset.univ) fun i _ => le i
  rw [Finset.sum_sub_distrib, ec, score_mean w hw hn, ← Finset.sum_div] at h
  unfold distance
  linarith

/-- Probability of a correct decision under equal prior odds. The classifier
outputs the probability of choosing copying on seeing each record. -/
def accuracy (d : History 3 → ℝ) : ℝ :=
  (∑ h, (copy chain h * d h + blend h * (1-d h))) / 2

theorem best_one_record :
    IsGreatest {a : ℝ | ∃ d : History 3 → ℝ, (∀ h, d h ∈ Set.Icc (0:ℝ) 1) ∧
      a = accuracy d} (29/54) := by
  let best (h : History 3) := if blend h ≤ copy chain h then (1 : ℝ) else 0
  have value : accuracy best = 29/54 := by
    simp only [accuracy, best, splitSum, Fintype.sum_unique, blend, chain, full, hidden, copy,
      Fin.tail_cons, Fin.cons_zero, ticket, Finset.sum_singleton, Fin.sum_univ_succ]
    norm_num [hit, Fin.sum_univ_succ]
  refine ⟨⟨best, fun h => ?_, value.symm⟩, ?_⟩
  · unfold best
    split <;> norm_num
  · rintro _ ⟨d, hd, rfl⟩
    rw [← value]
    unfold accuracy
    apply div_le_div_of_nonneg_right _ (by norm_num)
    refine Finset.sum_le_sum fun h _ => ?_
    unfold best
    split
    next he => nlinarith [(hd h).2]
    next he => nlinarith [(hd h).1]

end MimeticLab.Identification
