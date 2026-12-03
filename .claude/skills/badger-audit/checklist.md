# What to look for

Check every category. For each one: search the code, open each hit, keep only what is confirmed.

## 1. Secrets

- API keys, tokens and passwords written in code or config: `api_key = "..."`, `password: ...`,
  `Authorization: Bearer ...`
- Known formats: AWS `AKIA...`, GitHub `ghp_` / `github_pat_`, Slack `xox...`, Stripe `sk_live_`,
  Google `AIza...`, JWTs `eyJ...`
- Private keys: `-----BEGIN ... PRIVATE KEY-----`
- Committed `.env` files and connection strings with a password (`postgres://user:pass@...`)

Not a finding: values read from the environment (`os.environ`, `process.env`, `${VAR}`) and obvious
placeholders.

## 2. Vulnerable dependencies

- Read every manifest and lock file. Note the pinned versions.
- Report a version only if you know a public advisory (CVE or GHSA) that affects it, and cite the
  identifier and the first fixed version. If you are not sure, do not invent one: put the manifest
  in "Coverage" as needing a scanner.
- Unpinned or wildcard versions (`*`, `latest`, no version) are a LOW finding.

## 3. Injection

- **SQL**: queries built with f-strings, `+`, `%` or `.format()` and then executed.
  Fix: parameterised queries.
- **Command**: `subprocess` with `shell=True`, `os.system`, `child_process.exec` with user input.
  Fix: argument lists, no shell.
- **Code**: `eval`, `exec`, `new Function`, `pickle.loads` / `yaml.load` / `yaml.full_load` on
  untrusted data. Fix: `json.loads`, `yaml.safe_load`.
- **Path traversal**: user input joined into a file path without checking it.
- **XSS**: user input written to HTML without escaping (`innerHTML`, `|safe`, `dangerouslySetInnerHTML`).
- **SSRF**: a URL from the user fetched by the server.

## 4. Cryptography and transport

- MD5 or SHA-1 used for passwords. Fix: argon2, bcrypt or scrypt.
- TLS checks disabled: `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true`.
- Hard-coded keys or IVs, `random` used for tokens (use `secrets` / `crypto.randomBytes`).

## 5. Authentication and access

- Routes that change data without an authentication check.
- An object fetched by an id from the request without checking it belongs to the user (IDOR).
- JWTs accepted without signature check, or with `alg: none`.

## 6. Configuration

- Debug mode on in production: `DEBUG = True`, `app.run(debug=True)`.
- CORS open to everyone with credentials (`*` and `allow_credentials`).
- Docker: container running as root, `latest` tag, secrets passed in `ENV` or `ARG`.
- Kubernetes: `privileged: true`, no `runAsNonRoot`, `hostPath`, no resource limits.
- CI: third-party actions not pinned to a commit, `pull_request_target` checking out untrusted code,
  secrets printed in logs.

# Severity scale

| Severity | When |
|---|---|
| CRITICAL | Exploitable now with no access needed, or a live secret: remote code execution, leaked production credentials |
| HIGH | Exploitable with little effort: SQL or command injection on user input, auth bypass, a dependency with a known critical CVE |
| MEDIUM | Needs extra conditions, or weakens a defence: weak password hash, TLS check off, debug mode, permissive CORS |
| LOW | Hardening and hygiene: unpinned versions, missing resource limits, verbose errors |
