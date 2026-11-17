#!/usr/bin/env python3
"""FR : Pousse les metriques du pipeline et de la conformite vers le Pushgateway Prometheus (tableau de
     bord « resultats du pipeline » et « conformite », alertes PipelineFailed, ComplianceBelowTarget) :
       badger_pipeline_result{workflow,environment}   1 succes, 0 echec
       badger_pipeline_duration_seconds
       badger_policy_violations_total                 violations bloquees par Conftest (compteur)
       badger_controls_total / badger_controls_implemented  (governance/couverture.json)
       badger_risk_criticality{phase="initiale|residuelle"} (governance/couverture.json)
       badger_policies_total (governance/politiques.json)
EN : Pushes pipeline and compliance metrics to the Prometheus Pushgateway ("pipeline results" and
     "compliance" dashboards, PipelineFailed and ComplianceBelowTarget alerts). Metric names above.

Usage : python3 pipeline/scripts/push-metrics.py --workflow deploy --environment lab --result 1 \
          [--violations N] [--duration S] [--conftest tests/resultats/opa/conftest-lab.json]
Variable : PUSHGATEWAY_URL (defaut http://10.20.2.10:30091 via le tunnel, ou http://localhost:9091)
"""

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def count_conftest_failures(path):
    """FR : Compte les echecs d'un rapport Conftest JSON. / EN : Counts failures in a Conftest JSON report."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    return sum(len(item.get("failures", [])) for item in data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--environment", default="lab")
    parser.add_argument("--result", type=int, required=True, help="1 succes, 0 echec")
    parser.add_argument("--duration", type=float, default=0.0)
    parser.add_argument("--violations", type=int, default=None)
    parser.add_argument("--conftest", default=None)
    parser.add_argument("--url", default=os.environ.get("PUSHGATEWAY_URL", "http://localhost:9091"))
    args = parser.parse_args()

    violations = args.violations
    if violations is None:
        violations = count_conftest_failures(args.conftest) if args.conftest else 0

    lines = [
        "# TYPE badger_pipeline_result gauge",
        f'badger_pipeline_result{{workflow="{args.workflow}",environment="{args.environment}"}} {args.result}',
        "# TYPE badger_pipeline_duration_seconds gauge",
        f'badger_pipeline_duration_seconds{{workflow="{args.workflow}",environment="{args.environment}"}} {args.duration}',
        "# TYPE badger_policy_violations_total counter",
        f'badger_policy_violations_total{{workflow="{args.workflow}",environment="{args.environment}"}} {violations}',
    ]

    coverage_file = ROOT / "governance" / "couverture.json"
    if coverage_file.exists():
        cov = json.loads(coverage_file.read_text(encoding="utf-8"))
        implemented = cov.get("controles_par_statut", {}).get("implemente", 0) + cov.get("controles_par_statut", {}).get("verifie", 0)
        lines += [
            "# TYPE badger_controls_total gauge",
            f"badger_controls_total {cov.get('controles_total', 0)}",
            "# TYPE badger_controls_implemented gauge",
            f"badger_controls_implemented {implemented}",
            "# TYPE badger_risk_criticality gauge",
            f'badger_risk_criticality{{phase="initiale"}} {cov.get("risques_criticite_initiale", 0)}',
            f'badger_risk_criticality{{phase="residuelle"}} {cov.get("risques_criticite_residuelle", 0)}',
        ]
    policies_file = ROOT / "governance" / "politiques.json"
    if policies_file.exists():
        policies = json.loads(policies_file.read_text(encoding="utf-8"))
        lines += ["# TYPE badger_policies_total gauge", f"badger_policies_total {len(policies)}"]

    body = ("\n".join(lines) + "\n").encode("utf-8")
    url = f"{args.url.rstrip('/')}/metrics/job/badger_pipeline/instance/{args.environment}"
    request = urllib.request.Request(url, data=body, method="PUT", headers={"Content-Type": "text/plain"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            print(f"metriques poussees / metrics pushed ({response.status}) vers {url}")
    except OSError as exc:
        # FR : la supervision ne doit jamais bloquer le pipeline. / EN : monitoring must never block the pipeline.
        print(f"Pushgateway injoignable, metriques ignorees / unreachable, metrics skipped: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
