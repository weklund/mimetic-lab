module

public import SackTheorem.CrowdMemory
meta import SackTheorem.CrowdMemory

@[expose] public section

open MimeticLab.CrowdMemory

/-- info: 'MimeticLab.CrowdMemory.same_next_pair' does not depend on any axioms -/
#guard_msgs in
#print axioms same_next_pair

/-- info: 'MimeticLab.CrowdMemory.same_step' does not depend on any axioms -/
#guard_msgs in
#print axioms same_step

/-- info: 'MimeticLab.CrowdMemory.same_future' does not depend on any axioms -/
#guard_msgs in
#print axioms same_future

/-- info: 'MimeticLab.CrowdMemory.hidden_witness' does not depend on any axioms -/
#guard_msgs in
#print axioms hidden_witness
