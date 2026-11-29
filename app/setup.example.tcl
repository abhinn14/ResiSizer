# Replace paths with one consistent corner and actual benchmark design.
# Use the contest helper or ORFS setup to configure the correct RC parameters.
read_liberty /absolute/path/characterized.lib
read_db /absolute/path/placed.odb
read_sdc /absolute/path/design.sdc
source /absolute/path/platform/setRC.tcl
estimate_parasitics -placement
