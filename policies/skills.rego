# Policy-as-Code : les regles que toute competence BADGER doit respecter avant publication.
# Policy-as-Code: the rules every BADGER skill must follow before it is published.
#
# Entree : le manifeste produit par tests/skill_manifest.py, une competence par fichier JSON.
# Input: the manifest produced by tests/skill_manifest.py, one skill per JSON file.
package badger.skills

import rego.v1

# La description est le seul texte que l'agent lit pour choisir la competence.
# The description is the only text the agent reads when it picks the skill.
max_description := 1024

deny contains msg if {
	object.get(input, "description", "") == ""
	msg := "skill has no description"
}

deny contains msg if {
	count(object.get(input, "description", "")) > max_description
	msg := sprintf("the description is %d characters, the limit is %d", [count(input.description), max_description])
}

deny contains msg if {
	description := object.get(input, "description", "")
	description != ""
	not contains(description, "Use when")
	msg := "the description must say when to use the skill, with a sentence starting \"Use when\""
}

deny contains msg if {
	object.get(input, "name", "") == ""
	msg := "skill has no name"
}

deny contains msg if {
	name := object.get(input, "name", "")
	name != ""
	name != object.get(input, "directory", "")
	msg := sprintf("the skill is named %q but its folder is %q", [name, input.directory])
}

deny contains msg if {
	some file in object.get(input, "missing", [])
	msg := sprintf("SKILL.md points at %s, which does not exist", [file])
}

deny contains msg if {
	some file in object.get(input, "unreferenced", [])
	msg := sprintf("%s is shipped with the skill but SKILL.md never reads it", [file])
}

deny contains msg if {
	some s in object.get(input, "scripts", [])
	regex.match(`(curl|wget)[^\n]*\|\s*(ba)?sh`, s.run)
	msg := sprintf("%s runs remote code", [s.path])
}
