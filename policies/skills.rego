# Policy-as-Code: rules every BADGER skill must follow before it is published.
# Input: the skill described as JSON, e.g. {"description": "...", "scripts": [{"path": "...", "run": "..."}]}
package badger.skills

import rego.v1

deny contains msg if {
	object.get(input, "description", "") == ""
	msg := "skill has no description"
}

deny contains msg if {
	some s in object.get(input, "scripts", [])
	regex.match(`(curl|wget).*\|\s*(ba)?sh`, s.run)
	msg := sprintf("%s runs remote code", [s.path])
}
