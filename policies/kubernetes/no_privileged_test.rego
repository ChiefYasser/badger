package kubernetes.no_privileged_test

import data.kubernetes.no_privileged as policy
import rego.v1

deployment(spec) := {"kind": "Deployment", "metadata": {"name": "demo"}, "spec": {"template": {"spec": spec}}}

test_privileged_container_is_denied if {
	spec := {"containers": [{"name": "app", "securityContext": {"privileged": true}}]}
	count(policy.deny) == 1 with input as deployment(spec)
}

test_privileged_pod_is_denied if {
	pod := {"kind": "Pod", "metadata": {"name": "bad"}, "spec": {"hostPID": true, "containers": [{"name": "app", "securityContext": {"privileged": true, "allowPrivilegeEscalation": true}}]}}
	count(policy.deny) == 3 with input as pod
}

test_privileged_init_container_is_denied if {
	spec := {"initContainers": [{"name": "init", "securityContext": {"privileged": true}}], "containers": [{"name": "app"}]}
	count(policy.deny) == 1 with input as deployment(spec)
}

test_hardened_deployment_is_allowed if {
	spec := {"containers": [{"name": "app", "securityContext": {"privileged": false, "allowPrivilegeEscalation": false, "runAsNonRoot": true}}]}
	count(policy.deny) == 0 with input as deployment(spec)
}

test_non_workload_is_ignored if {
	count(policy.deny) == 0 with input as {"kind": "ConfigMap", "metadata": {"name": "cfg"}, "data": {}}
}
