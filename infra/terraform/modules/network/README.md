# Module `network`

Cree le reseau du site cloud : un VPC, un sous-reseau public (DMZ, zone Z1), un sous-reseau prive
(zone Z2), une passerelle Internet reservee au sous-reseau public, et la journalisation complete des flux
dans CloudWatch Logs.

## Decisions de securite

| Decision | Controle | Reference |
|---|---|---|
| Aucune IP publique attribuee automatiquement | CTL-NET-02 | CIS AWS Foundations 5.x, ISO 27001 A.8.20 |
| Groupe de securite par defaut vide | CTL-NET-03 | CIS AWS Foundations 5.4 |
| Journaux de flux actives, retention 365 jours | CTL-LOG-01 | CIS AWS Foundations 3.7, ISO 27001 A.8.15 |
| Sous-reseau prive sans route vers Internet | CTL-NET-02 | Zones de confiance Z2 |

## Entrees

| Nom | Type | Defaut | Description |
|---|---|---|---|
| `name_prefix` | string | | Prefixe `badger-<env>` |
| `vpc_cidr` | string | `10.20.0.0/16` | CIDR du VPC |
| `public_subnet_cidr` | string | `10.20.1.0/24` | Sous-reseau public |
| `private_subnet_cidr` | string | `10.20.2.0/24` | Sous-reseau prive |
| `availability_zone` | string | `eu-west-3a` | Zone de disponibilite |
| `flow_logs_retention_days` | number | `365` | Retention CloudWatch (>= 30) |
| `kms_key_arn` | string | `null` | Cle KMS du groupe de journaux |
| `tags` | map(string) | `{}` | Etiquettes communes |

## Sorties

`vpc_id`, `vpc_cidr`, `public_subnet_id`, `private_subnet_id`, `flow_log_group_name`,
`default_security_group_id`.
