module

public import SackTheorem.TippingPoint

/- Pin the exact axiom set of each L6 theorem and example. -/

@[expose] public section

open MimeticLab.SideTaking.TippingPoint

/-- info: 'MimeticLab.SideTaking.TippingPoint.test_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms test_iff

/-- info: 'MimeticLab.SideTaking.TippingPoint.leader_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms leader_iff

/-- info: 'MimeticLab.SideTaking.TippingPoint.majority_leads' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms majority_leads

/-- info: 'MimeticLab.SideTaking.TippingPoint.one_vote' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms one_vote

/-- info: 'MimeticLab.SideTaking.TippingPoint.at_least_two' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms at_least_two

/-- info: 'MimeticLab.SideTaking.TippingPoint.small_step' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms small_step

/-- info: 'MimeticLab.SideTaking.TippingPoint.small_trajectory' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms small_trajectory

/-- info: 'MimeticLab.SideTaking.TippingPoint.lower_legal' does not depend on any axioms -/
#guard_msgs in
#print axioms lower_legal

/-- info: 'MimeticLab.SideTaking.TippingPoint.moves' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms moves

/-- info: 'MimeticLab.SideTaking.TippingPoint.keep' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms keep

/-- info: 'MimeticLab.SideTaking.TippingPoint.preserved' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms preserved

/-- info: 'MimeticLab.SideTaking.TippingPoint.block_survives' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms block_survives

/-- info: 'MimeticLab.SideTaking.TippingPoint.opens_necessary' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms opens_necessary

/-- info: 'MimeticLab.SideTaking.TippingPoint.outside_le' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms outside_le

/-- info: 'MimeticLab.SideTaking.TippingPoint.recruit' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms recruit

/-- info: 'MimeticLab.SideTaking.TippingPoint.decreases' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms decreases

/-- info: 'MimeticLab.SideTaking.TippingPoint.shift' does not depend on any axioms -/
#guard_msgs in
#print axioms shift

/-- info: 'MimeticLab.SideTaking.TippingPoint.reaches' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms reaches

/-- info: 'MimeticLab.SideTaking.TippingPoint.tipping_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms tipping_iff

/-- info: 'MimeticLab.SideTaking.TippingPoint.pulse_tipping_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms pulse_tipping_iff

/-- info: 'MimeticLab.SideTaking.TippingPoint.boundary' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms boundary

/-- info: 'MimeticLab.SideTaking.TippingPoint.Wheel.setup' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Wheel.setup

/-- info: 'MimeticLab.SideTaking.TippingPoint.Wheel.wheel_tips' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms Wheel.wheel_tips
