# METADATA
# title: Etiquetage obligatoire / Mandatory tagging
# description: >
#   FR : Toute ressource etiquetable porte Project, Environment, Owner, DataClassification et
#   ManagedBy, et Project vaut BADGER.
#   EN : Every taggable resource carries Project, Environment, Owner, DataClassification and
#   ManagedBy, and Project equals BADGER.
# custom:
#   controle: CTL-IAM-02
#   severite: moyenne
#   iso27001: ["A.5.9", "A.5.12"]
#   cis: ["CIS Controls v8 1.1"]
#   nist_800_53: ["CM-8"]
package terraform.mandatory_tags

import data.lib.tfplan
import rego.v1

required := {"Project", "Environment", "Owner", "DataClassification", "ManagedBy"}

# FR : Seules les ressources exposant tags_all sont etiquetables. / EN : Only resources exposing tags_all are taggable.
taggable contains rc if {
	some rc in input.resource_changes
	not tfplan.is_delete(rc)
	rc.change.after.tags_all
}

deny contains msg if {
	some rc in taggable
	missing := required - {k | some k, _ in tfplan.tags(rc)}
	count(missing) > 0
	msg := sprintf("[CTL-IAM-02] %s : etiquettes manquantes / missing tags %v", [rc.address, sort(missing)])
}

deny contains msg if {
	some rc in taggable
	tfplan.tags(rc).Project != "BADGER"
	msg := sprintf("[CTL-IAM-02] %s : Project doit valoir BADGER / Project must equal BADGER", [rc.address])
}
