# METADATA
# title: Aucun conteneur privilegie ni partage des espaces de noms de l'hote / No privileged container nor host namespace sharing
# description: >
#   FR : Evaluee par Conftest sur les manifestes Kubernetes en CI (en complement de la politique Kyverno
#   appliquee a l'admission). Interdit privileged, hostPID, hostNetwork, hostIPC et l'escalade de
#   privileges. Scenario de validation S5.
#   EN : Evaluated by Conftest on Kubernetes manifests in CI (in addition to the Kyverno policy
#   enforced at admission). Forbids privileged, hostPID, hostNetwork, hostIPC and privilege
#   escalation. Validation scenario S5.
# custom:
#   controle: CTL-K8S-01
#   severite: critique
#   iso27001: ["A.8.9", "A.8.2"]
#   cis: ["CIS Kubernetes Benchmark v1.9 5.2.1", "CIS Kubernetes Benchmark v1.9 5.2.2", "CIS Kubernetes Benchmark v1.9 5.2.3", "CIS Kubernetes Benchmark v1.9 5.2.4"]
#   nist_800_53: ["CM-7", "AC-6"]
package kubernetes.no_privileged

import rego.v1

workload_kinds := {"Pod", "Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob"}

# FR : Specification de pod selon le type d'objet. / EN : Pod spec depending on the object kind.
pod_spec := input.spec if input.kind == "Pod"

pod_spec := input.spec.template.spec if input.kind in {"Deployment", "StatefulSet", "DaemonSet", "Job"}

pod_spec := input.spec.jobTemplate.spec.template.spec if input.kind == "CronJob"

containers contains c if {
	some c in pod_spec.containers
}

containers contains c if {
	some c in object.get(pod_spec, "initContainers", [])
}

deny contains msg if {
	input.kind in workload_kinds
	some c in containers
	c.securityContext.privileged == true
	msg := sprintf("[CTL-K8S-01] %s/%s : conteneur %s privilegie / privileged container", [input.kind, input.metadata.name, c.name])
}

deny contains msg if {
	input.kind in workload_kinds
	some c in containers
	c.securityContext.allowPrivilegeEscalation == true
	msg := sprintf("[CTL-K8S-01] %s/%s : conteneur %s autorise l'escalade de privileges / allows privilege escalation", [input.kind, input.metadata.name, c.name])
}

deny contains msg if {
	input.kind in workload_kinds
	some field in ["hostPID", "hostNetwork", "hostIPC"]
	pod_spec[field] == true
	msg := sprintf("[CTL-K8S-01] %s/%s : %s actif / enabled", [input.kind, input.metadata.name, field])
}
