# Security policy

## Scope

This policy covers the `orders` service, its infrastructure code and its pipeline. It is reviewed
every six months by the service owner named in `CODEOWNERS`.

## Rules we hold ourselves to

- No credential is ever committed. Secrets come from the CI secret store at build time and from the
  environment at run time.
- Every dependency and every CI action is pinned. Nothing floats on a tag.
- Every change reaches production through a pull request that another person approved and that the
  pipeline passed.
- Containers run as a non-root user, with a read-only root filesystem and no added capabilities.
- Traffic is TLS only, with a minimum version of 1.2. Certificate verification is never disabled.

## Reporting a vulnerability

Send the details to `security@orders.example.test`. You get an acknowledgement within two working
days and a decision within ten. Please do not open a public issue for a vulnerability.

If you are a member of the team and you see something that looks like an incident, do not wait to be
sure: report it in the same channel. A false alarm costs ten minutes.

## When something happens

The first responder follows [`docs/runbook.md`](docs/runbook.md): contain, assess the severity,
decide whether to roll back, then write up what happened. Severity and routing are defined with the
alert rules.
