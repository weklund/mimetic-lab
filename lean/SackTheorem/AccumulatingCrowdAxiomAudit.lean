module

public import SackTheorem.AccumulatingCrowd
meta import SackTheorem.AccumulatingCrowd

@[expose] public section

open MimeticLab.AccumulatingCrowd

/-- info: 'MimeticLab.AccumulatingCrowd.replace_position' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms replace_position

/-- info: 'MimeticLab.AccumulatingCrowd.forced' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms forced

/-- info: 'MimeticLab.AccumulatingCrowd.self_sustaining' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms self_sustaining

/-- info: 'MimeticLab.AccumulatingCrowd.unanimity_after_cover' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms unanimity_after_cover

/-- info: 'MimeticLab.AccumulatingCrowd.boundary' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms boundary
