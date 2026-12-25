module

public import Std

/-!
M4a, claims L1 and L3-L5. Synchronous, vertex-valued H1 with
the self veto. The graph lists each living vertex once. No abstentions,
removals, other transmission stages or changes to the graph during a run.
The initial pulse is a hypothetical intervention, external to H1.
The separate deletion bounds allow abstentions in a static snapshot.
See eval/models/side-taking.md for the experimental design and limits.
-/

@[expose] public section

namespace MimeticLab.SideTaking

structure Graph (V : Type) where
  all : List V
  complete : ∀ x, x ∈ all
  unique : all.Nodup
  nb : V → List V
  simple : ∀ x, (nb x).Nodup
  irreflexive : ∀ x, x ∉ nb x
  symmetric : ∀ x y, x ∈ nb y → y ∈ nb x

variable {V : Type} [DecidableEq V] (g : Graph V)

def votes (xs : List V) (s : V → V) (t : V) : Nat :=
  xs.countP fun a => decide (s a = t)

def winner (s : V → V) (i : V) : Option V :=
  g.all.find? fun t => decide ((g.nb i).length < 2 * votes (g.nb i) s t)

def step (s : V → V) (i : V) : V :=
  match winner g s i with
  | none => s i
  | some t => if t = i then s i else t

def localStep (s : V → V) (i j : V) : V :=
  if j = i then step g s j else s j

def run (s : V → V) : Nat → V → V
  | 0 => s
  | n+1 => step g (run s n)

def Legal (s : V → V) : Prop := ∀ i, s i ≠ i
def Single (s : V → V) (v : V) : Prop := ∀ i, i ≠ v → s i = v

theorem votes_disjoint (xs : List V) (s : V → V) {t u : V} (ne : t ≠ u) :
    votes xs s t + votes xs s u ≤ xs.length := by
  unfold votes
  induction xs with
  | nil => simp
  | cons a xs ih =>
    simp only [List.countP_cons, decide_eq_true_eq, List.length_cons]
    by_cases h : s a = t
    · rw [ite_eq_left h, ite_eq_right (show s a ≠ u from h ▸ ne)]
      omega
    · rw [ite_eq_right h]
      split <;> omega

theorem winner_iff (s : V → V) (i t : V) :
    winner g s i = some t ↔ (g.nb i).length < 2 * votes (g.nb i) s t := by
  constructor
  · intro h
    exact of_decide_eq_true (List.find?_some (p := fun a => decide ((g.nb i).length < 2 * votes (g.nb i) s a)) h)
  · intro ht
    cases hw : winner g s i with
    | none =>
      exact False.elim ((List.find?_eq_none.mp hw t (g.complete t)) (decide_eq_true ht))
    | some u =>
      have hu : (g.nb i).length < 2 * votes (g.nb i) s u :=
        of_decide_eq_true (List.find?_some (p := fun a => decide ((g.nb i).length < 2 * votes (g.nb i) s a)) hw)
      by_cases h : t = u
      · rw [h]
      · have := votes_disjoint (g.nb i) s h
        omega

theorem changed_iff (s : V → V) (i : V) :
    step g s i ≠ s i ↔ ∃ t, t ≠ i ∧ t ≠ s i ∧
      (g.nb i).length < 2 * votes (g.nb i) s t := by
  simp only [← winner_iff, step]
  cases winner g s i with
  | none => simp
  | some t => by_cases h : t = i <;> simp [h]

theorem step_legal {s : V → V} (hs : Legal s) : Legal (step g s) := by
  intro i
  unfold step
  split
  · exact hs i
  · split
    · exact hs i
    · assumption

theorem fixed_iff_local (s : V → V) :
    step g s = s ↔ ∀ i, localStep g s i = s := by
  constructor
  · intro h i
    funext j
    simp [localStep, h]
  · intro h
    funext i
    simpa [localStep] using congrFun (h i) i

theorem atMostOne {xs : List V} {s : V → V} {t : V} (nd : xs.Nodup)
    (only : ∀ a b, s a = t → s b = t → a = b) : votes xs s t ≤ 1 := by
  unfold votes
  induction xs with
  | nil => simp
  | cons a xs ih =>
    obtain ⟨ha,ht⟩ := List.nodup_cons.mp nd
    rw [List.countP_cons]
    by_cases h : s a = t
    · have hz : (xs.countP fun b => decide (s b = t)) = 0 := by
        apply List.countP_eq_zero.mpr
        intro b hb he
        exact ha ((only b a (of_decide_eq_true he) h) ▸ hb)
      simp [h,hz]
    · simpa [h] using ih ht

theorem majority_from_one {xs : List V} {s : V → V} {t : V}
    (few : votes xs s t ≤ 1) (win : xs.length < 2 * votes xs s t) :
    ∃ a, xs = [a] ∧ s a = t := by
  have pos : 0 < votes xs s t := by omega
  obtain ⟨a,ha,hat⟩ := List.countP_pos_iff.mp pos
  have len := List.length_pos_of_mem ha
  obtain ⟨b,hb⟩ := List.length_eq_one_iff.mp (show xs.length = 1 by omega)
  have eq : a = b := List.mem_singleton.mp (hb ▸ ha)
  exact ⟨a, by rw [eq,hb], of_decide_eq_true hat⟩

theorem leaf_step {s : V → V} {i a : V} (h : g.nb i = [a]) :
    step g s i = if s a = i then s i else s a := by
  have hw : winner g s i = some (s a) :=
    (winner_iff g s i (s a)).mpr (by simp [h,votes])
  simp [step,hw]

/-- T2, pointwise at a derangement. On the leaf the new target is given by leaf_step. -/
theorem derangement_change_iff {s : V → V} (inj : Function.Injective s) (i : V) :
    step g s i ≠ s i ↔ ∃ a, g.nb i = [a] ∧ s a ≠ i := by
  constructor
  · intro h
    obtain ⟨t,hti,_,win⟩ := (changed_iff g s i).mp h
    have few : votes (g.nb i) s t ≤ 1 :=
      atMostOne (g.simple i) (fun _ _ ha hb => inj (ha.trans hb.symm))
    obtain ⟨a,ha,hat⟩ := majority_from_one few win
    exact ⟨a,ha,hat.symm ▸ hti⟩
  · rintro ⟨a,ha,hn⟩
    rw [leaf_step g ha, ite_eq_right hn]
    intro eq
    apply g.irreflexive i
    rw [ha, inj eq]
    simp

def MinTwo : Prop := ∀ i, 2 ≤ (g.nb i).length

theorem derangement_fixed {s : V → V} (inj : Function.Injective s)
    (deg : MinTwo g) : step g s = s := by
  funext i
  apply Classical.byContradiction
  intro h
  obtain ⟨a,ha,_⟩ := (derangement_change_iff g inj i).mp h
  have := deg i
  simp [ha] at this

/-- Precise broader reading of T2. Any change requires a unique positive
plurality among *all* labels, then a veto on choosing oneself. A legal
unanimous choice by the only neighbor must be followed. -/
def PluralityRule (f : (V → V) → V → V) : Prop :=
  (∀ s i, f s i ≠ s i →
    f s i ≠ i ∧ 0 < votes (g.nb i) s (f s i) ∧
    ∀ t, t ≠ f s i → votes (g.nb i) s t < votes (g.nb i) s (f s i)) ∧
  ∀ s i a, g.nb i = [a] → s a ≠ i → f s i = s a

theorem plurality_derangement_iff {s : V → V} (inj : Function.Injective s)
    {f : (V → V) → V → V} (rule : PluralityRule g f) (i : V) :
    f s i ≠ s i ↔ ∃ a, g.nb i = [a] ∧ s a ≠ i := by
  constructor
  · intro change
    obtain ⟨ne,pos,uniq⟩ := rule.1 s i change
    have few : votes (g.nb i) s (f s i) ≤ 1 :=
      atMostOne (g.simple i) (fun _ _ ha hb => inj (ha.trans hb.symm))
    obtain ⟨a,_,hat⟩ := List.countP_pos_iff.mp pos
    have eq : s a = f s i := of_decide_eq_true hat
    have len : (g.nb i).length ≤ [a].length := by
      apply (g.simple i).length_le_of_subset
      intro b hb
      apply List.mem_singleton.mpr
      apply inj
      rw [eq]
      apply Classical.byContradiction
      intro other
      have more : 0 < votes (g.nb i) s (s b) :=
        List.countP_pos_iff.mpr ⟨b,hb,decide_eq_true rfl⟩
      have := uniq (s b) other
      omega
    simp only [List.length_cons,List.length_nil] at len
    obtain ⟨b,hs,hb⟩ := majority_from_one few (by omega)
    exact ⟨b,hs,hb.symm ▸ ne⟩
  · rintro ⟨a,ha,hn⟩
    rw [rule.2 s i a ha hn]
    intro eq
    apply g.irreflexive i
    rw [ha,inj eq]
    simp

/-- T1. Only a leaf attached to the victim could defect, and the veto
protects that leaf when it is the victim's own target. -/
theorem single_fixed_iff {s : V → V} {v : V} (legal : Legal s) (one : Single s v) :
    step g s = s ↔ ∀ i, g.nb i = [v] → i = s v := by
  constructor
  · intro fix i hi
    have hne : i ≠ v := by
      intro eq
      apply g.irreflexive i
      rw [hi,eq]
      simp
    have eql := congrFun fix i
    rw [leaf_step g hi,one i hne] at eql
    split at eql
    · exact Eq.symm (by assumption)
    · exact False.elim (legal v eql)
  · intro safe
    funext i
    apply Classical.byContradiction
    intro h
    obtain ⟨t,hti,hts,win⟩ := (changed_iff g s i).mp h
    have htv : t ≠ v := by
      by_cases h' : i = v
      · exact h' ▸ hti
      · rwa [one i h'] at hts
    have only : ∀ a, s a = t → a = v := by
      intro a ha
      apply Classical.byContradiction
      intro hn
      exact htv (ha.symm.trans (one a hn))
    have few : votes (g.nb i) s t ≤ 1 := atMostOne (g.simple i)
      (fun a b ha hb => (only a ha).trans (only b hb).symm)
    obtain ⟨a,ha,hat⟩ := majority_from_one few win
    rw [only a hat] at ha hat
    exact hti (hat.symm.trans (safe i ha).symm)

/-- A direct response to a public signal can overwrite some targets once.
The accused is ineligible. No ongoing commitment is imposed. -/
def pulse (s : V → V) (v : V) (responds : V → Bool) (i : V) : V :=
  if i ≠ v ∧ responds i then v else s i

/-- A different target has no strict local majority anywhere, initially.
Reversibility of the original update is retained. -/
def Quiet (s : V → V) (v : V) : Prop :=
  ∀ i t, t ≠ v → 2 * votes (g.nb i) s t ≤ (g.nb i).length

theorem pulse_legal {s : V → V} (legal : Legal s) (v : V) (p : V → Bool) :
    Legal (pulse s v p) := by
  intro i
  unfold pulse
  split
  · rename_i h
    exact Ne.symm h.1
  · exact legal i

theorem pulse_quiet {s : V → V} (inj : Function.Injective s)
    (deg : MinTwo g) (v : V) (p : V → Bool) : Quiet g (pulse s v p) v := by
  intro i t htv
  have old : ∀ a, pulse s v p a = t → s a = t := by
    intro a ha
    unfold pulse at ha
    split at ha
    · exact False.elim (htv ha.symm)
    · exact ha
  have few : votes (g.nb i) (pulse s v p) t ≤ 1 :=
    atMostOne (g.simple i) (fun a b ha hb => inj ((old a ha).trans (old b hb).symm))
  have := deg i
  omega

theorem step_cases {s : V → V} {v : V} (q : Quiet g s v) (i : V) :
    step g s i = s i ∨ step g s i = v := by
  unfold step
  cases hw : winner g s i with
  | none => exact Or.inl rfl
  | some t =>
    have ht := (winner_iff g s i t).mp hw
    by_cases h : t = v
    · simp only [h]
      split
      · exact Or.inl rfl
      · exact Or.inr rfl
    · have := q i t h
      omega

theorem supporter_stays {s : V → V} {v i : V} (q : Quiet g s v)
    (h : s i = v) : step g s i = v := by
  rcases step_cases g q i with h'|h'
  · exact h'.trans h
  · exact h'

theorem quiet_next {s : V → V} {v : V} (q : Quiet g s v) :
    Quiet g (step g s) v := by
  intro i t ne
  have mono : votes (g.nb i) (step g s) t ≤ votes (g.nb i) s t := by
    apply List.countP_mono_left
    intro a _ ha
    have hat : step g s a = t := of_decide_eq_true ha
    apply decide_eq_true
    rcases step_cases g q a with he|he
    · exact he.symm.trans hat
    · exact False.elim (ne (hat.symm.trans he))
  exact Nat.le_trans (Nat.mul_le_mul_left 2 mono) (q i t ne)

/-- A blocking set U initially contains only non-accusers other than v.
Even if everyone outside U except v accused v, U sees no strict majority.
The victim counts in the full degree but can never supply a vote for v. -/
def Block (s : V → V) (v : V) (U : V → Bool) : Prop :=
  (∃ i, U i = true) ∧ ∀ i, U i = true →
    i ≠ v ∧ s i ≠ v ∧
      2 * (g.nb i).countP (fun a => decide (a ≠ v) && !U a) ≤ (g.nb i).length

theorem block_next {s : V → V} {v : V} {U : V → Bool}
    (legal : Legal s) (h : Block g s v U) : Block g (step g s) v U := by
  refine ⟨h.1, ?_⟩
  intro i hi
  obtain ⟨ne,hold,small⟩ := h.2 i hi
  refine ⟨ne,?_,small⟩
  have bound : votes (g.nb i) s v ≤
      (g.nb i).countP (fun a => decide (a ≠ v) && !U a) := by
    apply List.countP_mono_left
    intro a _ ha
    have hv : s a = v := of_decide_eq_true ha
    have hav : a ≠ v := fun eq => legal a (hv.trans eq.symm)
    have hu : U a ≠ true := fun hh => (h.2 a hh).2.1 hv
    simp [hav,hu]
  intro eq
  unfold step at eq
  split at eq
  · exact hold eq
  · rename_i t hw
    split at eq
    · exact hold eq
    · subst t
      have := (winner_iff g s i v).mp hw
      omega

theorem block_forever {s : V → V} {v : V} {U : V → Bool}
    (legal : Legal s) (h : Block g s v U) (n : Nat) :
    Block g (run g s n) v U := by
  have both : Legal (run g s n) ∧ Block g (run g s n) v U := by
    induction n with
    | zero => exact ⟨legal,h⟩
    | succ n ih => exact ⟨step_legal g ih.1,block_next g ih.1 ih.2⟩
  exact both.2

/-- Necessary even when competing majorities are present. -/
theorem block_prevents {s : V → V} {v : V} {U : V → Bool}
    (legal : Legal s) (h : Block g s v U) (n : Nat) :
    ¬ Single (run g s n) v := by
  obtain ⟨i,hi⟩ := h.1
  obtain ⟨ne,hold,_⟩ := (block_forever g legal h n).2 i hi
  exact fun hs => hold (hs i ne)

theorem no_block_next {s : V → V} {v : V} (q : Quiet g s v)
    (free : ¬ ∃ U, Block g s v U) : ¬ ∃ U, Block g (step g s) v U := by
  rintro ⟨U,h⟩
  refine free ⟨U,h.1,?_⟩
  intro i hi
  obtain ⟨ne,hold,small⟩ := h.2 i hi
  exact ⟨ne,fun he => hold (supporter_stays g q he),small⟩

def leftOut (s : V → V) (v i : V) : Bool := decide (i ≠ v ∧ s i ≠ v)

theorem recruiting {s : V → V} {v : V}
    (free : ¬ ∃ U, Block g s v U) (unfinished : ¬ Single s v) :
    ∃ i, i ≠ v ∧ s i ≠ v ∧ step g s i = v := by
  apply Classical.byContradiction
  intro stalled
  apply free
  refine ⟨leftOut s v,?_,?_⟩
  · apply Classical.byContradiction
    intro empty
    apply unfinished
    intro i ne
    apply Classical.byContradiction
    intro h
    exact empty ⟨i,decide_eq_true ⟨ne,h⟩⟩
  · intro i hi
    obtain ⟨ne,hold⟩ := of_decide_eq_true hi
    refine ⟨ne,hold,?_⟩
    have bound : (g.nb i).countP (fun a => decide (a ≠ v) && !leftOut s v a)
        ≤ votes (g.nb i) s v := by
      apply List.countP_mono_left
      intro a _ h
      simp only [leftOut,Bool.and_eq_true,decide_eq_true_eq,Bool.not_eq_true',
        decide_eq_false_iff_not] at h
      exact decide_eq_true (Classical.byContradiction fun hn => h.2 ⟨h.1,hn⟩)
    by_cases wins : (g.nb i).length < 2 * votes (g.nb i) s v
    · have hw := (winner_iff g s i v).mpr wins
      exact False.elim (stalled ⟨i,ne,hold,by simp [step,hw,Ne.symm ne]⟩)
    · omega

def remaining (s : V → V) (v : V) := g.all.countP (leftOut s v)

theorem progress {s : V → V} {v : V} (q : Quiet g s v)
    (free : ¬ ∃ U, Block g s v U) (unfinished : ¬ Single s v) :
    remaining g (step g s) v < remaining g s v := by
  obtain ⟨i,ne,hold,adopts⟩ := recruiting g free unfinished
  have mono : ∀ xs : List V, xs.countP (leftOut (step g s) v) ≤ xs.countP (leftOut s v) := by
    intro xs
    apply List.countP_mono_left
    intro a _ ha
    obtain ⟨hav,haway⟩ := of_decide_eq_true ha
    exact decide_eq_true ⟨hav,fun eq => haway (supporter_stays g q eq)⟩
  obtain ⟨xs,ys,h⟩ := List.append_of_mem (g.complete i)
  unfold remaining
  have old : leftOut s v i = true := decide_eq_true ⟨ne,hold⟩
  have new : leftOut (step g s) v i = false := by simp [leftOut,adopts]
  simp only [h,List.countP_append,List.countP_cons,old,new,Bool.false_eq_true,
    ↓reduceIte]
  have := mono xs
  have := mono ys
  omega

theorem run_shift (s : V → V) (n : Nat) :
    run g (step g s) n = run g s (n+1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change step g (run g (step g s) n) = step g (run g s (n+1))
    rw [ih]

theorem reaches_by {s : V → V} {v : V} (q : Quiet g s v)
    (free : ¬ ∃ U, Block g s v U) (n : Nat) (hn : remaining g s v ≤ n) :
    Single (run g s n) v := by
  induction n generalizing s with
  | zero =>
    by_cases done : Single s v
    · exact done
    · have := progress g q free done
      omega
  | succ n ih =>
    rw [← run_shift]
    apply ih (quiet_next g q) (no_block_next g q free)
    by_cases done : Single s v
    · have hz : remaining g (step g s) v = 0 := by
        apply List.countP_eq_zero.mpr
        intro a _ ha
        obtain ⟨ne,hold⟩ := of_decide_eq_true ha
        exact hold (supporter_stays g q (done a ne))
      omega
    · have := progress g q free done
      omega

/-- Static criterion. The non-accusers cannot block if and only if
eventually every agent except v targets v. -/
theorem cascade_iff {s : V → V} {v : V} (legal : Legal s) (q : Quiet g s v) :
    (∃ n, Single (run g s n) v) ↔ ¬ ∃ U, Block g s v U := by
  constructor
  · rintro ⟨n,hs⟩ ⟨U,hu⟩
    exact block_prevents g legal hu n hs
  · intro free
    exact ⟨_,reaches_by g q free _ (Nat.le_refl _)⟩

theorem pulse_cascade_iff {s : V → V} (legal : Legal s) (inj : Function.Injective s)
    (deg : MinTwo g) (v : V) (p : V → Bool) :
    (∃ n, Single (run g (pulse s v p) n) v) ↔ ¬ ∃ U, Block g (pulse s v p) v U :=
  cascade_iff g (pulse_legal legal v p) (pulse_quiet g inj deg v p)


/-- If the direct response set is unobserved and unrestricted, a snapshot
at any chosen time is equally attainable with a different direct response
and *zero* social steps. The witness is time-specific. -/
theorem snapshot_equivalent {s : V → V} {v : V} (legal : Legal s)
    (p : V → Bool) (q : Quiet g (pulse s v p) v) (n : Nat) :
    ∃ p' : V → Bool, run g (pulse s v p) n = pulse s v p' := by
  have inv : ∀ k, Legal (run g (pulse s v p) k) ∧ Quiet g (run g (pulse s v p) k) v ∧
      ∀ i, run g (pulse s v p) k i = s i ∨ run g (pulse s v p) k i = v := by
    intro k
    induction k with
    | zero =>
      refine ⟨pulse_legal legal v p,q,?_⟩
      intro i
      simp only [run,pulse]
      split <;> simp
    | succ k ih =>
      refine ⟨step_legal g ih.1,quiet_next g ih.2.1,?_⟩
      intro i
      rw [run]
      rcases step_cases g ih.2.1 i with h|h
      · rw [h]
        exact ih.2.2 i
      · exact Or.inr h
  obtain ⟨hne,_,cases⟩ := inv n
  refine ⟨fun i => decide (run g (pulse s v p) n i = v),?_⟩
  funext i
  unfold pulse
  split
  · rename_i h
    exact of_decide_eq_true h.2
  · rename_i h
    rcases cases i with he|he
    · exact he
    · exact False.elim (h ⟨fun eq => hne i (he.trans eq.symm),decide_eq_true he⟩)

/-! Stage 6, separately. This snapshot allows abstention. The list g.all
enumerates the agents alive immediately before one removal. Count directed
arcs immediately after deletion and clearing, before any subsequent update. -/

def survives (s : V → Option V) (w i : V) : Bool :=
  decide (i ≠ w ∧ s i ≠ none ∧ s i ≠ some w)

def holdsOut (s : V → Option V) (v i : V) : Bool :=
  decide (i ≠ v ∧ s i ≠ some v)

def residual (s : V → Option V) (w : V) := g.all.countP (survives s w)
def holdouts (s : V → Option V) (v : V) := g.all.countP (holdsOut s v)

theorem residual_le (s : V → Option V) (v : V) :
    residual g s v ≤ holdouts g s v := by
  apply List.countP_mono_left
  intro a _ ha
  obtain ⟨ne,_,away⟩ := of_decide_eq_true ha
  exact decide_eq_true ⟨ne,away⟩

theorem single_clears {s : V → Option V} {v : V} (one : ∀ i, i ≠ v → s i = some v) :
    residual g s v = 0 := by
  apply List.countP_eq_zero.mpr
  intro a _ ha
  obtain ⟨ne,_,away⟩ := of_decide_eq_true ha
  exact away (one a ne)

/-- Distinct survivors still targeting v each witness a different hostile
dyad, irrespective of whether v reciprocates. -/
def aimed (s : V → Option V) (v w i : V) : Bool :=
  decide (i ≠ w ∧ i ≠ v ∧ s i = some v)

def star (s : V → Option V) (v w : V) := g.all.countP (aimed s v w)

theorem star_le (s : V → Option V) {v w : V} (ne : v ≠ w) :
    star g s v w ≤ residual g s w := by
  apply List.countP_mono_left
  intro a _ h
  obtain ⟨away,_,he⟩ := of_decide_eq_true h
  simp [survives,away,he,ne]

theorem cover (xs : List V) (s : V → Option V) (v w : V) :
    xs.length ≤ xs.countP (aimed s v w) + xs.countP (holdsOut s v) +
      votes xs id v + votes xs id w := by
  unfold votes
  induction xs with
  | nil => simp
  | cons a xs ih =>
    simp only [List.countP_cons, List.length_cons, id_eq, decide_eq_true_eq] at ih ⊢
    by_cases hv : a = v
    · rw [ite_eq_left hv]
      omega
    by_cases hw : a = w
    · rw [ite_eq_left hw]
      omega
    by_cases forV : s a = some v
    · have h : aimed s v w a = true := decide_eq_true ⟨hw,hv,forV⟩
      rw [ite_eq_left h]
      omega
    · have h : holdsOut s v a = true := decide_eq_true ⟨hv,forV⟩
      rw [ite_eq_left h]
      omega

theorem star_lower_bound (s : V → Option V) (v w : V) :
    g.all.length ≤ star g s v w + holdouts g s v + 2 := by
  have small : ∀ x, votes g.all id x ≤ 1 :=
    fun _ => atMostOne g.unique (fun _ _ ha hb => ha.trans hb.symm)
  have := cover g.all s v w
  have := small v
  have := small w
  unfold star holdouts
  omega

theorem control_lower_bound (s : V → Option V) {v w : V} (ne : v ≠ w) :
    g.all.length ≤ residual g s w + holdouts g s v + 2 := by
  have := star_lower_bound g s v w
  have := star_le g s ne
  omega

/-- A deletion advantage follows from concentration alone. -/
theorem deletion_advantage (s : V → Option V) {v w : V} (ne : v ≠ w)
    (concentrated : 2 * holdouts g s v + 2 < g.all.length) :
    residual g s v < residual g s w := by
  have := residual_le g s v
  have := control_lower_bound g s ne
  omega

/-! A paired intervention. Cycle 0-1-2-3-4-5-0 versus 0-1-3-2-4-5-0.
The same two direct respondents join the same prior accuser of 0.
The accused has the same neighbors. Only two edges are exchanged. -/
namespace Example

abbrev Agent := Fin 6

def neighbors (swap : Bool) (i : Agent) : List Agent :=
  match i.val with
  | 0 => [1,5]
  | 1 => if swap then [0,3] else [0,2]
  | 2 => if swap then [3,4] else [1,3]
  | 3 => if swap then [1,2] else [2,4]
  | 4 => if swap then [2,5] else [3,5]
  | _ => [4,0]

def network (swap : Bool) : Graph Agent where
  all := [0,1,2,3,4,5]
  complete := by decide
  unique := by decide
  nb := neighbors swap
  simple := by cases swap <;> decide
  irreflexive := by cases swap <;> decide
  symmetric := by cases swap <;> decide

def initial (i : Agent) := i + 1
def responds (i : Agent) : Bool := decide (i = 1 ∨ i = 3)
def start := pulse initial 0 responds

theorem paired : Legal initial ∧ Function.Injective initial ∧
    (∀ b, MinTwo (network b)) ∧
    (network false).nb 0 = (network true).nb 0 ∧
    remaining (network false) start 0 = 2 ∧
    Single (step (network false) start) 0 ∧
    step (network true) start = start ∧ ¬ Single start 0 := by
  refine ⟨?_,?_,?_,rfl,?_,?_,?_,?_⟩
  · unfold Legal
    decide
  · suffices ∀ i j, initial i = initial j → i = j from fun i j => this i j
    decide
  · unfold MinTwo
    decide
  · decide
  · unfold Single
    decide
  · funext i
    exact (by decide : ∀ a, step (network true) start a = start a) i
  · unfold Single
    decide

theorem visibility_contrast :
    Single (run (network false) start 1) 0 ∧
    ∀ n, ¬ Single (run (network true) start n) 0 := by
  obtain ⟨_,_,_,_,_,joins,stays,miss⟩ := paired
  refine ⟨joins,?_⟩
  intro n
  have h : run (network true) start n = start := by
    induction n with
    | zero => rfl
    | succ k ih => rw [run,ih,stays]
  rwa [h]

/-- Competing accusations on K4 allow a swap forever. At the start,
the only holdout is about to join, so it cannot form a block. -/
def clique : Graph (Fin 4) where
  all := [0,1,2,3]
  complete := by decide
  unique := by decide
  nb := fun i => [0,1,2,3].erase i
  simple := by decide
  irreflexive := by decide
  symmetric := by decide

def x (i : Fin 4) : Fin 4 := if i = 0 ∨ i = 3 then 1 else 0
def y (i : Fin 4) : Fin 4 := if i = 0 ∨ i = 2 then 1 else 0

theorem competing_majorities :
    Legal x ∧ ¬ Quiet clique x 0 ∧ (¬ ∃ U, Block clique x 0 U) ∧
    ∀ n, ¬ Single (run clique x n) 0 := by
  have legal : Legal x := by unfold Legal; decide
  have xy : step clique x = y :=
    funext (by decide : ∀ i, step clique x i = y i)
  have yx : step clique y = x :=
    funext (by decide : ∀ i, step clique y i = x i)
  refine ⟨legal,?_,?_,?_⟩
  · intro h
    exact (by decide : ¬ (2 * votes (clique.nb 2) x 1 ≤ (clique.nb 2).length))
      (h 2 1 (by decide))
  · rintro ⟨U,hu⟩
    obtain ⟨a,ha⟩ := hu.1
    obtain ⟨ne,hold,_⟩ := hu.2 a ha
    have stays := ((block_next clique legal hu).2 a ha).2.1
    rw [xy] at stays
    exact stays ((by decide : ∀ i, i ≠ 0 → x i ≠ 0 → y i = 0) a ne hold)
  · intro n
    have alt : run clique x n = x ∨ run clique x n = y := by
      induction n with
      | zero => exact Or.inl rfl
      | succ k ih =>
        rw [run]
        rcases ih with h|h
        · exact Or.inr (by rw [h,xy])
        · exact Or.inl (by rw [h,yx])
    rcases alt with h|h <;> rw [h] <;> unfold Single <;> decide

end Example

end MimeticLab.SideTaking
