# Policy-as-Code: rules every GitHub Actions workflow in this repository must follow.
package main

import rego.v1

# Third-party code is pinned to an exact commit, so a moved tag cannot change what we run.
deny contains msg if {
	some job_name, job in input.jobs
	some step in job.steps
	step.uses
	not regex.match(`@[0-9a-f]{40}$`, step.uses)
	msg := sprintf("job %q uses %q: pin actions to a full commit SHA", [job_name, step.uses])
}

# Least privilege: the token permissions are declared explicitly.
deny contains msg if {
	input.jobs
	not input.permissions
	msg := "declare top-level permissions"
}

deny contains msg if {
	input.permissions == "write-all"
	msg := "write-all permissions are forbidden"
}

# Every job has a time limit.
deny contains msg if {
	some job_name, job in input.jobs
	not job["timeout-minutes"]
	msg := sprintf("job %q needs timeout-minutes", [job_name])
}

# Remote scripts are never piped straight into a shell.
deny contains msg if {
	some job_name, job in input.jobs
	some step in job.steps
	regex.match(`(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba)?sh`, step.run)
	msg := sprintf("job %q pipes a download into a shell", [job_name])
}
