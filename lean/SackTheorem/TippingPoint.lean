module

public import SackTheorem.SideTaking

/-!
M4b, L6. One fixed actor a may follow any unique positive plurality.
All other actors retain H1. Count the self label before the veto.
The equivalence is about a specified victim v, with no abstentions.
-/

@[expose] public section

namespace MimeticLab.SideTaking.TippingPoint

variable {V : Type} [DecidableEq V] (g : Graph V)

def Leads (s : V → V) (i t : V) : Prop :=
  0 < votes (g.nb i) s t ∧
  ∀ u, u ≠ t → votes (g.nb i) s u < votes (g.nb i) s t

def test (s : V → V) (i t : V) : Bool :=
  decide (0 < votes (g.nb i) s t) &&
    g.all.all fun u => decide (u = t ∨ votes (g.nb i) s u < votes (g.nb i) s t)

def leader (s : V → V) (i : V) := g.all.find? (test g s i)

def lower (s : V → V) (a i : V) : V :=
  if i = a then
    match leader g s i with
    | none => s i
    | some t => if t = i then s i else t
  else step g s i

def trajectory (s : V → V) (a : V) : Nat → V → V
  | 0 => s
  | n+1 => lower g (trajectory s a n) a

theorem test_iff (s : V → V) (i t : V) : test g s i t = true ↔ Leads g s i t := by
  simp only [test, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, Leads]
  constructor
  · exact fun h => ⟨h.1, fun u ne => (h.2 u (g.complete u)).resolve_left ne⟩
  · rintro ⟨pos, beats⟩
    refine ⟨pos, ?_⟩
    intro u _
    by_cases h : u = t
    · exact Or.inl h
    · exact Or.inr (beats u h)

theorem leader_iff (s : V → V) (i t : V) :
    leader g s i = some t ↔ Leads g s i t := by
  have sound : ∀ u, leader g s i = some u → Leads g s i u :=
    fun u h => (test_iff g s i u).mp (List.find?_some (p := test g s i) h)
  refine ⟨sound t, ?_⟩
  intro ht
  cases h : leader g s i with
  | none =>
    exact False.elim ((List.find?_eq_none.mp h t (g.complete t)) ((test_iff g s i t).mpr ht))
  | some u =>
    by_cases ne : u = t
    · rw [ne]
    · exact False.elim (Nat.lt_asymm (ht.2 u ne) ((sound u h).2 t (Ne.symm ne)))

theorem majority_leads {s : V → V} {i t : V} (h : winner g s i = some t) :
    leader g s i = some t := by
  have win := (winner_iff g s i t).mp h
  apply (leader_iff g s i t).mpr
  refine ⟨by omega, ?_⟩
  intro u ne
  have := votes_disjoint (g.nb i) s ne
  omega

/-- A unique leader with only one vote would have to own every vote. -/
theorem one_vote {s : V → V} {i t : V} (h : Leads g s i t)
    (few : votes (g.nb i) s t ≤ 1) : votes (g.nb i) s t = (g.nb i).length := by
  apply List.countP_eq_length.mpr
  intro j hj
  apply decide_eq_true
  apply Classical.byContradiction
  intro ne
  have pos : 0 < votes (g.nb i) s (s j) :=
    List.countP_pos_iff.mpr ⟨j, hj, decide_eq_true rfl⟩
  have := h.2 (s j) ne
  omega

theorem at_least_two {s : V → V} {i t : V} (h : Leads g s i t)
    (deg : 2 ≤ (g.nb i).length) : 2 ≤ votes (g.nb i) s t := by
  by_cases few : votes (g.nb i) s t ≤ 1
  · exact (one_vote g h few).symm ▸ deg
  · omega

theorem small_step (s : V → V) {a : V} (deg : (g.nb a).length ≤ 3) :
    lower g s a = step g s := by
  funext i
  by_cases eq : i = a
  · subst i
    have same : leader g s a = winner g s a := by
      cases h : winner g s a with
      | some t => exact majority_leads g h
      | none =>
        cases hl : leader g s a with
        | none => rfl
        | some t =>
          have leads := (leader_iff g s a t).mp hl
          have pos := leads.1
          have win : (g.nb a).length < 2 * votes (g.nb a) s t := by
            by_cases few : votes (g.nb a) s t ≤ 1
            · have := one_vote g leads few
              omega
            · omega
          have := (winner_iff g s a t).mpr win
          simp [h] at this
    simp [lower, step, same]
    cases winner g s a <;> rfl
  · simp [lower, eq]

/-- No quietness or sparsity assumption is needed for the degree bound. -/
theorem small_trajectory (s : V → V) {a : V} (deg : (g.nb a).length ≤ 3) (n : Nat) :
    trajectory g s a n = run g s n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [trajectory, run, ih, small_step g _ deg]

/-- Rivals to v have at most one vote at a. Other neighborhoods only
need the earlier Quiet condition. -/
def Sparse (s : V → V) (a v : V) : Prop :=
  ∀ t, t ≠ v → votes (g.nb a) s t ≤ 1

def Opens (a v : V) (U : V → Bool) : Prop :=
  U a = true ∧ 2 ≤ (g.nb a).countP (fun j => decide (j ≠ v) && !U j)

theorem lower_legal {s : V → V} (legal : Legal s) (a : V) :
    Legal (lower g s a) := by
  intro i
  unfold lower
  split
  · split
    · exact legal i
    · split
      · exact legal i
      · assumption
  · exact step_legal g legal i

theorem moves {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (q : Quiet g s v) (sp : Sparse g s a v) (i : V) :
    lower g s a i = s i ∨ lower g s a i = v := by
  by_cases eq : i = a
  · subst i
    cases h : leader g s a with
    | none => simp [lower, h]
    | some t =>
      have two := at_least_two g ((leader_iff g s a t).mp h) deg
      have tv : t = v := by
        apply Classical.byContradiction
        intro ne
        have := sp t ne
        omega
      subst t
      simp only [lower, h, ↓reduceIte]
      split <;> simp
  · simpa [lower, eq] using step_cases g q i

theorem keep {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (q : Quiet g s v) (sp : Sparse g s a v) {i : V} (h : s i = v) :
    lower g s a i = v := by
  rcases moves g deg q sp i with e|e
  · exact e.trans h
  · exact e

theorem preserved {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (q : Quiet g s v) (sp : Sparse g s a v) :
    Quiet g (lower g s a) v ∧ Sparse g (lower g s a) a v := by
  have mono : ∀ i t, t ≠ v →
      votes (g.nb i) (lower g s a) t ≤ votes (g.nb i) s t := by
    intro i t ne
    apply List.countP_mono_left
    intro j _ hj
    have ht : lower g s a j = t := of_decide_eq_true hj
    rcases moves g deg q sp j with h|h
    · exact decide_eq_true (h.symm.trans ht)
    · exact False.elim (ne (ht.symm.trans h))
  exact ⟨fun i t ne => Nat.le_trans (Nat.mul_le_mul_left 2 (mono i t ne)) (q i t ne),
    fun t ne => Nat.le_trans (mono a t ne) (sp t ne)⟩

/-- Even with competing majorities, a block with too few eligible
outsiders at the selected actor cannot lose a member to v. -/
theorem block_survives {s : V → V} {a v : V} {U : V → Bool}
    (deg : 2 ≤ (g.nb a).length) (legal : Legal s) (b : Block g s v U)
    (shut : ¬ Opens g a v U) : Block g (lower g s a) v U := by
  refine ⟨b.1, ?_⟩
  intro i hi
  by_cases eq : i = a
  · subst i
    obtain ⟨ne, away, small⟩ := b.2 a hi
    refine ⟨ne, ?_, small⟩
    have bound : votes (g.nb a) s v ≤
        (g.nb a).countP (fun j => decide (j ≠ v) && !U j) := by
      apply List.countP_mono_left
      intro j _ hj
      have hv : s j = v := of_decide_eq_true hj
      have jv : j ≠ v := fun e => legal j (hv.trans e.symm)
      have out : U j ≠ true := fun hu => (b.2 j hu).2.1 hv
      simp [jv, out]
    intro adopted
    cases h : leader g s a with
    | none => exact away (by simpa [lower, h] using adopted)
    | some t =>
      by_cases self : t = a
      · exact away (by simpa [lower, h, self] using adopted)
      have tv : t = v := by simpa [lower, h, self] using adopted
      subst t
      exact shut ⟨hi, Nat.le_trans (at_least_two g ((leader_iff g s a v).mp h) deg) bound⟩
  · simpa [lower, eq] using (block_next g legal b).2 i hi

theorem opens_necessary {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (legal : Legal s) (hit : ∃ n, Single (trajectory g s a n) v) :
    ∀ U, Block g s v U → Opens g a v U := by
  intro U b
  apply Classical.byContradiction
  intro shut
  obtain ⟨n, h⟩ := hit
  have both : Legal (trajectory g s a n) ∧ Block g (trajectory g s a n) v U := by
    clear h
    induction n with
    | zero => exact ⟨legal, b⟩
    | succ n ih =>
      exact ⟨lower_legal g ih.1 a, block_survives g deg ih.1 ih.2 shut⟩
  obtain ⟨i, hi⟩ := b.1
  obtain ⟨ne, away, _⟩ := both.2.2 i hi
  exact away (h i ne)

theorem outside_le (s : V → V) (i v : V) :
    (g.nb i).countP (fun j => decide (j ≠ v) && !leftOut s v j) ≤ votes (g.nb i) s v := by
  apply List.countP_mono_left
  intro j _ hj
  simp only [leftOut, Bool.and_eq_true, decide_eq_true_eq, Bool.not_eq_true',
    decide_eq_false_iff_not] at hj
  exact decide_eq_true (Classical.byContradiction fun h => hj.2 ⟨hj.1, h⟩)

/-- If no ordinary voter can break the impasse, the current holdouts
themselves form an H1 block. Its outside votes must recruit a. -/
theorem recruit {s : V → V} {a v : V} (sp : Sparse g s a v)
    (openAll : ∀ U, Block g s v U → Opens g a v U) (unfinished : ¬ Single s v) :
    ∃ i, i ≠ v ∧ s i ≠ v ∧ lower g s a i = v := by
  apply Classical.byContradiction
  intro stalled
  have b : Block g s v (leftOut s v) := by
    constructor
    · apply Classical.byContradiction
      intro empty
      apply unfinished
      intro i ne
      apply Classical.byContradiction
      intro away
      exact empty ⟨i, decide_eq_true ⟨ne, away⟩⟩
    intro i hi
    obtain ⟨ne, away⟩ := of_decide_eq_true hi
    refine ⟨ne, away, ?_⟩
    have bound := outside_le g s i v
    by_cases win : (g.nb i).length < 2 * votes (g.nb i) s v
    · have hw := (winner_iff g s i v).mpr win
      have hl := majority_leads g hw
      apply False.elim
      apply stalled
      refine ⟨i, ne, away, ?_⟩
      unfold lower
      split <;> simp [step, hw, hl, Ne.symm ne]
    · omega
  obtain ⟨ha, enough⟩ := openAll _ b
  obtain ⟨ne, away⟩ := of_decide_eq_true ha
  have two := Nat.le_trans enough (outside_le g s a v)
  have hl : leader g s a = some v := by
    apply (leader_iff g s a v).mpr
    refine ⟨by omega, ?_⟩
    intro t ht
    have := sp t ht
    omega
  exact stalled ⟨a, ne, away, by simp [lower, hl, Ne.symm ne]⟩

theorem decreases {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (q : Quiet g s v) (sp : Sparse g s a v)
    (openAll : ∀ U, Block g s v U → Opens g a v U) (unfinished : ¬ Single s v) :
    remaining g (lower g s a) v < remaining g s v := by
  obtain ⟨i, ne, away, adopts⟩ := recruit g sp openAll unfinished
  have mono : ∀ xs : List V, xs.countP (leftOut (lower g s a) v) ≤ xs.countP (leftOut s v) := by
    intro xs
    apply List.countP_mono_left
    intro j _ hj
    obtain ⟨jv, hold⟩ := of_decide_eq_true hj
    exact decide_eq_true ⟨jv, fun eq => hold (keep g deg q sp eq)⟩
  obtain ⟨xs, ys, h⟩ := List.append_of_mem (g.complete i)
  unfold remaining
  have old : leftOut s v i = true := decide_eq_true ⟨ne, away⟩
  have new : leftOut (lower g s a) v i = false := by simp [leftOut, adopts]
  simp only [h, List.countP_append, List.countP_cons, old, new, Bool.false_eq_true, ↓reduceIte]
  have := mono xs
  have := mono ys
  omega

theorem shift (s : V → V) (a : V) (n : Nat) :
    trajectory g (lower g s a) a n = trajectory g s a (n+1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change lower g (trajectory g (lower g s a) a n) a =
      lower g (trajectory g s a (n+1)) a
    rw [ih]

theorem reaches {s : V → V} {a v : V} (deg : 2 ≤ (g.nb a).length)
    (q : Quiet g s v) (sp : Sparse g s a v)
    (openAll : ∀ U, Block g s v U → Opens g a v U)
    (n : Nat) (hn : remaining g s v ≤ n) :
    Single (trajectory g s a n) v := by
  induction n generalizing s with
  | zero =>
    by_cases done : Single s v
    · exact done
    · have := decreases g deg q sp openAll done
      omega
  | succ n ih =>
    rw [← shift]
    obtain ⟨q', sp'⟩ := preserved g deg q sp
    apply ih q' sp'
    · intro U b
      apply openAll
      refine ⟨b.1, ?_⟩
      intro i hi
      obtain ⟨ne, away, small⟩ := b.2 i hi
      exact ⟨ne, fun eq => away (keep g deg q sp eq), small⟩
    · by_cases done : Single s v
      · have hz : remaining g (lower g s a) v = 0 := by
          apply List.countP_eq_zero.mpr
          intro i _ hi
          obtain ⟨ne, away⟩ := of_decide_eq_true hi
          exact away (keep g deg q sp (done i ne))
        omega
      · have := decreases g deg q sp openAll done
        omega

/-- A pivot for a named v, without enumerating either orbit.
The first conjunct rules out even a transient H1 hit. The other
requires all eligible actors to target v at every sufficiently late step. -/
theorem tipping_iff {s : V → V} {a v : V} (legal : Legal s)
    (deg : 2 ≤ (g.nb a).length) (q : Quiet g s v) (sp : Sparse g s a v) :
    ((¬ ∃ n, Single (run g s n) v) ∧
      (∃ k, ∀ n, k ≤ n → Single (trajectory g s a n) v)) ↔
    ((∃ U, Block g s v U) ∧ ∀ U, Block g s v U → Opens g a v U) := by
  constructor
  · rintro ⟨miss, k, hits⟩
    refine ⟨?_, opens_necessary g deg legal ⟨k, hits k (Nat.le_refl _)⟩⟩
    apply Classical.byContradiction
    intro free
    exact miss ((cascade_iff g legal q).mpr free)
  · rintro ⟨⟨U, b⟩, openAll⟩
    refine ⟨?_, remaining g s v, reaches g deg q sp openAll⟩
    rintro ⟨n, hit⟩
    exact block_prevents g legal b n hit

/-- A single intervention on a derangement supplies both vote
hypotheses on a graph of minimum degree two. -/
theorem pulse_tipping_iff {s : V → V} (legal : Legal s) (inj : Function.Injective s)
    (deg : MinTwo g) (a v : V) (p : V → Bool) :
    ((¬ ∃ n, Single (run g (pulse s v p) n) v) ∧
      (∃ k, ∀ n, k ≤ n → Single (trajectory g (pulse s v p) a n) v)) ↔
    ((∃ U, Block g (pulse s v p) v U) ∧
      ∀ U, Block g (pulse s v p) v U → Opens g a v U) := by
  apply tipping_iff g (pulse_legal legal v p) (deg a) (pulse_quiet g inj deg v p)
  intro t ne
  have old : ∀ i, pulse s v p i = t → s i = t := by
    intro i h
    unfold pulse at h
    split at h
    · exact False.elim (ne h.symm)
    · exact h
  exact atMostOne (g.simple a) (fun i j hi hj => inj ((old i hi).trans (old j hj).symm))

/-- Any actual discrepancy at degree four has exactly two votes for
the adopted label, and at most one for every other label. -/
theorem boundary {s : V → V} {a : V} (deg : (g.nb a).length = 4)
    (diff : lower g s a a ≠ step g s a) :
    ∃ t, lower g s a a = t ∧ votes (g.nb a) s t = 2 ∧
      ∀ u, u ≠ t → votes (g.nb a) s u ≤ 1 := by
  have empty : winner g s a = none := by
    cases hw : winner g s a with
    | none => rfl
    | some t =>
      have hl := majority_leads g hw
      exact False.elim (diff (by simp [lower, step, hl, hw]))
  cases hl : leader g s a with
  | none => exact False.elim (diff (by simp [lower, step, hl, empty]))
  | some t =>
    have leads := (leader_iff g s a t).mp hl
    have two := at_least_two g leads (by omega)
    have weak : ¬ (g.nb a).length < 2 * votes (g.nb a) s t := by
      intro win
      have := (winner_iff g s a t).mpr win
      simp [empty] at this
    have ne : t ≠ a := by
      intro self
      exact diff (by simp [lower, step, hl, empty, self])
    refine ⟨t, by simp [lower, hl, ne], by omega, ?_⟩
    intro u hu
    have := leads.2 u hu
    omega

namespace Wheel

abbrev Person := Fin 5

def neighbors (i : Person) : List Person :=
  match i.val with
  | 0 => [1,2,4]
  | 1 => [0,2,3,4]
  | 2 => [0,1,3]
  | 3 => [1,2,4]
  | _ => [0,1,3]

def wheel : Graph Person where
  all := [0,1,2,3,4]
  complete := by decide
  unique := by decide
  nb := neighbors
  simple := by decide
  irreflexive := by decide
  symmetric := by decide

def start (i : Person) : Person := if i = 3 then 0 else i + 1

theorem setup : Legal start ∧ Quiet wheel start 0 ∧ Sparse wheel start 1 0 ∧
    (wheel.nb 1).length = 4 ∧ step wheel start = start ∧ ¬ Single start 0 := by
  refine ⟨?_, ?_, ?_, rfl, ?_, ?_⟩
  · unfold Legal
    decide
  · unfold Quiet
    decide
  · unfold Sparse
    decide
  · exact funext (by decide : ∀ i, step wheel start i = start i)
  · unfold Single
    decide

theorem wheel_tips :
    (∀ n, run wheel start n = start) ∧
    (∀ a, a ≠ 1 → ∀ n, trajectory wheel start a n = start) ∧
    (¬ Single (trajectory wheel start 1 1) 0) ∧
    (∀ n, 2 ≤ n → Single (trajectory wheel start 1 n) 0) := by
  have fix := setup.2.2.2.2.1
  have baseline : ∀ n, run wheel start n = start := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => rw [run, ih, fix]
  refine ⟨baseline, ?_, ?_, ?_⟩
  · intro a ne n
    have deg : ∀ i, i ≠ 1 → (wheel.nb i).length ≤ 3 := by decide
    rw [small_trajectory wheel start (deg a ne), baseline]
  · unfold Single
    decide
  · have done : Single (trajectory wheel start 1 2) 0 := by unfold Single; decide
    have stable : trajectory wheel start 1 3 = trajectory wheel start 1 2 :=
      funext (by decide : ∀ i, trajectory wheel start 1 3 i = trajectory wheel start 1 2 i)
    intro n hn
    have eq : ∀ k, trajectory wheel start 1 (2 + k) = trajectory wheel start 1 2 := by
      intro k
      induction k with
      | zero => rfl
      | succ k ih => rw [Nat.add_succ, trajectory, ih]; exact stable
    obtain ⟨k, hk⟩ := Nat.le.dest hn
    rwa [← hk, eq]

end Wheel

end MimeticLab.SideTaking.TippingPoint
