module

public import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

@[expose] public section

noncomputable section
namespace MimeticLab.MissingResponse

/-! L892. The four differences use disjoint pairs of arms. On each pair
the missing outcomes can independently move the retained contribution
by any amount from -m to m. No probability law for the missing values
is assumed. The statements concern sharp population bounds. -/

def lo (m x : ℝ) := (1-m)*x-m
def hi (m x : ℝ) := (1-m)*x+m
def Fits (m x y : ℝ) : Prop := lo m x ≤ y ∧ y ≤ hi m x

def Feasible (m a b c d z : ℝ) : Prop :=
  ∃ w x y v : ℝ, Fits m a w ∧ Fits m b x ∧ Fits m c y ∧ Fits m d v ∧ w*x-y*v = z

def cutoff (a b c d : ℝ) := (a*b-c*d) / (a*b-c*d+(a+b+c+d))
def lower (m a b c d : ℝ) := (1-m)*((1-m)*(a*b-c*d)-m*(a+b+c+d))

variable {a b c d m : ℝ}

structure Conditions (a b c d : ℝ) : Prop where
  ha : 0 ≤ a
  hb : 0 ≤ b
  hc : 0 ≤ c
  hd : 0 ≤ d
  ua : a ≤ 1
  ub : b ≤ 1
  uc : c ≤ 1
  ud : d ≤ 1
  pos : 0 < a*b-c*d

private theorem denom (h : Conditions a b c d) :
    0 < a*b-c*d+(a+b+c+d) :=
  add_pos_of_pos_of_nonneg h.pos (by linarith [h.ha, h.hb, h.hc, h.hd])

theorem cutoff_bounds (h : Conditions a b c d) :
    0 < cutoff a b c d ∧ cutoff a b c d < 1 := by
  refine ⟨div_pos h.pos (denom h), (div_lt_iff₀ (denom h)).2 ?_⟩
  have hcd := mul_nonneg h.hc h.hd
  have ha := mul_le_mul_of_nonneg_left h.ub h.ha
  linarith [h.pos, h.hb, h.hc, h.hd]

private theorem small (h : Conditions a b c d) (hm : m ≤ cutoff a b c d) :
    0 ≤ lo m a ∧ 0 ≤ lo m b := by
  have hx (x : ℝ) (hx0 : 0 ≤ x) (hx1 : a*b-c*d ≤ x*(a+b+c+d)) :
      0 ≤ lo m x := by
    have hq : cutoff a b c d * (1+x) ≤ x := by
      unfold cutoff
      rw [div_mul_eq_mul_div, div_le_iff₀ (denom h)]
      linarith
    have ht := mul_le_mul_of_nonneg_right hm (show 0 ≤ 1+x by linarith)
    unfold lo
    linarith
  have hcd := mul_nonneg h.hc h.hd
  constructor
  · apply hx a h.ha
    have hs : b ≤ a+b+c+d := by linarith [h.ha, h.hc, h.hd]
    linarith [mul_le_mul_of_nonneg_left hs h.ha]
  · apply hx b h.hb
    have hs : a ≤ a+b+c+d := by linarith [h.hb, h.hc, h.hd]
    linarith [mul_le_mul_of_nonneg_left hs h.hb]

private theorem product_upper {x y : ℝ} (hc : 0 ≤ c) (hd : 0 ≤ d)
    (hm : m ≤ 1) (hx : Fits m c x) (hy : Fits m d y) : x*y ≤ hi m c * hi m d := by
  have aux {s t : ℝ} (hs : 0 ≤ s) (ht : Fits m s t) : -hi m s ≤ t := by
    have hb := ht.1
    unfold lo at hb
    unfold hi
    linarith [mul_nonneg (sub_nonneg.mpr hm) hs]
  have eq := mul_nonneg (sub_nonneg.mpr hx.2) (sub_nonneg.mpr (aux hd hy))
  have eq' := mul_nonneg (sub_nonneg.mpr (aux hc hx)) (sub_nonneg.mpr hy.2)
  linarith

/-- Both attainment and the universal lower bound. Only the first two
lower endpoints must stay nonnegative. -/
theorem sharp (h : Conditions a b c d) (hm : 0 ≤ m) (ht : m ≤ cutoff a b c d) :
    Feasible m a b c d (lower m a b c d) ∧
    ∀ z, Feasible m a b c d z → lower m a b c d ≤ z := by
  have identity : lo m a * lo m b - hi m c * hi m d = lower m a b c d := by
    unfold lo hi lower
    ring
  have ord (x : ℝ) : lo m x ≤ hi m x := by
    unfold lo hi
    linarith
  constructor
  · exact ⟨_, _, _, _, ⟨le_rfl, ord a⟩, ⟨le_rfl, ord b⟩,
      ⟨ord c, le_rfl⟩, ⟨ord d, le_rfl⟩, identity⟩
  · rintro z ⟨w, x, y, v, hw, hx, hy, hv, rfl⟩
    obtain ⟨u, t⟩ := small h ht
    rw [← identity]
    exact sub_le_sub (mul_le_mul hw.1 hx.1 t (u.trans hw.1))
      (product_upper h.hc h.hd (ht.trans (cutoff_bounds h).2.le) hy hv)

private theorem expand {x y t : ℝ} (hx : 0 ≤ x) (ux : x ≤ 1) (ht : t ≤ m)
    (f : Fits t x y) : Fits m x y := by
  obtain ⟨l, r⟩ := f
  unfold Fits
  unfold lo hi at *
  constructor
  · linarith [mul_nonneg (sub_nonneg.mpr ht) hx]
  · linarith [mul_nonneg (sub_nonneg.mpr ht) (sub_nonneg.mpr ux)]

/-- The first zero is exact, and larger missing fractions preserve its
witness even when the minimizing corner changes. -/
theorem zero_iff (h : Conditions a b c d) (hm : 0 ≤ m ∧ m ≤ 1) :
    Feasible m a b c d 0 ↔ cutoff a b c d ≤ m := by
  obtain ⟨pos, lt⟩ := cutoff_bounds h
  constructor
  · intro f
    apply le_of_not_gt
    intro hlt
    have hs := (sharp h hm.1 hlt.le).2 0 f
    have ht := (lt_div_iff₀ (denom h)).1 hlt
    have hpos : 0 < (1-m)*(a*b-c*d)-m*(a+b+c+d) := by linarith
    exact (not_lt_of_ge hs) (mul_pos (sub_pos.mpr (hlt.trans lt)) hpos)
  · intro ht
    have eq : lower (cutoff a b c d) a b c d = 0 := by
      have cancel : cutoff a b c d * (a*b-c*d+(a+b+c+d)) = a*b-c*d :=
        div_mul_cancel₀ _ (denom h).ne'
      unfold lower
      exact mul_eq_zero.mpr (Or.inr (by linarith))
    obtain ⟨w,x,y,v,hw,hx,hy,hv,he⟩ := (sharp h pos.le le_rfl).1
    exact ⟨w,x,y,v,expand h.ha h.ua ht hw, expand h.hb h.ub ht hx,
      expand h.hc h.uc ht hy, expand h.hd h.ud ht hv, he.trans eq⟩

end MimeticLab.MissingResponse
end
