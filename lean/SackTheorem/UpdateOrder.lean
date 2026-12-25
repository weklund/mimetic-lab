module

public import SackTheorem.FirstStone
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Data.Finset.Card
public import Mathlib.Data.Finset.Image
public import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
M5b, L10 to L12. Sequential H1 on the original finite graph, with
person-valued targets and the self veto. One activation per time step.
The bound counts changed votes, not elapsed turns.
-/

@[expose] public section

namespace MimeticLab.SideTaking.UpdateOrder

variable {V : Type} [DecidableEq V] (g : Graph V)

/-- Disagreements in row i, comparing a candidate choice with t. -/
def misses (t : V → V) (i x : V) : Nat :=
  (g.nb i).countP fun j => decide (t j ≠ x)

def cross (s t : V → V) : Nat :=
  ∑ i ∈ g.all.toFinset, misses g t i (s i)

/-- Every disagreeing edge occurs once from each end. -/
def discord (s : V → V) : Nat := cross g s s / 2

theorem misses_sum (t : V → V) (i x : V) :
    misses g t i x =
      ∑ j ∈ g.all.toFinset, if j ∈ g.nb i ∧ t j ≠ x then 1 else 0 := by
  unfold misses
  rw [List.countP_eq_length_filter, Finset.sum_boole, Nat.cast_id]
  rw [← List.toFinset_card_of_nodup (List.Nodup.filter _ (g.simple i))]
  congr 1
  ext j
  simp [g.complete j]

theorem cross_symm (s t : V → V) : cross g s t = cross g t s := by
  simp only [cross, misses_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  have h : i ∈ g.nb j ↔ j ∈ g.nb i := ⟨g.symmetric i j, g.symmetric j i⟩
  have e : t i ≠ s j ↔ s j ≠ t i := ne_comm
  simp only [h, e]

theorem misses_votes (s : V → V) (i x : V) :
    misses g s i x + votes (g.nb i) s x = (g.nb i).length := by
  simpa [votes, misses, Nat.add_comm] using
    (List.length_eq_countP_add_countP (l := g.nb i) (fun j => decide (s j = x))).symm

theorem local_change (s : V → V) (i : V) :
    localStep g s i ≠ s ↔ step g s i ≠ s i := by
  constructor
  · intro changed eq
    apply changed
    funext j
    by_cases h : j = i <;> simp [localStep, h, eq]
  · intro changed eq
    apply changed
    simpa [localStep] using congrFun eq i

/-- A strict majority beats the old target. Holding the other endpoint
fixed, changing i therefore removes at least one disagreement. -/
theorem row_drop {s : V → V} {i : V} (h : localStep g s i ≠ s) (t : V → V)
    (same : ∀ j ∈ g.nb i, t j = s j) :
    cross g (localStep g s i) t < cross g s t := by
  have lt := (FirstStone.step_copies g s i ((local_change g s i).mp h)).2 (s i)
    (Ne.symm ((local_change g s i).mp h))
  have row (x : V) : misses g t i x = misses g s i x := by
    rw [misses_sum, misses_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    by_cases m : j ∈ g.nb i
    · simp [m, same j m]
    · simp [m]
  have mem : i ∈ g.all.toFinset := List.mem_toFinset.mpr (g.complete i)
  have rest : ∑ j ∈ g.all.toFinset.erase i, misses g t j (localStep g s i j) =
      ∑ j ∈ g.all.toFinset.erase i, misses g t j (s j) := by
    refine Finset.sum_congr rfl fun j hj => ?_
    simp [localStep, (Finset.mem_erase.mp hj).1]
  unfold cross
  rw [← Finset.sum_erase_add _ _ mem, ← Finset.sum_erase_add _ (fun j => misses g t j (s j)) mem,
    rest, row, row, show localStep g s i i = step g s i by simp [localStep]]
  have newVotes := misses_votes g s i (step g s i)
  have := misses_votes g s i (s i)
  omega

theorem discord_drop {s : V → V} {i : V} (h : localStep g s i ≠ s) :
    discord g (localStep g s i) < discord g s := by
  have a := row_drop g h s (fun _ _ => rfl)
  have b := row_drop g h (localStep g s i) (by
    intro j hj
    have ne : j ≠ i := fun e => g.irreflexive i (e ▸ hj)
    simp [localStep, ne])
  rw [cross_symm g s (localStep g s i)] at b
  unfold discord
  omega

def serial (s : V → V) (σ : Nat → V) : Nat → V → V
  | 0 => s
  | n+1 => localStep g (serial s σ n) (σ n)

def Fair (σ : Nat → V) : Prop := ∀ i k, ∃ n ≥ k, σ n = i

def Settles (s : V → V) (σ : Nat → V) (t : V → V) : Prop :=
  ∃ k, ∀ n ≥ k, serial g s σ n = t

theorem serial_legal {s : V → V} (legal : Legal s) (σ : Nat → V) (n : Nat) :
    Legal (serial g s σ n) := by
  induction n with
  | zero => exact legal
  | succ n ih =>
    intro i
    by_cases eq : i = σ n
    · simpa only [serial, localStep, ite_eq_left eq] using step_legal g ih i
    · simpa only [serial, localStep, ite_eq_right eq] using ih i

def changes (s : V → V) (σ : Nat → V) : Nat → Nat
  | 0 => 0
  | n+1 => changes s σ n + if step g (serial g s σ n) (σ n) =
      serial g s σ n (σ n) then 0 else 1

/-- L10. Every finite prefix spends at most the initial disagreement budget. -/
theorem change_bound (s : V → V) (σ : Nat → V) (n : Nat) :
    changes g s σ n + discord g (serial g s σ n) ≤ discord g s := by
  induction n with
  | zero => simp [serial, changes]
  | succ n ih =>
    rw [changes, serial]
    by_cases e : step g (serial g s σ n) (σ n) = serial g s σ n (σ n)
    · have idle := Classical.byContradiction
        (fun h => ((local_change g (serial g s σ n) (σ n)).mp h) e)
      rw [ite_eq_left e, idle, Nat.add_zero]
      exact ih
    · have drop := discord_drop g ((local_change g _ _).mpr e)
      rw [ite_eq_right e]
      omega

theorem settles (s : V → V) (σ : Nat → V) : ∃ t, Settles g s σ t := by
  classical
  have existsD : ∃ d, ∃ n, discord g (serial g s σ n) = d := ⟨_, 0, rfl⟩
  obtain ⟨k,hk⟩ := Nat.find_spec existsD
  refine ⟨serial g s σ k, k, ?_⟩
  intro n hn
  induction n, hn using Nat.le_induction with
  | base => rfl
  | succ n _ ih =>
    rw [serial, ih]
    apply Classical.byContradiction
    intro changed
    have le := Nat.find_min' existsD
      (show ∃ m, discord g (serial g s σ m) = discord g (serial g s σ (n+1)) from ⟨_,rfl⟩)
    rw [serial, ih] at le
    have decrease := discord_drop g changed
    omega

theorem fair_fixed {s t : V → V} {σ : Nat → V} (fair : Fair σ)
    (done : Settles g s σ t) : step g t = t := by
  obtain ⟨k, stable⟩ := done
  apply (fixed_iff_local g t).mpr
  intro i
  obtain ⟨n, hn, e⟩ := fair i k
  have next := stable (n+1) (by omega)
  rwa [serial, stable n hn, e] at next

theorem fixed_run {s : V → V} (fixed : step g s = s) (σ : Nat → V) (n : Nat) :
    serial g s σ n = s := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [serial, ih]
    exact (fixed_iff_local g s).mp fixed _

theorem serial_tail (s : V → V) (σ : Nat → V) (n : Nat) :
    serial g s σ (n+1) = serial g (localStep g s (σ 0)) (fun k => σ (k+1)) n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [serial, ih, serial]

def prepend (i : V) (σ : Nat → V) : Nat → V
  | 0 => i
  | n+1 => σ n

omit [DecidableEq V] in
theorem prepend_fair {σ : Nat → V} (fair : Fair σ) (i : V) : Fair (prepend i σ) := by
  intro j k
  obtain ⟨n, hn, e⟩ := fair j k
  exact ⟨n+1, by omega, e⟩

theorem prepend_settles {s t : V → V} {σ : Nat → V} {i : V}
    (done : Settles g (localStep g s i) σ t) : Settles g s (prepend i σ) t := by
  obtain ⟨k, stable⟩ := done
  refine ⟨k+1, ?_⟩
  rintro (_ | n) hn
  · omega
  · rw [serial_tail]
    exact stable n (by omega)

/-- A cycle over the graph's complete list supplies a fair continuation. -/
def cycle (v : V) (n : Nat) := g.all[n % g.all.length]?.getD v

omit [DecidableEq V] in
theorem cycle_fair (v : V) : Fair (cycle g v) := by
  intro j k
  obtain ⟨i,hi,e⟩ := List.mem_iff_getElem.mp (g.complete j)
  have le := Nat.le_mul_of_pos_right k (show 0 < g.all.length by omega)
  refine ⟨i + g.all.length * k, by rw [Nat.mul_comm]; omega, ?_⟩
  simp [cycle, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hi, List.getElem?_eq_getElem hi, e]

/- L11 uses the same legal intervention and complete graph as M5. -/
namespace Clique

open FirstStone FirstStone.Witness Example

def edited := redirect unanimous 3 1
def switched (i : Fin 4) : Fin 4 := if i = 1 then 0 else 1

theorem two_victims :
    Legal unanimous ∧ Single unanimous 0 ∧ step clique unanimous = unanimous ∧
    Legal edited ∧
    ∃ σ τ, Fair σ ∧ Fair τ ∧ Settles clique edited σ unanimous ∧
      Settles clique edited τ switched ∧ Single switched 1 ∧
      ¬ Single switched 0 ∧ ¬ Single unanimous 1 := by
  have left : localStep clique edited 3 = unanimous := funext (by decide)
  have right : localStep clique edited 2 = switched := funext (by decide)
  have fixed : step clique switched = switched := funext (by decide)
  have old := three_is_sharp
  let tail := cycle clique 0
  have fair : Fair tail := cycle_fair clique 0
  refine ⟨old.1, old.2.1, old.2.2.1, old.2.2.2.2.1,
    prepend 3 tail, prepend 2 tail, prepend_fair fair 3, prepend_fair fair 2,
    prepend_settles clique ?_, prepend_settles clique ?_, by unfold Single; decide,
    by unfold Single; decide, by unfold Single; decide⟩
  · rw [left]
    exact ⟨0, fun n _ => fixed_run clique old.2.2.1 tail n⟩
  · rw [right]
    exact ⟨0, fun n _ => fixed_run clique fixed tail n⟩

end Clique

/- A post-census check of the three outcomes on the five-person tree G30. -/
namespace Fork

def tree : Graph (Fin 5) where
  all := [0,1,2,3,4]
  complete := by decide
  unique := by decide
  nb := fun i => if i = 0 then [4] else if i = 4 then [0,3] else
    if i = 3 then [1,2,4] else [3]
  simple := by decide
  irreflexive := by decide
  symmetric := by decide

def original (i : Fin 5) : Fin 5 := if i = 0 then 1 else 0
def start := FirstStone.redirect original 3 1
def rival (i : Fin 5) : Fin 5 := if i = 1 then 0 else 1
def divided (i : Fin 5) : Fin 5 := if i = 0 ∨ i = 4 then 1 else 0

theorem after_pair (a b : Fin 5) (t : Fin 5 → Fin 5)
    (reach : ∀ i, localStep tree (localStep tree start a) b i = t i)
    (fixed : ∀ i, step tree t i = t i) :
    ∃ σ, Fair σ ∧ Settles tree start σ t := by
  let tail := cycle tree 0
  refine ⟨prepend a (prepend b tail), prepend_fair (prepend_fair (cycle_fair tree 0) b) a,
    prepend_settles tree (prepend_settles tree ?_)⟩
  rw [funext reach]
  exact ⟨0, fun n _ => fixed_run tree (funext fixed) tail n⟩

theorem three_outcomes :
    Legal original ∧ Single original 0 ∧ step tree original = original ∧ Legal start ∧
    (∃ σ, Fair σ ∧ Settles tree start σ original) ∧
    (∃ σ, Fair σ ∧ Settles tree start σ rival) ∧ Single rival 1 ∧
    (∃ σ, Fair σ ∧ Settles tree start σ divided) ∧ (∀ v, ¬ Single divided v) := by
  refine ⟨by unfold Legal; decide, by unfold Single; decide, funext (by decide),
    by unfold Legal; decide, after_pair 3 2 original ?_ ?_, after_pair 2 4 rival ?_ ?_,
    by unfold Single; decide, after_pair 4 3 divided ?_ ?_, by unfold Single; decide⟩
  all_goals decide

end Fork

def fixedTest (s : V → V) : Bool := g.all.all fun i => decide (step g s i = s i)

theorem fixedTest_iff (s : V → V) : fixedTest g s = true ↔ step g s = s := by
  simp only [fixedTest, List.all_eq_true, decide_eq_true_eq]
  exact ⟨fun h => funext (fun i => h i (g.complete i)), fun h i _ => congrFun h i⟩

/-- Evaluate a predicate at every reachable fixed point. Branch only
on changes. Running out of fuel at a nonterminal is a rejection. -/
def check (p : (V → V) → Bool) (s : V → V) : Nat → Bool
  | 0 => fixedTest g s && p s
  | k+1 =>
    if fixedTest g s then p s else
      g.all.all fun i => if step g s i = s i then true else check p (localStep g s i) k

theorem check_fixed {s : V → V} (fixed : step g s = s) (p : (V → V) → Bool) (k : Nat) :
    check g p s k = p s := by
  have h := (fixedTest_iff g s).mpr fixed
  cases k <;> simp [check, h]

/-- Soundness for every finite path ending in a fixed point. Idle steps
are allowed anywhere, regardless of the fuel bound. -/
theorem check_path {p : (V → V) → Bool} {s : V → V} {k : Nat}
    (yes : check g p s k = true) (σ : Nat → V) (n : Nat)
    (fixed : step g (serial g s σ n) = serial g s σ n) :
    p (serial g s σ n) = true := by
  induction n generalizing s k σ with
  | zero =>
    rw [serial] at fixed ⊢
    rwa [check_fixed g fixed] at yes
  | succ n ih =>
    rw [serial_tail] at fixed ⊢
    by_cases eq : step g s (σ 0) = s (σ 0)
    · have idle : localStep g s (σ 0) = s := Classical.byContradiction
        (fun h => (local_change g _ _).mp h eq)
      rw [idle] at fixed ⊢
      exact ih yes _ fixed
    · have active : fixedTest g s ≠ true := fun h =>
        eq (congrFun ((fixedTest_iff g s).mp h) _)
      cases k with
      | zero => exact False.elim (active (Bool.and_eq_true_iff.mp yes).1)
      | succ k =>
        rw [check, ite_eq_right active] at yes
        have child := List.all_eq_true.mp yes (σ 0) (g.complete _)
        rw [ite_eq_right eq] at child
        exact ih child _ fixed

/-- Completeness. Every effective child can be taken first, and any
fair continuation after it gives a fair schedule from the parent. -/
theorem check_complete {p : (V → V) → Bool} {s : V → V} (v : V) (k : Nat)
    (bound : discord g s ≤ k)
    (all : ∀ σ, Fair σ → ∀ t, Settles g s σ t → p t = true) :
    check g p s k = true := by
  induction k generalizing s with
  | zero =>
    have fixed : step g s = s := by
      apply (fixed_iff_local g s).mpr
      intro i
      apply Classical.byContradiction
      intro changed
      have := discord_drop g changed
      omega
    rw [check_fixed g fixed]
    exact all _ (cycle_fair g v) s ⟨0, fun n _ => fixed_run g fixed _ n⟩
  | succ k ih =>
    by_cases done : fixedTest g s = true
    · have fixed := (fixedTest_iff g s).mp done
      rw [check_fixed g fixed]
      exact all _ (cycle_fair g v) s ⟨0, fun n _ => fixed_run g fixed _ n⟩
    rw [check, ite_eq_right done]
    apply List.all_eq_true.mpr
    intro i _
    by_cases e : step g s i = s i
    · simp [e]
    rw [ite_eq_right e]
    have := discord_drop g ((local_change g s i).mpr e)
    apply ih (by omega)
    intro σ fair t h
    exact all _ (prepend_fair fair i) t (prepend_settles g h)

def names (v : V) (s : V → V) : Bool :=
  g.all.all fun i => decide (i = v ∨ s i = v)

theorem names_iff (v : V) (s : V → V) : names g v s = true ↔ Single s v := by
  simp only [names, List.all_eq_true, decide_eq_true_eq]
  constructor
  · exact fun h i iv => (h i (g.complete i)).resolve_left iv
  · intro h i _
    exact or_iff_not_imp_left.mpr (h i)

/-- L12. The left side is executable. The right side ranges over
all fair schedules, including nonperiodic ones. -/
theorem robust_iff (s : V → V) (v : V) :
    check g (names g v) s (discord g s) = true ↔
    ∀ σ, Fair σ → ∃ k, ∀ n ≥ k, Single (serial g s σ n) v := by
  constructor
  · intro yes σ fair
    obtain ⟨t, done⟩ := settles g s σ
    have fixed := fair_fixed g fair done
    obtain ⟨k, stable⟩ := done
    have atK := stable k le_rfl
    have good := (names_iff g v _).mp (check_path g yes σ k (by rw [atK, fixed]))
    rw [atK] at good
    exact ⟨k, fun n hn => by rw [stable n hn]; exact good⟩
  · intro all
    apply check_complete g v _ le_rfl
    rintro σ fair t ⟨k, stable⟩
    obtain ⟨j, hit⟩ := all σ fair
    have good := hit (max j k) (le_max_left _ _)
    rw [stable _ (le_max_right j k)] at good
    exact (names_iff g v t).mpr good

/-- Under Quiet a local edit only removes votes for rivals. Every block
persists, and no new block appears. -/
theorem quiet_invariants {s : V → V} {v : V} (legal : Legal s) (q : Quiet g s v)
    (σ : Nat → V) (n : Nat) :
    Quiet g (serial g s σ n) v ∧
    ∀ U, Block g (serial g s σ n) v U ↔ Block g s v U := by
  induction n with
  | zero => exact ⟨q, fun _ => Iff.rfl⟩
  | succ n ih =>
    rw [serial]
    constructor
    · intro i t ne
      have mono : votes (g.nb i) (localStep g (serial g s σ n) (σ n)) t ≤
          votes (g.nb i) (serial g s σ n) t := by
        apply List.countP_mono_left
        intro a _ ha
        have hat : localStep g (serial g s σ n) (σ n) a = t := of_decide_eq_true ha
        apply decide_eq_true
        by_cases eq : a = σ n
        · rw [localStep, ite_eq_left eq] at hat
          rcases step_cases g ih.1 a with same | joins
          · exact same.symm.trans hat
          · exact False.elim (ne (hat.symm.trans joins))
        · simpa [localStep, eq] using hat
      exact Nat.le_trans (Nat.mul_le_mul_left 2 mono) (ih.1 i t ne)
    · intro U
      rw [← ih.2 U]
      constructor
      · intro b
        refine ⟨b.1, ?_⟩
        intro i hi
        obtain ⟨iv, hold, small⟩ := b.2 i hi
        refine ⟨iv, fun yes => hold ?_, small⟩
        unfold localStep
        split
        · exact supporter_stays g ih.1 yes
        · exact yes
      · intro b
        refine ⟨b.1, ?_⟩
        intro i hi
        unfold localStep
        split
        · exact (block_next g (serial_legal g legal σ n) b).2 i hi
        · exact b.2 i hi

/-- A structural shortcut for L12. With no rival majority, the same
static obstruction decides unanimity at v for each fair schedule. -/
theorem quiet_order_iff {s : V → V} {v : V} (legal : Legal s) (q : Quiet g s v)
    {σ : Nat → V} (fair : Fair σ) :
    (∃ k, ∀ n ≥ k, Single (serial g s σ n) v) ↔ ¬ ∃ U, Block g s v U := by
  constructor
  · rintro ⟨k, hits⟩ ⟨U, block⟩
    obtain ⟨i, hi⟩ := block.1
    obtain ⟨iv, hold, _⟩ := (((quiet_invariants g legal q σ k).2 U).mpr block).2 i hi
    exact hold (hits k le_rfl i iv)
  · intro free
    obtain ⟨t, done⟩ := settles g s σ
    have fixed := fair_fixed g fair done
    obtain ⟨k, stable⟩ := done
    refine ⟨k, ?_⟩
    intro n hn
    have noBlock : ¬ ∃ U, Block g (serial g s σ n) v U := by
      rintro ⟨U, block⟩
      exact free ⟨U, ((quiet_invariants g legal q σ n).2 U).mp block⟩
    apply Classical.byContradiction
    intro missed
    obtain ⟨i, _, away, joins⟩ := recruiting g noBlock missed
    rw [stable n hn, fixed] at joins
    exact away (by rw [stable n hn]; exact joins)

end MimeticLab.SideTaking.UpdateOrder
