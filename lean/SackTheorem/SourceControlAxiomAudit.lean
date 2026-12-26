module

public import SackTheorem.SourceControl
meta import SackTheorem.SourceControl

@[expose] public section

open MimeticLab.SourceControl

/-- info: 'MimeticLab.SourceControl.state_agreement' does not depend on any axioms -/
#guard_msgs in
#print axioms state_agreement

/-- info: 'MimeticLab.SourceControl.ballot_agreement' does not depend on any axioms -/
#guard_msgs in
#print axioms ballot_agreement

/-- info: 'MimeticLab.SourceControl.zero_interaction' depends on axioms: [propext] -/
#guard_msgs in
#print axioms zero_interaction

/-- info: 'MimeticLab.SourceControl.withMemory_blind' does not depend on any axioms -/
#guard_msgs in
#print axioms withMemory_blind

/-- info: 'MimeticLab.SourceControl.leak_witness' does not depend on any axioms -/
#guard_msgs in
#print axioms leak_witness
