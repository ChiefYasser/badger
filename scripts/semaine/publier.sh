#!/usr/bin/env bash
# FR : Publie le travail d'une semaine : pousse la branche week-0N et ouvre la pull request vers main
#      avec le compte rendu comme description. A executer avant le dimanche 18h00 (heure du Maroc).
#      Usage : bash scripts/semaine/publier.sh 2
# EN : Publishes one week of work: pushes branch week-0N and opens the pull request to main with the
#      weekly report as description. Run before Sunday 18:00 (Morocco time).
#      Usage: bash scripts/semaine/publier.sh 2
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: $0 <numero de semaine / week number>" >&2
  exit 1
fi

WEEK="$(printf '%02d' "$1")"
BRANCH="week-${WEEK}"
REPORT="docs/suivi/semaine-${WEEK}.md"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

if ! git rev-parse --verify "${BRANCH}" >/dev/null 2>&1; then
  echo "branche ${BRANCH} introuvable / branch ${BRANCH} not found" >&2
  exit 1
fi

echo "==> Verification des secrets / Secrets check"
gitleaks git --config .gitleaks.toml --redact --no-banner --log-opts="main..${BRANCH}" . >/dev/null
echo "    aucun secret / no secret"

echo "==> Push de ${BRANCH}"
git push -u origin "${BRANCH}"

if gh pr view "${BRANCH}" >/dev/null 2>&1; then
  echo "==> Pull request deja ouverte / Pull request already open"
  gh pr view "${BRANCH}" --json url --jq .url
else
  echo "==> Ouverture de la pull request / Opening the pull request"
  gh pr create --base main --head "${BRANCH}" \
    --title "Semaine ${WEEK}" \
    --body-file "${REPORT}" \
    --reviewer ChiefYasser
fi

echo
echo "Rappel / Reminder : Yasser relit et approuve, puis fusion par « Squash and merge » ou « Merge »."
echo "Ne jamais utiliser rebase ni force push (regle d'or n° 3). / Never rebase nor force push (golden rule 3)."
