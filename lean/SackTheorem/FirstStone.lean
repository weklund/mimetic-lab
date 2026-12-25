module

public import SackTheorem.TippingPoint

/-!
M5, L8 and L9. One external change of target at round zero. The actor
then updates like everyone else. No permanent commitment or abstention.
See eval/models/first-stone.md for the interpretation of the two edits.
-/

@[expose] public section

namespace MimeticLab.SideTaking.FirstStone

open TippingPoint

variable {V : Type} [DecidableEq V] (g : Graph V)

/-- Set a's target to t once. The caller supplies a legal choice. -/
def redirect (s : V → V) (a t i : V) := if i = a then t else s i

theorem redirect_legal {s : V → V} {a t : V} (legal : Legal s) (ne : a ≠ t) :
    Legal (redirect s a t) := by
  intro i
  by_cases h : i = a
  · subst i
    simpa [redirect] using ne.symm
  · simpa [redirect, h] using legal i

/-- Both policies require a visible, unique positive leader to change targets. -/
def Copies (s next : V → V) : Prop :=
  ∀ i, next i ≠ s i → Leads g s i (next i)

theorem step_copies (s : V → V) : Copies g s (step g s) := by
  intro i
  unfold step
  cases h : winner g s i with
  | none => simp
  | some t =>
    by_cases e : t = i
    · simp [e]
    · simp only [ite_eq_right e]
      exact fun _ => (leader_iff g s i t).mp (majority_leads g h)

theorem lower_copies (s : V → V) (b : V) : Copies g s (lower g s b) := by
  intro i
  by_cases e : i = b
  · simp only [lower, ite_eq_left e]
    cases h : leader g s i with
    | none => simp
    | some t =>
      by_cases eq : t = i
      · simp [eq]
      · simp only [ite_eq_right eq]
        exact fun _ => (leader_iff g s i t).mp h
  · simpa only [lower, ite_eq_right e] using step_copies g s i

def Absent (s : V → V) (v : V) : Prop := ∀ i, s i ≠ v

theorem absent_next {s next : V → V} {v : V} (copy : Copies g s next)
    (none : Absent s v) : Absent next v := by
  intro i hi
  have lead := copy i (fun eq => none i (eq.symm.trans hi))
  rw [hi] at lead
  obtain ⟨j, _, hj⟩ := List.countP_pos_iff.mp lead.1
  exact none j (of_decide_eq_true hj)

theorem no_invention {s : V → V} {v : V} (none : Absent s v) (b : V) (n : Nat) :
    Absent (run g s n) v ∧ Absent (trajectory g s b n) v := by
  induction n with
  | zero => exact ⟨none, none⟩
  | succ n ih =>
    exact ⟨absent_next g (step_copies g _) ih.1, absent_next g (lower_copies g _ b) ih.2⟩

/-- The seed and its pendant neighbors. No other vertex can see one
of these leaves, so outside this set only the seed can supply a vote. -/
def Confined (s : V → V) (a v : V) : Prop :=
  ∀ i, s i = v → i = a ∨ g.nb i = [a]

theorem confined_next {s next : V → V} {a v : V} (copy : Copies g s next)
    (bound : Confined g s a v) : Confined g next a v := by
  intro i hi
  by_cases eq : i = a
  · exact Or.inl eq
  by_cases old : s i = v
  · exact bound i old
  have lead := copy i (fun same => old (same.symm.trans hi))
  rw [hi] at lead
  have only : ∀ j ∈ g.nb i, s j = v → j = a := by
    intro j hj hv
    rcases bound j hv with h | h
    · exact h
    · have mem := g.symmetric j i hj
      rw [h] at mem
      exact False.elim (eq (List.mem_singleton.mp mem))
  have few : votes (g.nb i) s v ≤ 1 := by
    apply Nat.le_trans _ (show [a].length ≤ 1 by simp)
    unfold votes
    rw [List.countP_eq_length_filter]
    apply List.Nodup.length_le_of_subset ((g.simple i).filter _)
    intro j hj
    obtain ⟨mem, yes⟩ := List.mem_filter.mp hj
    exact List.mem_singleton.mpr (only j mem (of_decide_eq_true yes))
  have allVotes := one_vote g lead few
  have pos := lead.1
  obtain ⟨j, h, hv⟩ := majority_from_one few (by omega)
  have ja := only j (by simp [h]) hv
  exact Or.inr (by rw [h, ja])

theorem first_stone {s : V → V} {v : V} (none : Absent s v) (a b : V) (n : Nat) :
    Confined g (run g (redirect s a v) n) a v ∧
    Confined g (trajectory g (redirect s a v) b n) a v := by
  have seed : Confined g (redirect s a v) a v := by
    intro i hi
    by_cases e : i = a
    · exact Or.inl e
    · exact False.elim (none i (by simpa [redirect, e] using hi))
  induction n with
  | zero => exact ⟨seed, seed⟩
  | succ n ih =>
    exact ⟨confined_next g (step_copies g _) ih.1, confined_next g (lower_copies g _ b) ih.2⟩

theorem first_stone_persists {s : V → V} {a v : V}
    (q : Quiet g (redirect s a v) v) (leaves : ∀ i, i ≠ a → i ≠ v → g.nb i = [a])
    (n : Nat) : Single (run g (redirect s a v) (n+1)) v := by
  have seed : run g (redirect s a v) n a = v ∧ Quiet g (run g (redirect s a v) n) v := by
    induction n with
    | zero => exact ⟨by simp [run, redirect], q⟩
    | succ k ih => exact ⟨supporter_stays g ih.2 ih.1, quiet_next g ih.2⟩
  intro i iv
  rw [run]
  by_cases ia : i = a
  · subst i
    exact supporter_stays g seed.2 seed.1
  · rw [leaf_step g (leaves i ia iv), seed.1, ite_eq_right (Ne.symm iv)]

/-- Quiet is needed only for the direction from shape to success.
The seed then stays, and every other eligible vertex follows in one step. -/
theorem first_stone_iff {s : V → V} {a v : V} (none : Absent s v)
    (q : Quiet g (redirect s a v) v) :
    (∃ n, Single (run g (redirect s a v) n) v) ↔
      ∀ i, i ≠ a → i ≠ v → g.nb i = [a] := by
  constructor
  · rintro ⟨n, hit⟩ i ia iv
    exact ((first_stone g none a a n).1 i (hit i iv)).resolve_left ia
  · intro leaves
    exact ⟨1, first_stone_persists g q leaves 0⟩

/-- A nonempty group which could resist every eligible outsider.
Its only initial supporter of v is d. This test uses the original state. -/
def Exposed (s : V → V) (d v : V) : Prop :=
  ∃ U : V → Bool, U d = true ∧ ∀ i, U i = true →
    i ≠ v ∧ (s i = v ↔ i = d) ∧
      2 * (g.nb i).countP (fun a => decide (a ≠ v) && !U a) ≤ (g.nb i).length

/-- If the unedited run reaches v, any new block must contain d.
Quiet is needed only to infer a block from failure of the edited run. -/
theorem withdrawal_iff {s : V → V} {d v r : V} (legal : Legal s) (backs : s d = v)
    (dr : d ≠ r) (rv : r ≠ v) (hit : ∃ n, Single (run g s n) v)
    (q : Quiet g (redirect s d r) v) :
    (¬ ∃ n, Single (run g (redirect s d r) n) v) ↔ Exposed g s d v := by
  have ok := redirect_legal legal dr
  constructor
  · intro failed
    obtain ⟨U, block⟩ : ∃ U, Block g (redirect s d r) v U :=
      Classical.byContradiction (fun free => failed ((cascade_iff g ok q).mpr free))
    have member : U d = true := by
      apply Classical.byContradiction
      intro outside
      obtain ⟨n, reached⟩ := hit
      apply block_prevents g legal (U := U) _ n reached
      refine ⟨block.1, ?_⟩
      intro i hi
      obtain ⟨iv, away, bound⟩ := block.2 i hi
      have id : i ≠ d := fun eq => outside (eq ▸ hi)
      exact ⟨iv, by simpa [redirect, id] using away, bound⟩
    refine ⟨U, member, ?_⟩
    intro i hi
    obtain ⟨iv, away, bound⟩ := block.2 i hi
    refine ⟨iv, ⟨?_, fun eq => eq.symm ▸ backs⟩, bound⟩
    intro yes
    by_cases id : i = d
    · exact id
    · exact False.elim (away (by simp [redirect, id, yes]))
  · rintro ⟨U, member, group⟩ ⟨n, reached⟩
    apply block_prevents g ok (U := U) _ n reached
    refine ⟨⟨d, member⟩, ?_⟩
    intro i hi
    obtain ⟨iv, only, bound⟩ := group i hi
    refine ⟨iv, ?_, bound⟩
    by_cases id : i = d
    · simpa [redirect, id] using rv
    · simpa [redirect, id] using mt only.mp id

/-- The withdrawing agent cannot see its own vote. At degree three or
higher, at most one neighbor (v itself) can fail to point to v. -/
theorem rejoins {s : V → V} {d v : V} (one : Single s v) (dv : d ≠ v)
    (deg : 3 ≤ (g.nb d).length) (r : V) : step g (redirect s d r) d = v := by
  let p (j : V) := decide (redirect s d r j = v)
  have few : (g.nb d).countP (fun j => ¬p j) ≤ 1 := by
    rw [List.countP_eq_length_filter]
    apply Nat.le_trans _ (show [v].length ≤ 1 by simp)
    apply List.Nodup.length_le_of_subset ((g.simple d).filter _)
    intro j hj
    obtain ⟨mem, no⟩ := List.mem_filter.mp hj
    have jd : j ≠ d := fun eq => g.irreflexive d (eq ▸ mem)
    apply List.mem_singleton.mpr
    apply Classical.byContradiction
    intro jv
    simp [p, redirect, jd, one j jv] at no
  have part := List.length_eq_countP_add_countP (l := g.nb d) p
  have win : winner g (redirect s d r) d = some v := by
    apply (winner_iff g _ d v).mpr
    change (g.nb d).length < 2 * (g.nb d).countP p
    omega
  simp [step, win, Ne.symm dv]

theorem two_votes {s : V → V} {d v i t : V} (dv : d ≠ v) (dm : d ∈ g.nb i)
    (vm : v ∈ g.nb i) (sd : s d = t) (sv : s v = t) : 2 ≤ votes (g.nb i) s t := by
  unfold votes
  rw [List.countP_eq_length_filter]
  apply List.Nodup.length_le_of_subset (by simp [dv] : [d,v].Nodup)
  simp [List.cons_subset, dm, vm, sd, sv]

/-- Outside v, a winning rival needs both possible sources of its votes.
The winner is counted before the self veto. -/
theorem rival_iff {s : V → V} {i d v r t : V} (one : Single s v)
    (dv : d ≠ v) (tv : t ≠ v) (deg : 3 ≤ (g.nb i).length) :
    winner g (redirect s d r) i = some t ↔
      (g.nb i).length = 3 ∧ d ∈ g.nb i ∧ v ∈ g.nb i ∧ r = t ∧ s v = t := by
  rw [winner_iff]
  let xs := (g.nb i).filter fun j => decide (redirect s d r j = t)
  have nd : xs.Nodup := (g.simple i).filter _
  have mem (j : V) : j ∈ xs ↔ j ∈ g.nb i ∧ redirect s d r j = t := by simp [xs]
  have only : ∀ j ∈ xs, j = d ∨ j = v := by
    intro j hj
    by_cases jd : j = d
    · exact Or.inl jd
    by_cases jv : j = v
    · exact Or.inr jv
    have h := ((mem j).mp hj).2
    simp [redirect, jd, one j jv, Ne.symm tv] at h
  have bound : xs.length ≤ [d,v].length := nd.length_le_of_subset (by
    intro j hj
    simpa using only j hj)
  have both : 2 ≤ xs.length → d ∈ xs ∧ v ∈ xs := by
    intro h
    have includeOne (x y : V) (covers : ∀ j ∈ xs, j = x ∨ j = y) : x ∈ xs := by
      apply Classical.byContradiction
      intro out
      have short : xs.length ≤ [y].length := nd.length_le_of_subset (by
        intro j hj
        exact List.mem_singleton.mpr ((covers j hj).resolve_left (fun e => out (e ▸ hj))))
      simp at short
      omega
    exact ⟨includeOne d v only, includeOne v d (fun j hj => (only j hj).symm)⟩
  unfold votes
  rw [List.countP_eq_length_filter]
  change (g.nb i).length < 2 * xs.length ↔ _
  simp at bound
  constructor
  · intro win
    obtain ⟨hd, hv⟩ := both (by omega)
    obtain ⟨dm, rd⟩ := (mem d).mp hd
    obtain ⟨vm, sv⟩ := (mem v).mp hv
    exact ⟨by omega, dm, vm, by simpa [redirect] using rd,
      by simpa [redirect, Ne.symm dv] using sv⟩
  · rintro ⟨three, dm, vm, rd, sv⟩
    have enough : 2 ≤ xs.length := by
      unfold xs
      rw [← List.countP_eq_length_filter]
      exact two_votes g (s := redirect s d r) (t := t) dv dm vm
        (by simp [redirect, rd]) (by simp [redirect, Ne.symm dv, sv])
    omega

/-- The only way to prevent exact one-round repair at minimum degree
three is a common neighbor that can copy the aligned pair. -/
def SharedRival (s : V → V) (d v r : V) : Prop :=
  s v = r ∧ ∃ i, i ≠ r ∧ (g.nb i).length = 3 ∧ d ∈ g.nb i ∧ v ∈ g.nb i

theorem repair_iff {s : V → V} {d v r : V} (one : Single s v) (dv : d ≠ v)
    (rv : r ≠ v) (deg : ∀ i, 3 ≤ (g.nb i).length) :
    step g (redirect s d r) = s ↔ ¬ SharedRival g s d v r := by
  constructor
  · rintro fixed ⟨align, i, ir, three, dm, vm⟩
    have win := (rival_iff g one dv rv (deg i) (r := r)).mpr ⟨three, dm, vm, rfl, align⟩
    have iv : i ≠ v := fun e => g.irreflexive i (e.symm ▸ vm)
    have hi := congrFun fixed i
    simp [step, win, Ne.symm ir, one i iv, rv] at hi
  · intro clear
    funext i
    by_cases id : i = d
    · subst i
      rw [rejoins g one dv (deg d), one d dv]
    have eq : redirect s d r i = s i := by simp [redirect, id]
    apply Classical.byContradiction
    intro changed
    obtain ⟨t, ti, old, win⟩ := (changed_iff g (redirect s d r) i).mp (by rwa [eq])
    have tv : t ≠ v := by
      by_cases iv : i = v
      · exact iv ▸ ti
      · rwa [eq, one i iv] at old
    obtain ⟨three, dm, vm, rt, sv⟩ :=
      (rival_iff g one dv tv (deg i)).mp ((winner_iff g _ i t).mpr win)
    subst t
    exact clear ⟨sv, i, Ne.symm ti, three, dm, vm⟩

theorem repair_four {s : V → V} {d v r : V} (one : Single s v) (dv : d ≠ v)
    (rv : r ≠ v) (deg : ∀ i, 4 ≤ (g.nb i).length) :
    step g (redirect s d r) = s := by
  apply (repair_iff g one dv rv (fun i => Nat.le_trans (by decide) (deg i))).mpr
  rintro ⟨_, i, _, h, _, _⟩
  have := deg i
  omega

/-- A degree-three neighbor of two supporters of r follows them,
provided the self veto does not apply. -/
theorem follows_pair {s : V → V} {d v i r : V} (dv : d ≠ v)
    (dm : d ∈ g.nb i) (vm : v ∈ g.nb i) (three : (g.nb i).length = 3)
    (ir : i ≠ r) (sd : s d = r) (sv : s v = r) : step g s i = r := by
  have enough := two_votes g dv dm vm sd sv
  have win : winner g s i = some r := (winner_iff g s i r).mpr (by omega)
  simp [step, win, Ne.symm ir]

/-- Permanent loss on a triangle. If the withdrawing actor and the other
eligible neighbor of v each have degree three, at least one targets r
at every round. Other vertices and their degrees are unrestricted. -/
theorem triangle_loss {s : V → V} {v d i r : V} (legal : Legal s) (one : Single s v)
    (align : s v = r) (dr : d ≠ r) (ir : i ≠ r) (edge : d ∈ g.nb i)
    (vd : v ∈ g.nb d) (vi : v ∈ g.nb i)
    (dd : (g.nb d).length = 3) (di : (g.nb i).length = 3) (n : Nat) :
    ¬ Single (run g (redirect s d r) n) v := by
  have dv : d ≠ v := fun e => g.irreflexive d (e.symm ▸ vd)
  have iv : i ≠ v := fun e => g.irreflexive i (e.symm ▸ vi)
  have rv : r ≠ v := align ▸ legal v
  have stable (k : Nat) : run g (redirect s d r) k v = r := by
    have ok : Legal (run g (redirect s d r) k) := by
      induction k with
      | zero => exact redirect_legal legal dr
      | succ k ih => exact step_legal g ih
    apply Classical.byContradiction
    intro other
    let t := run g (redirect s d r) k v
    have none : Absent (redirect s d r) t := by
      intro j
      by_cases jd : j = d
      · simpa [redirect, jd, t] using Ne.symm other
      by_cases jv : j = v
      · simpa [redirect, jd, jv, align, t, Ne.symm dv] using Ne.symm other
      · simpa [redirect, jd, one j jv, t] using Ne.symm (ok v)
    exact (no_invention g none d k).1 v rfl
  have pair : run g (redirect s d r) n d = r ∨ run g (redirect s d r) n i = r := by
    induction n with
    | zero => exact Or.inl (by simp [run, redirect])
    | succ k ih =>
      rcases ih with hd | hi
      · exact Or.inr (follows_pair g dv edge vi di ir hd (stable k))
      · exact Or.inl (follows_pair g iv (g.symmetric d i edge) vd dd dr hi (stable k))
  intro all
  rcases pair with hd | hi
  · exact rv (hd.symm.trans (all d dv))
  · exact rv (hi.symm.trans (all i iv))

/-- The L8 experiment with a legal external choice. Keep the stronger
algebraic lemmas above usable without redundant assumptions. -/
theorem legal_initiation {s : V → V} {a v : V} (legal : Legal s) (av : a ≠ v)
    (none : Absent s v) (q : Quiet g (redirect s a v) v) :
    Legal (redirect s a v) ∧
    ((∃ n, Single (run g (redirect s a v) n) v) ↔
      ∀ i, i ≠ a → i ≠ v → g.nb i = [a]) ∧
    ((∃ n, Single (run g (redirect s a v) n) v) →
      ∀ n, Single (run g (redirect s a v) (n+1)) v) := by
  have criterion := first_stone_iff g none q
  exact ⟨redirect_legal legal av, criterion,
    fun hit => first_stone_persists g q (criterion.mp hit)⟩

/-- The L9 experiment includes the legality of both the original
and redirected states and combines the degree-three and four results. -/
theorem legal_repair {s : V → V} {d v r : V} (legal : Legal s) (one : Single s v)
    (dv : d ≠ v) (dr : d ≠ r) (rv : r ≠ v) (deg : ∀ i, 3 ≤ (g.nb i).length) :
    Legal (redirect s d r) ∧
    (step g (redirect s d r) = s ↔ ¬ SharedRival g s d v r) ∧
    ((∀ i, 4 ≤ (g.nb i).length) → step g (redirect s d r) = s) :=
  ⟨redirect_legal legal dr, repair_iff g one dv rv deg, repair_four g one dv rv⟩

namespace Witness

def star : Graph (Fin 4) where
  all := [0,1,2,3]
  complete := by decide
  unique := by decide
  nb := fun i => if i = 1 then [0,2,3] else [1]
  simple := by decide
  irreflexive := by decide
  symmetric := by decide

def start (i : Fin 4) : Fin 4 := if i = 0 then 1 else if i = 2 then 3 else 2

theorem center_initiates :
    Legal start ∧ Absent start 0 ∧ Legal (redirect start 1 0) ∧
    Quiet star (redirect start 1 0) 0 ∧
    ∀ n, Single (run star (redirect start 1 0) (n+1)) 0 := by
  have q : Quiet star (redirect start 1 0) 0 := by unfold Quiet; decide
  refine ⟨by unfold Legal; decide, by unfold Absent; decide,
    by unfold Legal; decide, q, first_stone_persists star q ?_⟩
  decide

def unanimous (i : Fin 4) : Fin 4 := if i = 0 then 1 else 0

/-- The degree-three example starts at an actual fixed point. The
two edits differ only in which rival the withdrawing agent picks. -/
theorem three_is_sharp :
    Legal unanimous ∧ Single unanimous 0 ∧ step Example.clique unanimous = unanimous ∧
    (∀ i, (Example.clique.nb i).length = 3) ∧
    Legal (redirect unanimous 3 1) ∧ Legal (redirect unanimous 3 2) ∧
    step Example.clique (redirect unanimous 3 2) = unanimous ∧
    ∀ n, ¬ Single (run Example.clique (redirect unanimous 3 1) n) 0 := by
  have ok : Legal unanimous := by unfold Legal; decide
  have one : Single unanimous 0 := by unfold Single; decide
  refine ⟨ok, one, funext (by decide), by decide, by unfold Legal; decide,
    by unfold Legal; decide, funext (by decide), ?_⟩
  exact triangle_loss Example.clique (i := 2) ok one (by decide) (by decide)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)

end Witness
end MimeticLab.SideTaking.FirstStone
