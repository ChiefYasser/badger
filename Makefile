# FR : Points d'entree du projet BADGER. Toutes les cibles s'executent sous Linux (WSL2 ou runner).
# EN : BADGER project entry points. Every target runs on Linux (WSL2 or runner).
SHELL := /usr/bin/env bash
.SHELLFLAGS := -eu -o pipefail -c

ENV ?= lab
TF_DIR := infra/terraform/envs/$(ENV)

# FR : Identifiants fictifs de l'emulateur Floci. Pour AWS reel, les identifiants viennent de Vault
#      ou d'OIDC, jamais de ce fichier.
# EN : Dummy credentials for the Floci emulator. For real AWS, credentials come from Vault or OIDC,
#      never from this file.
export AWS_ACCESS_KEY_ID ?= test
export AWS_SECRET_ACCESS_KEY ?= test
export AWS_REGION ?= eu-west-3
export AWS_DEFAULT_REGION ?= eu-west-3
export AWS_EC2_METADATA_DISABLED := true
# FR : Cache des fournisseurs partage entre environnements. / EN : Provider cache shared across envs.
export TF_PLUGIN_CACHE_DIR ?= $(HOME)/.terraform.d/plugin-cache

.PHONY: help tools up init fmt validate lint secrets plan apply destroy grc policy-test vms k8s-test scenarios drift bootstrap clean

help: ## Affiche cette aide / Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

tools: ## Installe l'outillage dans ~/.local/bin / Install the toolchain (no root)
	bash scripts/setup/install-tools.sh

up: ## Demarre Floci et prepare le backend d'etat / Start Floci and the state backend
	bash scripts/setup/floci-up.sh

init: ## terraform init avec backend distant / terraform init with remote backend
	mkdir -p $(TF_PLUGIN_CACHE_DIR)
	terraform -chdir=$(TF_DIR) init -input=false -reconfigure -backend-config=backend.hcl

fmt: ## Etape 1 : formatage / Stage 1: formatting
	terraform fmt -check -recursive -diff infra/terraform

validate: init ## Etape 1 : terraform validate / Stage 1
	terraform -chdir=$(TF_DIR) validate

lint: ## Etape 1 : tflint / Stage 1
	tflint --init --config=$(CURDIR)/.tflint.hcl
	tflint --chdir=$(TF_DIR) --config=$(CURDIR)/.tflint.hcl

secrets: ## Etape 2 : Gitleaks sur l'historique / Stage 2: Gitleaks on history
	gitleaks git --config .gitleaks.toml --redact --verbose .

plan: init ## terraform plan et export JSON pour les politiques / plan and JSON export for policies
	terraform -chdir=$(TF_DIR) plan -input=false -out=tfplan.binary
	terraform -chdir=$(TF_DIR) show -json tfplan.binary > $(TF_DIR)/tfplan.json
	@echo "Plan JSON : $(TF_DIR)/tfplan.json"

apply: ## terraform apply du plan produit / apply the saved plan
	terraform -chdir=$(TF_DIR) apply -input=false tfplan.binary

destroy: init ## Detruit l'environnement, laboratoire uniquement / destroy, lab only
	terraform -chdir=$(TF_DIR) destroy -input=false -auto-approve

grc: ## Regenere les matrices et l'inventaire des politiques / Regenerate matrices and policy inventory
	python3 scripts/grc/check-policy-metadata.py
	python3 scripts/grc/generate-matrix.py

policy-test: ## Tests des politiques OPA et Kyverno / OPA and Kyverno policy tests
	opa check --strict policies/
	opa test policies/
	kyverno test policies/kubernetes/kyverno/tests
	conftest test --all-namespaces -p policies/kubernetes --ignore '.*kyverno.*' app/demo/k8s/*.yaml

vms: ## Cree les VMs du laboratoire (VMware, module vmware_vm) / Create the lab VMs
	bash scripts/setup/fetch-ova.sh
	terraform -chdir=infra/terraform/envs/vmware init -input=false -reconfigure -backend-config=backend.hcl
	terraform -chdir=infra/terraform/envs/vmware apply -input=false

k8s-test: ## Cluster k3d local, Kyverno et application demo / Local k3d cluster, Kyverno and demo app
	bash scripts/setup/k3d-up.sh

scenarios: ## Les 5 scenarios de non-conformite et leur rapport / The 5 scenarios and their report
	bash tests/scenarios/run-all.sh

drift: ## Detection de derive a la demande (Lambda + OPNsense) / On-demand drift detection
	aws --endpoint-url http://localhost:4566 lambda invoke --function-name badger-lab-drift-detector --cli-read-timeout 180 /tmp/badger-drift.json >/dev/null && cat /tmp/badger-drift.json
	python3 pipeline/scripts/opnsense-drift.py || true

bootstrap: ## Deploiement complet depuis un poste vierge, une seule commande / Full deployment, one command
	bash scripts/setup/bootstrap.sh

clean: ## Supprime les fichiers temporaires Terraform / Remove Terraform temp files
	find infra/terraform -name 'tfplan.binary' -delete -o -name 'tfplan.json' -delete
