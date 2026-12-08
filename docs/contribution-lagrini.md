# Contribution: Mohamed Abdellah LAGRINI

What I added to BADGER, in two branches, and how each piece was checked. The pipeline, the
infrastructure, the website and both skills' first versions are Yasser NMAR's work; this file only
covers what I added on top.

## Branch `feat/skill-tests`: the pipeline tests the skills

The pipeline diagram in `docs/diagrams/source/build.py` labels stage 5 "Skill Tests / Vulnerable
sample project" and the pipeline had neither. I filled that gap, keeping the design decision behind
commit `063eed2`: the skills stayed markdown read by an agent, so I did not bring back the Python
scanner that was reverted with it.

| Added | Where |
|---|---|
| A manifest extractor that describes each skill as JSON | `tests/skill_manifest.py` |
| Eight rules every skill must pass, in the `badger.skills` namespace | `policies/skills.rego` |
| A unit test for each of the eight rules | `policies/skills_test.rego` |
| The contract test: safety rules still written, size budget, planted flaws intact, scanner exclusions present | `tests/check_skills.py` |
| The sample project the diagram promised, with its exclusions | `examples/vulnerable-app/`, `.gitleaks.toml`, `.semgrepignore` |
| Two steps in stage 3 and one in stage 4 | `.github/workflows/pipeline.yml` |

**Checked locally**, with the tool versions the pipeline pins:

- `conftest verify`: 12 rule tests pass (4 Cloudflare, 8 skills).
- `conftest test --namespace badger.skills`: 16 checks pass on the two real skills. A deliberately
  broken manifest is refused with 5 distinct denials, so the gate bites.
- Each scanner exclusion was measured in both directions. With `examples/vulnerable-app/` exposed:
  Gitleaks 1 leak, Semgrep 5 blocking findings, Trivy 4 vulnerabilities (3 critical, 1 high). With
  the exclusions in place: 0, 0, 0. None of the three is decorative.
- Stages 1, 2, 3 and 4 all run green on the branch.

**Not checked:** GitHub Actions itself. The workflow only runs on `push` to `main` and on a pull
request to `main`, so a branch push does not trigger it. Stages 5, 6 and 7 deploy to the live VPS
and were deliberately not run.

## Branch `feat/iso27001-coverage`: the ISO 27001 skill covers all of Annex A

`/badger-iso27001` is the skill I own. Counted exactly, the previous `controls.md` did this:

| | Controls |
|---|---|
| Assessed one by one, in a table | 31 |
| Swept into the "Always NOT ASSESSABLE" paragraph (people 6.1 to 6.8, physical 7.1 to 7.14, the remaining organisational) | 49 |
| Never mentioned at all, in neither the tables nor the paragraph | 13 |
| **Addressed in some way** | **80 of 93** |

So it was not "31 covered and 62 ignored". It assessed 31, dismissed 49 as groups, and lost 13:
8.1, 8.3, 8.6, 8.10, 8.11, 8.14, 8.17, 8.18, 8.19, 8.21, 8.23, 8.30 and 8.34. All thirteen are
technological, and all but two of them can be evidenced from a repository, which is why they are
the part that mattered most.

Two problems, then. A blanket paragraph is not an assessment, and three of the controls it swept
away (6.7, 6.8 and 7.10) can in fact be evidenced in code. And a standard cannot be half present in
a file that claims to cover it.

`controls.md` now goes through Annex A control by control. **63 controls** have evidence to look for
in a repository. The remaining **30** are reported NOT ASSESSABLE with the reason for that control,
not with a blanket note about a theme.

The split is not by theme, because the themes are not that clean:

- Two people controls are evidenced in code: 6.7 remote working, from the VPN and SSH
  configuration, and 6.8 event reporting, from the reporting channel and alert routing.
- One physical control is partly evidenced: 7.10 storage media, from encryption at rest declared in
  infrastructure code. It says in the row that COVERED is almost never right there.
- In the other direction, nine organisational controls cannot be evidenced from code at all: 5.4,
  5.5, 5.6, 5.10, 5.11, 5.19, 5.20, 5.22 and 5.35. They need signed agreements, attestations or an
  independent reviewer's report.

| Added | Where |
|---|---|
| All 93 controls, in two lists per theme | `.claude/skills/badger-iso27001/controls.md` |
| Step 3 and the limits rule rewritten for the two lists | `.claude/skills/badger-iso27001/SKILL.md` |
| A report that must add up to 93, with a per-theme table | `.claude/skills/badger-iso27001/template.md` |
| A sample project with evidence for 41 controls and a declared gap on 22 | `examples/iso-evidence/` |
| The test: 93 controls once each, counts consistent across four files, fixture intact | `tests/check_skill_iso27001.py` |
| One step in stage 4 | `.github/workflows/pipeline.yml` |

**Checked locally:**

- 93 controls present exactly once, no invented number, every row carrying evidence or a reason.
- 63 assessable plus 30 not assessable, with every section heading's declared count recounted.
- The same 93, 63 and 30 in `SKILL.md`, `template.md`, `README.md` and `site/index.html`. Those last
  two are maintained by hand and had already gone stale once, so the test now holds them together.
- Every one of the 63 assessable controls is either evidenced or listed as a gap in the fixture, and
  every cited piece of evidence is still at the line that cites it.
- The fixture is good code, not just claimed to be: exposed to the scanners it reports 0 leaks,
  0 Semgrep findings over 428 rules and 0 Trivy misconfigurations at HIGH and CRITICAL.

**Not checked:** whether the skill reaches the right status for each control. That is judgement and
it is read, not asserted. The pipeline guarantees the skill addresses all 93, that nothing is
dismissed in bulk, that every count the project prints is the real one, and that the fixture is
intact.

## Order of merge

`feat/iso27001-coverage` is branched from `feat/skill-tests`, so the first should be merged first.
Both touch `README.md` and stage 4 of `.github/workflows/pipeline.yml`. If they need to go in
separately, rebasing the second onto `main` is the only work involved.

## Still to agree with Yasser

`docs/backlog.md` lists B01 to B23 with no owner column. Adding one, and naming who takes each item,
avoids two people writing the same file twice.
