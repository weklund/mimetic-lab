module

public import SackTheorem.SideTaking

/- Every theorem in the companion file is audited, including the examples. -/

@[expose] public section

open MimeticLab.SideTaking

/-- info: 'MimeticLab.SideTaking.votes_disjoint' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms votes_disjoint

/-- info: 'MimeticLab.SideTaking.winner_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms winner_iff

/-- info: 'MimeticLab.SideTaking.changed_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms changed_iff

/-- info: 'MimeticLab.SideTaking.step_legal' does not depend on any axioms -/
#guard_msgs in
#print axioms step_legal

/-- info: 'MimeticLab.SideTaking.fixed_iff_local' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms fixed_iff_local

/-- info: 'MimeticLab.SideTaking.atMostOne' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms atMostOne

/-- info: 'MimeticLab.SideTaking.majority_from_one' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms majority_from_one

/-- info: 'MimeticLab.SideTaking.leaf_step' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms leaf_step

/-- info: 'MimeticLab.SideTaking.derangement_change_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms derangement_change_iff

/-- info: 'MimeticLab.SideTaking.derangement_fixed' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms derangement_fixed

/-- info: 'MimeticLab.SideTaking.plurality_derangement_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms plurality_derangement_iff

/-- info: 'MimeticLab.SideTaking.single_fixed_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms single_fixed_iff

/-- info: 'MimeticLab.SideTaking.pulse_legal' does not depend on any axioms -/
#guard_msgs in
#print axioms pulse_legal

/-- info: 'MimeticLab.SideTaking.pulse_quiet' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms pulse_quiet

/-- info: 'MimeticLab.SideTaking.step_cases' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms step_cases

/-- info: 'MimeticLab.SideTaking.supporter_stays' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms supporter_stays

/-- info: 'MimeticLab.SideTaking.quiet_next' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms quiet_next

/-- info: 'MimeticLab.SideTaking.block_next' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms block_next

/-- info: 'MimeticLab.SideTaking.block_forever' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms block_forever

/-- info: 'MimeticLab.SideTaking.block_prevents' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms block_prevents

/-- info: 'MimeticLab.SideTaking.no_block_next' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms no_block_next

/-- info: 'MimeticLab.SideTaking.recruiting' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms recruiting

/-- info: 'MimeticLab.SideTaking.progress' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms progress

/-- info: 'MimeticLab.SideTaking.run_shift' does not depend on any axioms -/
#guard_msgs in
#print axioms run_shift

/-- info: 'MimeticLab.SideTaking.reaches_by' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms reaches_by

/-- info: 'MimeticLab.SideTaking.cascade_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms cascade_iff

/-- info: 'MimeticLab.SideTaking.pulse_cascade_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms pulse_cascade_iff

/-- info: 'MimeticLab.SideTaking.snapshot_equivalent' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms snapshot_equivalent

/-- info: 'MimeticLab.SideTaking.residual_le' depends on axioms: [propext] -/
#guard_msgs in
#print axioms residual_le

/-- info: 'MimeticLab.SideTaking.single_clears' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms single_clears

/-- info: 'MimeticLab.SideTaking.star_le' depends on axioms: [propext] -/
#guard_msgs in
#print axioms star_le

/-- info: 'MimeticLab.SideTaking.cover' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms cover

/-- info: 'MimeticLab.SideTaking.star_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms star_lower_bound

/-- info: 'MimeticLab.SideTaking.control_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms control_lower_bound

/-- info: 'MimeticLab.SideTaking.deletion_advantage' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms deletion_advantage

/-- info: 'MimeticLab.SideTaking.Example.paired' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Example.paired

/-- info: 'MimeticLab.SideTaking.Example.visibility_contrast' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Example.visibility_contrast

/-- info: 'MimeticLab.SideTaking.Example.competing_majorities' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Example.competing_majorities
