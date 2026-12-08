# Template for compliance.md

Copy this layout. Replace everything in `<...>`. In "Assessed controls", list MISSING first, then
PARTIAL, then COVERED, each group in control number order.

````markdown
# ISO/IEC 27001:2022 gap assessment: <project name>

Date: <YYYY-MM-DD> · Assessed by: BADGER `/badger-iso27001`

> This is a gap assessment of a repository, not a certification. Only an accredited certification
> body can certify an organisation's information security management system.

## Summary

| Status | Count |
|---|---|
| COVERED | <n> |
| PARTIAL | <n> |
| MISSING | <n> |
| NOT ASSESSABLE | <n> |
| **Total** | **93** |

<Two or three sentences: the strongest area, the biggest gap, and what to do first.>

## Assessed controls

### <control number> <title>: <STATUS>

**Evidence:** `<path/to/file>:<line>`, <what it shows> (or "none found")
**Missing:** <the part of the control that is not met, or "nothing">
**Next step:** <one concrete action, for example "add Trivy to CI and fail on HIGH">

<Repeat for each of the 63 assessable controls of controls.md.>

## Not assessable from a repository

The 30 controls a repository cannot prove or disprove, with the reason from `controls.md`. One line
each, in control number order, so nothing is hidden behind a theme.

| Control | Title | Why not |
|---|---|---|
| 5.4 | <title> | <reason from controls.md> |
| <...> | <...> | <...> |

| Theme | Assessed | Not assessable | Total |
|---|---|---|---|
| Organisational (5) | <n> | 9 | 37 |
| People (6) | <n> | 6 | 8 |
| Physical (7) | <n> | 13 | 14 |
| Technological (8) | <n> | 2 | 34 |
| **All** | **63** | **30** | **93** |

## Inputs

- **Files reviewed:** <n>
- **Security audit used:** <`audit.md` of <date>, or "none: run /badger-audit for vulnerability evidence">
````
