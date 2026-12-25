module

public import SackTheorem.UpdateOrder
meta import SackTheorem.UpdateOrder

/- Guard all L10 to L12 results, including the executable decision test. -/

@[expose] public section

open MimeticLab.SideTaking.UpdateOrder

/-- info: 'MimeticLab.SideTaking.UpdateOrder.misses_sum' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms misses_sum

/-- info: 'MimeticLab.SideTaking.UpdateOrder.cross_symm' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms cross_symm

/-- info: 'MimeticLab.SideTaking.UpdateOrder.misses_votes' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms misses_votes

/-- info: 'MimeticLab.SideTaking.UpdateOrder.local_change' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms local_change

/-- info: 'MimeticLab.SideTaking.UpdateOrder.row_drop' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms row_drop

/-- info: 'MimeticLab.SideTaking.UpdateOrder.discord_drop' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms discord_drop

/-- info: 'MimeticLab.SideTaking.UpdateOrder.serial_legal' does not depend on any axioms -/
#guard_msgs in
#print axioms serial_legal

/-- info: 'MimeticLab.SideTaking.UpdateOrder.change_bound' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms change_bound

/-- info: 'MimeticLab.SideTaking.UpdateOrder.settles' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms settles

/-- info: 'MimeticLab.SideTaking.UpdateOrder.fair_fixed' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms fair_fixed

/-- info: 'MimeticLab.SideTaking.UpdateOrder.fixed_run' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms fixed_run

/-- info: 'MimeticLab.SideTaking.UpdateOrder.serial_tail' does not depend on any axioms -/
#guard_msgs in
#print axioms serial_tail

/-- info: 'MimeticLab.SideTaking.UpdateOrder.prepend_fair' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms prepend_fair

/-- info: 'MimeticLab.SideTaking.UpdateOrder.prepend_settles' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms prepend_settles

/-- info: 'MimeticLab.SideTaking.UpdateOrder.cycle_fair' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms cycle_fair

/-- info: 'MimeticLab.SideTaking.UpdateOrder.Clique.two_victims' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Clique.two_victims

/-- info: 'MimeticLab.SideTaking.UpdateOrder.Fork.after_pair' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Fork.after_pair

/-- info: 'MimeticLab.SideTaking.UpdateOrder.Fork.three_outcomes' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Fork.three_outcomes

/-- info: 'MimeticLab.SideTaking.UpdateOrder.fixedTest_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms fixedTest_iff

/-- info: 'MimeticLab.SideTaking.UpdateOrder.check_fixed' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms check_fixed

/-- info: 'MimeticLab.SideTaking.UpdateOrder.check_path' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms check_path

/-- info: 'MimeticLab.SideTaking.UpdateOrder.check_complete' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms check_complete

/-- info: 'MimeticLab.SideTaking.UpdateOrder.names_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms names_iff

/-- info: 'MimeticLab.SideTaking.UpdateOrder.robust_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms robust_iff

/-- info: 'MimeticLab.SideTaking.UpdateOrder.quiet_invariants' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms quiet_invariants

/-- info: 'MimeticLab.SideTaking.UpdateOrder.quiet_order_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms quiet_order_iff

-- Exercise the executable predicate on legal starts with opposite answers.
#guard check Fork.tree (names Fork.tree 0) Fork.original (discord Fork.tree Fork.original)
#guard !(check Fork.tree (names Fork.tree 0) Fork.start (discord Fork.tree Fork.start))
