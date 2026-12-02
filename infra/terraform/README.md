# Terraform: Cloudflare policies

Manages the security settings of the `snmi.sarl` zone. The DNS record is only read.

- TLS: SSL mode Full (strict), minimum TLS 1.2, TLS 1.3, always HTTPS.
- WAF: two custom rules that apply only to `badger.snmi.sarl` (read-only methods, no probes for `/.env`, `/.git`, admin paths).

```bash
export CLOUDFLARE_API_TOKEN=...      # typed in the terminal, never written in a file
terraform init
terraform plan                       # shows the changes, applies nothing
terraform apply
```
