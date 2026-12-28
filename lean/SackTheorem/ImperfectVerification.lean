module

public import SackTheorem.RepeatedEvidence

@[expose] public section

noncomputable section
namespace MimeticLab.ImperfectVerification

open RepeatedEvidence

/-! I7, arm C. True is coordination, false is selective copying.
Z and A read the cue X. A shared uniform draw makes the probability of
two flips min(u,v), shifting both diagonal cells by min(u,v) - u*v.
With independent draws the correction is zero. -/

abbrev Law := Bool → Bool → Bool → Bool → ℝ

def sign (i j : Bool) : ℝ := if i = j then 1 else -1

def paired (s : Bool) (u v r : ℝ) : Law := fun z a d y =>
  ∑ x : Bool, (1/4 : ℝ) * (if y = d then align s x d else 1 - align s x d) *
    (flip u x z * flip v x a + sign z a * (r * (min u v - u*v)))

def moment (f : Bool → Bool → Bool → ℝ) (p : Law) : ℝ :=
  ∑ z : Bool, ∑ a : Bool, ∑ d : Bool, ∑ y : Bool, f z a y * p z a d y

def yz := moment (fun z _ y => sign y z)
def ya := moment (fun _ a y => sign y a)
def za := moment (fun z a _ => sign z a)
def clean (s : Bool) : ℝ := if s then 27/105 else 19/105

set_option maxHeartbeats 2000000 in
/-- L752. Signed agreements, summed over all sixteen observable cells. -/
theorem moments (s : Bool) (u v : ℝ) :
    yz (paired s u v 0) = clean s * (1-2*u) ∧
    ya (paired s u v 0) = clean s * (1-2*v) ∧
    za (paired s u v 0) = (1-2*u)*(1-2*v) := by
  cases s <;>
    norm_num [yz, ya, za, moment, Fintype.sum_bool, paired, align, RepeatedEvidence.flip, sign, clean] <;>
    (refine ⟨?_, ?_, ?_⟩ <;> ring)

theorem invariant (s : Bool) (u v : ℝ) :
    yz (paired s u v 0) * ya (paired s u v 0) =
      (clean s)^2 * za (paired s u v 0) := by
  obtain ⟨h, k, l⟩ := moments s u v
  rw [h, k, l]
  ring

/-- L753. Competing accounts may fit entirely different error rates.
The factor from the two measurements is nonzero below one half. -/
theorem identifies {s t : Bool} {u v u' v' : ℝ}
    (hu : u < 1/2) (hv : v < 1/2)
    (eq : paired s u v 0 = paired t u' v' 0) :
    s = t ∧ u = u' ∧ v = v' := by
  have nz : za (paired s u v 0) ≠ 0 := by
    rw [(moments s u v).2.2]
    exact mul_ne_zero (by linarith) (by linarith)
  have sq : (clean s)^2 = (clean t)^2 := by
    apply mul_right_cancel₀ nz
    rw [← invariant, eq, invariant]
  have same : s = t := by
    cases s <;> cases t <;> first | rfl | norm_num [clean] at sq
  subst t
  have pos : clean s ≠ 0 := by cases s <;> norm_num [clean]
  have z := congrArg yz eq
  have a := congrArg ya eq
  rw [(moments s u v).1, (moments s u' v').1] at z
  rw [(moments s u v).2.1, (moments s u' v').2.1] at a
  exact ⟨rfl, by linarith [mul_left_cancel₀ pos z], by linarith [mul_left_cancel₀ pos a]⟩

/-- L754. Both unlinked channels are instances of this one-channel law. -/
theorem unlinked (z : Bool) (dy : Bool × Bool) :
    record true (59/270) z dy = record false (1/10) z dy := by
  obtain ⟨d,y⟩ := dy
  cases z <;> cases d <;> cases y <;>
    norm_num [record, Fintype.sum_bool, RepeatedEvidence.flip, align]

set_option maxHeartbeats 1000000 in
/-- L754. Unknown partial sharing can defeat identification even with linkage. -/
theorem partial_sharing :
    paired true (59/270) (59/270) (5888/12449) =
      paired false (1/10) (1/10) 0 := by
  funext z a d y
  cases z <;> cases a <;> cases d <;> cases y <;>
    norm_num [paired, Fintype.sum_bool, RepeatedEvidence.flip, align, sign]

end MimeticLab.ImperfectVerification
