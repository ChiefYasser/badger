# METADATA
# title: Bibliotheque d'acces au plan Terraform / Terraform plan helper library
# description: >
#   FR : Fonctions communes pour lire un plan Terraform au format JSON (terraform show -json).
#   EN : Shared helpers to read a Terraform plan in JSON format (terraform show -json).
package lib.tfplan

import rego.v1

# FR : Ressources d'un type donne qui vont exister apres l'application (creation ou mise a jour).
# EN : Resources of a given type that will exist after apply (create or update).
resources(kind) := [rc |
	some rc in input.resource_changes
	rc.type == kind
	not is_delete(rc)
]

is_delete(rc) if rc.change.actions == ["delete"]

is_delete(rc) if rc.change.actions == ["no-op"]

# FR : Etat planifie d'une ressource. / EN : Planned state of a resource.
after(rc) := rc.change.after

# FR : Adresse sans index d'instance ([0], ["cle"]). / EN : Address without instance index ([0], ["key"]).
base_address(rc) := regex.replace(rc.address, `\[[^\]]*\]`, "")

# FR : Vrai si une plage de ports couvre le port donne. ip_protocol "-1" signifie tout le trafic.
# EN : True when a port range covers the given port. ip_protocol "-1" means all traffic.
covers_port(_, _, protocol, _) if {
	protocol == "-1"
}

covers_port(from_port, to_port, protocol, port) if {
	protocol != "-1"
	from_port <= port
	to_port >= port
}

# FR : Blocs CIDR consideres comme "tout Internet". / EN : CIDR blocks meaning "the whole Internet".
internet_cidrs := {"0.0.0.0/0", "::/0"}

# FR : Etiquettes effectives (default_tags du fournisseur incluses).
# EN : Effective tags (provider default_tags included).
tags(rc) := t if {
	t := rc.change.after.tags_all
} else := t if {
	t := rc.change.after.tags
} else := {}

# ---- FR : Lecture de la section configuration / EN : Reading the configuration section ----------
# FR : Au moment du plan, les attributs calcules (par exemple bucket = aws_s3_bucket.x.id) sont inconnus
#      dans change.after. La section configuration conserve les references entre ressources, ce qui
#      permet de relier une configuration (chiffrement, journalisation...) a son bucket.
# EN : At plan time, computed attributes (e.g. bucket = aws_s3_bucket.x.id) are unknown in change.after.
#      The configuration section keeps references between resources, which lets a configuration
#      (encryption, logging...) be tied to its bucket.

# FR : Prefixe de module d'un chemin de walk, par exemple "module.security.". / EN : Module prefix of a walk path.
module_prefix(path) := concat("", [sprintf("module.%s.", [path[i + 1]]) |
	some i, segment in path
	segment == "module_calls"
])

config_resources contains res if {
	walk(object.get(input, "configuration", {}), [path, node])
	node.mode == "managed"
	node.address
	res := {
		"address": concat("", [module_prefix(path), node.address]),
		"prefix": module_prefix(path),
		"type": node.type,
		"expressions": object.get(node, "expressions", {}),
	}
}

# FR : Adresses des buckets vises par les ressources d'un type donne, via leur attribut bucket
#      (reference de configuration ou nom litteral connu).
# EN : Addresses of the buckets targeted by resources of a given type, through their bucket attribute
#      (configuration reference or known literal name).
bucket_targets(kind) := {addr |
	some res in config_resources
	res.type == kind
	some ref in object.get(res.expressions, ["bucket", "references"], [])
	parts := split(ref, ".")
	parts[0] == "aws_s3_bucket"
	addr := sprintf("%saws_s3_bucket.%s", [res.prefix, parts[1]])
}

bucket_target_names(kind) := {name |
	some rc in resources(kind)
	name := after(rc).bucket
}

# FR : Vrai si le bucket rc est couvert par une ressource du type kind. / EN : True when bucket rc is covered by a kind resource.
bucket_covered_by(rc, kind) if {
	base_address(rc) in bucket_targets(kind)
}

bucket_covered_by(rc, kind) if {
	after(rc).bucket in bucket_target_names(kind)
}
