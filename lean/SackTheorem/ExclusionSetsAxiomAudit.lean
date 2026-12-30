module

public import SackTheorem.ExclusionSets
meta import SackTheorem.ExclusionSets

@[expose] public section

/-- info: 'MimeticLab.ExclusionSets.decompose' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.decompose

/-- info: 'MimeticLab.ExclusionSets.bounds' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.bounds

/-- info: 'MimeticLab.ExclusionSets.attained_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.attained_iff

/-- info: 'MimeticLab.ExclusionSets.endpoints' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.endpoints

/-- info: 'MimeticLab.ExclusionSets.positive_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.positive_iff

/-- info: 'MimeticLab.ExclusionSets.negative_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.negative_iff

/-- info: 'MimeticLab.ExclusionSets.tie_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms MimeticLab.ExclusionSets.tie_iff
