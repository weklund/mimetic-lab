module

public import Mathlib.Data.Nat.Basic

/-!
L482. The pair about to leave has age six. A time-indexed response includes
the common future draws and route. It can see ages one, two, four and five.
-/

@[expose] public section

namespace MimeticLab.CrowdMemory

structure Roster (α : Type) where
  one : α
  two : α
  three : α
  four : α
  five : α
  six : α

abbrev Panel (α : Type) := α × α × α × α
abbrev Response (α : Type) := Nat → Panel α → α

variable {α : Type}

def read (x : Roster α) : Panel α := (x.one, x.two, x.four, x.five)

def step (f : Response α) (t : Nat) (x : Roster α) : Roster α :=
  ⟨f t (read x), x.one, x.two, x.three, x.four, x.five⟩

def run (f : Response α) (x : Roster α) : Nat → Roster α
  | 0 => x
  | n + 1 => step f n (run f x n)

def newestFive (x : Roster α) := (x.one, x.two, x.three, x.four, x.five)

theorem same_next_pair (f : Response α) (t : Nat) (x y : Roster α)
    (h : read x = read y) : (step f t x).one = (step f t y).one :=
  congrArg (f t) h

theorem same_step (f : Response α) (t : Nat) (x y : Roster α)
    (h : newestFive x = newestFive y) : step f t x = step f t y := by
  rcases x with ⟨a,b,c,d,e,g⟩
  rcases y with ⟨u,v,w,i,j,k⟩
  unfold newestFive at h
  cases h
  rfl

/-- Matching the newest five pairs makes every positive-time roster identical. -/
theorem same_future (f : Response α) (x y : Roster α)
    (h : newestFive x = newestFive y) (n : Nat) :
    run f x (n+1) = run f y (n+1) := by
  induction n with
  | zero => exact same_step f 0 x y h
  | succ n ih => exact congrArg (step f (n+1)) ih

-- In this binary example each coordinate counts a vote for the alternative.
-- A zero is an original vote. Both groups have the same count in the two rosters.
abbrev Pair := Nat × Nat

def totals (x : Roster Pair) : Pair :=
  (x.one.1 + x.two.1 + x.three.1 + x.four.1 + x.five.1 + x.six.1,
   x.one.2 + x.two.2 + x.three.2 + x.four.2 + x.five.2 + x.six.2)

def early : Roster Pair := ⟨(0,0),(0,0),(1,1),(0,0),(0,0),(0,0)⟩
def old : Roster Pair := ⟨(0,0),(0,0),(0,0),(0,0),(0,0),(1,1)⟩

/-- The third coordinate of the visible panel has age four. -/
def copyFourth : Response Pair := fun _ p => p.2.2.1

theorem hidden_witness :
    totals early = totals old ∧ read early = read old ∧
    (run copyFourth early 1).one = (run copyFourth old 1).one ∧
    (run copyFourth early 2).one ≠ (run copyFourth old 2).one :=
  ⟨rfl, rfl, rfl, by decide⟩

end MimeticLab.CrowdMemory
