module

/-!
C1, L87. A record may remember who taught a desire. The effective state
contains what can influence future effective states and observed ballots.
A draw can include a complete update order. No probability law is needed.
-/

@[expose] public section

namespace MimeticLab.SourceControl

variable {History State Draw Vote : Type}

/-- One update, with the ballot emitted during that update. -/
structure Process (History State Draw Vote : Type) where
  project : History → State
  advance : History → Draw → History
  ballot : History → Draw → Vote

/-- Both clauses are local. Neither presupposes equality of trajectories. -/
structure Blind (p : Process History State Draw Vote) : Prop where
  step : ∀ {x y}, p.project x = p.project y → ∀ u,
    p.project (p.advance x u) = p.project (p.advance y u)
  read : ∀ {x y}, p.project x = p.project y → ∀ u,
    p.ballot x u = p.ballot y u

variable (p : Process History State Draw Vote)

/-- History just before the zero-indexed update t. -/
def run (tape : Nat → Draw) (initial : History) : Nat → History
  | 0 => initial
  | t + 1 => p.advance (run tape initial t) (tape t)

def observe (tape : Nat → Draw) (initial : History) (t : Nat) : Vote :=
  p.ballot (run p tape initial t) (tape t)

theorem state_agreement (h : Blind p) (tape : Nat → Draw) {x y : History}
    (matched : p.project x = p.project y) (t : Nat) :
    p.project (run p tape x t) = p.project (run p tape y t) := by
  induction t with
  | zero => exact matched
  | succ t ih => exact h.step ih (tape t)

/-- A common tape gives pointwise equality, even for history-dependent
    bookkeeping outside the effective state. -/
theorem ballot_agreement (h : Blind p) (tape : Nat → Draw) {x y : History}
    (matched : p.project x = p.project y) (t : Nat) :
    observe p tape x t = observe p tape y t :=
  h.read (state_agreement p h tape matched t) (tape t)

/-- Pair within access conditions. Access itself can change state and the
    two conditions can even use different tapes. C1 uses the same one. -/
theorem zero_interaction (h : Blind p) (score : Vote → Int)
    (blocked shared : Nat → Draw) {ba bc sa sc : History}
    (b : p.project ba = p.project bc) (s : p.project sa = p.project sc) (t : Nat) :
    (score (observe p blocked ba t) - score (observe p blocked bc t)) -
    (score (observe p shared sa t) - score (observe p shared sc t)) = 0 := by
  rw [ballot_agreement p h blocked b, ballot_agreement p h shared s,
    Int.sub_self, Int.sub_self, Int.sub_self]

/-- A process on an effective state with an arbitrary auxiliary memory.
    Its ballots and next effective states use only the effective state. -/
def withMemory {Memory : Type} (next : State → Draw → State)
    (emit : State → Draw → Vote) (remember : State × Memory → Draw → Memory) :
    Process (State × Memory) State Draw Vote where
  project := Prod.fst
  advance x u := (next x.1 u, remember x u)
  ballot x u := emit x.1 u

theorem withMemory_blind {Memory : Type} (next : State → Draw → State)
    (emit : State → Draw → Vote) (remember : State × Memory → Draw → Memory) :
    Blind (withMemory next emit remember) where
  step h u := congrArg (fun s => next s u) h
  read h u := congrArg (fun s => emit s u) h

/-- Identical effective states forever do not protect a readout that
    consults a hidden source bit directly. -/
def leak : Process Bool Unit Unit Bool where
  project _ := ()
  advance x _ := x
  ballot x _ := x

theorem leak_witness :
    (∀ t, leak.project (run leak (fun _ => ()) true t) =
      leak.project (run leak (fun _ => ()) false t)) ∧
    observe leak (fun _ => ()) true 0 ≠ observe leak (fun _ => ()) false 0 := by
  exact ⟨fun _ => rfl, Bool.noConfusion⟩

end MimeticLab.SourceControl
