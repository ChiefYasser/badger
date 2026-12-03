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

<Two or three sentences: the strongest area, the biggest gap, and what to do first.>

## Assessed controls

### <control number> <title>: <STATUS>

**Evidence:** `<path/to/file>:<line>`, <what it shows> (or "none found")
**Missing:** <the part of the control that is not met, or "nothing">
**Next step:** <one concrete action, for example "add Trivy to CI and fail on HIGH">

<Repeat for every control of controls.md.>

## Not assessable from a repository

| Theme | Controls | Why |
|---|---|---|
| People | 6.1 to 6.8 | Need HR records and interviews |
| Physical | 7.1 to 7.14 | Need a site visit |
| Organisational | <numbers> | Need signed documents and interviews |

## Inputs

- **Files reviewed:** <n>
- **Security audit used:** <`audit.md` of <date>, or "none: run /badger-audit for vulnerability evidence">
````
