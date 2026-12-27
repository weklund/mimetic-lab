module

public import SackTheorem.CrowdMemory

/-!
L558. Local step 0 casts the pair at tick 48. Both older slots route
the same way, so exchanging their contributions preserves each input.
-/

@[expose] public section

namespace MimeticLab.Timing

open CrowdMemory

abbrev Votes := Int × Int

structure Route where
  first : Bool
  second : Bool
  older : Bool

def route (cross : Bool) (p : Votes) : Votes :=
  if cross then (p.2, p.1) else p

def lead (r : Route) (p : Panel Votes) : Votes :=
  let a := route r.first p.1
  let b := route r.second p.2.1
  let c := route r.older p.2.2.1
  let d := route r.older p.2.2.2
  (a.1 + b.1 + (c.1 + d.1), a.2 + b.2 + (c.2 + d.2))

theorem exchange (r : Route) (a b c d : Votes) :
    lead r (a,b,c,d) = lead r (a,b,d,c) := by
  unfold lead
  dsimp only
  rw [Int.add_comm (route r.older c).1 (route r.older d).1,
      Int.add_comm (route r.older c).2 (route r.older d).2]

def swap (x : Roster Votes) : Roster Votes :=
  { x with three := x.four, four := x.three }

/-- The shared function incorporates the private inputs and vote draws at each tick. -/
def controlled (r : Route) (f : Nat → Votes → Votes) (u v : Votes) : Response Votes
  | 0, _ => u
  | 2, _ => v
  | n, p => f n (lead r p)

variable (r : Route) (f : Nat → Votes → Votes) (u v : Votes) (x : Roster Votes)

theorem free_pair_49 :
    (run (controlled r f u v) x 2).one =
    (run (controlled r f u v) (swap x) 2).one :=
  congrArg (f 1) (exchange r u x.one x.three x.four)

theorem retained_50 :
    newestFive (run (controlled r f u v) x 3) =
    newestFive (run (controlled r f u v) (swap x) 3) :=
  congrArg (fun z => (v,z,u,x.one,x.two)) (free_pair_49 r f u v x)

theorem roster_51 :
    run (controlled r f u v) x 4 = run (controlled r f u v) (swap x) 4 :=
  same_step (controlled r f u v) 3 _ _ (retained_50 r f u v x)

/-- The complete rosters agree at tick 51 + n with the original clock. -/
theorem from_51 (n : Nat) :
    run (controlled r f u v) x (4+n) =
    run (controlled r f u v) (swap x) (4+n) := by
  induction n with
  | zero => exact roster_51 r f u v x
  | succ n ih => exact congrArg (step (controlled r f u v) (4+n)) ih

end MimeticLab.Timing
