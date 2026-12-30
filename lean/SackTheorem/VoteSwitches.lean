module

public import Mathlib.Algebra.Order.Ring.Int

@[expose] public section

namespace MimeticLab.VoteSwitches

/-! A window describes feasible support among the c people who vote twice.
Outside voters on the two occasions are different people. The transition
table counts only the c continuing voters. All counts are natural. -/

structure Window (c : ℕ) where
  lo : ℕ
  hi : ℕ
  ordered : lo ≤ hi
  capped : hi ≤ c

structure Table where
  keep : ℕ
  gain : ℕ
  loss : ℕ
  neither : ℕ

variable {c : ℕ}

/-- Use d leavers on the first ballot, e entrants on the second. -/
def votes (c outside yes : ℕ) (ok : yes ≤ c + outside) : Window c :=
  ⟨yes - outside, min c yes, by omega, by omega⟩

def Allows (w : Window c) (x : ℕ) : Prop := w.lo ≤ x ∧ x ≤ w.hi

/-- Every continuing margin in the window has a feasible outside count. -/
theorem window_iff (outside yes x : ℕ) (ok : yes ≤ c + outside) :
    Allows (votes c outside yes ok) x ↔
      x ≤ c ∧ ∃ z ≤ outside, yes = x + z := by
  simp only [Allows, votes]
  constructor
  · intro h
    exact ⟨by omega, yes - x, by omega, by omega⟩
  · rintro ⟨_, z, _, _⟩
    omega

def Fits (a b : Window c) (t : Table) : Prop :=
  t.keep + t.gain + t.loss + t.neither = c ∧
    Allows a (t.keep + t.loss) ∧ Allows b (t.keep + t.gain)

def total (t : Table) : ℕ := t.gain + t.loss

variable (a b : Window c)

/-- L994. Choose final continuing support y, then the smallest compatible
initial support x. Fill the four disjoint cells explicitly. -/
theorem gain_iff (j : ℕ) :
    (∃ t, Fits a b t ∧ t.gain = j) ↔
      b.lo - a.hi ≤ j ∧ j ≤ min b.hi (c - a.lo) := by
  have := a.ordered
  have := b.ordered
  have := a.capped
  have := b.capped
  constructor
  · rintro ⟨t, fit, rfl⟩
    unfold Fits Allows at fit
    omega
  · intro h
    let y := max b.lo j
    let k := y - j
    let x := max a.lo k
    refine ⟨⟨k, j, x - k, c - (x + j)⟩, ?_, rfl⟩
    simp only [Fits, Allows, x, k, y]
    omega

private def flip (t : Table) : Table :=
  ⟨t.keep, t.loss, t.gain, t.neither⟩

private theorem flip_fits {t : Table} (h : Fits a b t) : Fits b a (flip t) := by
  exact ⟨by simp only [flip]; have := h.1; omega, h.2.2, h.2.1⟩

theorem loss_iff (r : ℕ) :
    (∃ t, Fits a b t ∧ t.loss = r) ↔
      a.lo - b.hi ≤ r ∧ r ≤ min a.hi (c - b.lo) := by
  rw [← gain_iff b a r]
  constructor
  · rintro ⟨t, h, eq⟩
    exact ⟨flip t, flip_fits a b h, eq⟩
  · rintro ⟨t, h, eq⟩
    exact ⟨flip t, flip_fits b a h, eq⟩

theorem directional_endpoints :
    (∃ t, Fits a b t ∧ t.gain = b.lo - a.hi) ∧
    (∃ t, Fits a b t ∧ t.gain = min b.hi (c - a.lo)) ∧
    (∃ t, Fits a b t ∧ t.loss = a.lo - b.hi) ∧
    (∃ t, Fits a b t ∧ t.loss = min a.hi (c - b.lo)) := by
  have := a.ordered
  have := b.ordered
  have := a.capped
  have := b.capped
  simp only [gain_iff, loss_iff]
  omega

def least : ℕ := max (b.lo - a.hi) (a.lo - b.hi)

def most : ℕ := min c (min (a.hi + b.hi) (2*c - (a.lo + b.lo)))

/-- L995. Disagreement consumes one yes and one no across the two votes. -/
theorem total_bounds {t : Table} (h : Fits a b t) :
    least a b ≤ total t ∧ total t ≤ most a b := by
  unfold Fits Allows at h
  unfold least total most
  omega

/-- Match as many votes as possible at the closest pair of margins. -/
theorem least_attained : ∃ t, Fits a b t ∧ total t = least a b := by
  have := a.ordered
  have := b.ordered
  have := a.capped
  have := b.capped
  by_cases h : a.hi < b.lo
  · refine ⟨⟨a.hi, b.lo - a.hi, 0, c - b.lo⟩, ?_⟩
    simp only [Fits, Allows, total, least]
    omega
  by_cases h' : b.hi < a.lo
  · refine ⟨⟨b.hi, 0, a.lo - b.hi, c - a.lo⟩, ?_⟩
    simp only [Fits, Allows, total, least]
    omega
  let k := max a.lo b.lo
  refine ⟨⟨k, 0, 0, c - k⟩, ?_⟩
  simp only [Fits, Allows, total, least, k]
  omega

/-- Make the yes sets disjoint, cover the roster, or use complementary sets. -/
theorem most_attained : ∃ t, Fits a b t ∧ total t = most a b := by
  have := a.ordered
  have := b.ordered
  have := a.capped
  have := b.capped
  by_cases h : a.hi + b.hi ≤ c
  · refine ⟨⟨0, b.hi, a.hi, c - (a.hi + b.hi)⟩, ?_⟩
    simp only [Fits, Allows, total, most]
    omega
  by_cases h' : c ≤ a.lo + b.lo
  · refine ⟨⟨a.lo + b.lo - c, c - a.lo, c - b.lo, 0⟩, ?_⟩
    simp only [Fits, Allows, total, most]
    omega
  let x := max a.lo (c - b.hi)
  refine ⟨⟨0, c - x, x, 0⟩, ?_⟩
  simp only [Fits, Allows, total, most, x]
  omega

theorem zero_iff :
    (∃ t, Fits a b t ∧ total t = 0) ↔ ∃ x, Allows a x ∧ Allows b x := by
  constructor
  · rintro ⟨t, h, eq⟩
    refine ⟨t.keep, ?_⟩
    unfold total at eq
    unfold Fits Allows at h
    unfold Allows
    omega
  · rintro ⟨x, ha, hb⟩
    have hx := le_trans ha.2 a.capped
    exact ⟨⟨x, 0, 0, c - x⟩, ⟨by dsimp; omega, ha, hb⟩, rfl⟩

/-- L996. With no entrants the last margin is known exactly. -/
theorem departures_iff (d u v : ℕ) (hu : u ≤ c + d) (hv : v ≤ c + 0) :
    (∃ t, Fits (votes c d u hu) (votes c 0 v hv) t ∧ total t = 0) ↔
      v ≤ u ∧ u ≤ v + d := by
  rw [zero_iff]
  simp only [Allows, votes]
  constructor
  · rintro ⟨x, _, _⟩
    omega
  · intro h
    exact ⟨v, by omega⟩

/-- A possible exit-only history with d departures and v final yes votes. -/
def Unchanged (n u d v : ℕ) : Prop :=
  d < n ∧ v ≤ n - d ∧ ∃ t : Table,
    t.keep + t.gain + t.loss + t.neither = n - d ∧
    t.keep + t.gain = v ∧ (∃ z ≤ d, u = t.keep + t.loss + z) ∧ total t = 0

theorem unchanged_iff (n u d v : ℕ) :
    Unchanged n u d v ↔ d < n ∧ v ≤ n - d ∧ v ≤ u ∧ u ≤ v + d := by
  constructor
  · rintro ⟨_, _, t, _, _, ⟨z, _, _⟩, eq⟩
    unfold total at eq
    omega
  · intro h
    exact ⟨h.1, h.2.1, ⟨v, 0, 0, n - d - v⟩, by dsimp; omega, rfl,
      ⟨u - v, by omega, by dsimp; omega⟩, rfl⟩

theorem minimum_majority (n u : ℕ) (pos : 0 < 2*u) (retained : 2*u ≤ n) :
    (Unchanged n u (n - 2*u + 1) u ∧ n - (n - 2*u + 1) < 2*u) ∧
    ∀ d v, Unchanged n u d v → n - d < 2*v → n - 2*u + 1 ≤ d := by
  simp only [unchanged_iff]
  refine ⟨by omega, ?_⟩
  intros
  omega

theorem minimum_unanimity (n u : ℕ) (pos : 0 < 2*u) (retained : 2*u ≤ n) :
    Unchanged n u (n - u) u ∧ n - (n - u) = u ∧
    ∀ d v, Unchanged n u d v → v = n - d → n - u ≤ d := by
  simp only [unchanged_iff]
  refine ⟨by omega, by omega, ?_⟩
  intros
  omega

theorem zero_initial (n d v : ℕ) (h : Unchanged n 0 d v) : 2*v ≤ n - d := by
  rw [unchanged_iff] at h
  omega

end MimeticLab.VoteSwitches
