module

public import SackTheorem.FirstStone

/- Pin the dependencies of every L8 and L9 proof, including both witnesses. -/

@[expose] public section

open MimeticLab.SideTaking.FirstStone

/-- info: 'MimeticLab.SideTaking.FirstStone.redirect_legal' depends on axioms: [propext] -/
#guard_msgs in
#print axioms redirect_legal

/-- info: 'MimeticLab.SideTaking.FirstStone.step_copies' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms step_copies

/-- info: 'MimeticLab.SideTaking.FirstStone.lower_copies' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms lower_copies

/-- info: 'MimeticLab.SideTaking.FirstStone.absent_next' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms absent_next

/-- info: 'MimeticLab.SideTaking.FirstStone.no_invention' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms no_invention

/-- info: 'MimeticLab.SideTaking.FirstStone.confined_next' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms confined_next

/-- info: 'MimeticLab.SideTaking.FirstStone.first_stone' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms first_stone

/-- info: 'MimeticLab.SideTaking.FirstStone.first_stone_persists' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms first_stone_persists

/-- info: 'MimeticLab.SideTaking.FirstStone.first_stone_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms first_stone_iff

/-- info: 'MimeticLab.SideTaking.FirstStone.withdrawal_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms withdrawal_iff

/-- info: 'MimeticLab.SideTaking.FirstStone.rejoins' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms rejoins

/-- info: 'MimeticLab.SideTaking.FirstStone.two_votes' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms two_votes

/-- info: 'MimeticLab.SideTaking.FirstStone.rival_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms rival_iff

/-- info: 'MimeticLab.SideTaking.FirstStone.repair_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms repair_iff

/-- info: 'MimeticLab.SideTaking.FirstStone.repair_four' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms repair_four

/-- info: 'MimeticLab.SideTaking.FirstStone.follows_pair' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms follows_pair

/-- info: 'MimeticLab.SideTaking.FirstStone.triangle_loss' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms triangle_loss

/-- info: 'MimeticLab.SideTaking.FirstStone.Witness.center_initiates' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Witness.center_initiates

/-- info: 'MimeticLab.SideTaking.FirstStone.Witness.three_is_sharp' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Witness.three_is_sharp

/-- info: 'MimeticLab.SideTaking.FirstStone.legal_initiation' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms legal_initiation

/-- info: 'MimeticLab.SideTaking.FirstStone.legal_repair' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms legal_repair
