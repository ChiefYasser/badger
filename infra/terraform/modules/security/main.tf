# FR : Module security : cle KMS, buckets de journaux et de preuves, groupes de securite par couche.
#      Controles : CTL-CRY-01 (chiffrement au repos), CTL-NET-01 (aucun port d'administration ouvert a
#      Internet), CTL-NET-02 (aucun bucket public), CTL-LOG-01 (journaux d'acces S3),
#      CTL-GOV-02 (preuves immuables par object lock).
# EN : Security module: KMS key, log and evidence buckets, per-tier security groups.
#      Controls: CTL-CRY-01 (encryption at rest), CTL-NET-01 (no admin port open to the Internet),
#      CTL-NET-02 (no public bucket), CTL-LOG-01 (S3 access logs), CTL-GOV-02 (immutable evidence).
# Source : https://registry.terraform.io/providers/hashicorp/aws/latest/docs

locals {
  tags = merge(var.tags, { Module = "security" })
}

# ---- FR : Bucket de journaux d'acces / EN : Access log bucket ----------------------------------

resource "aws_s3_bucket" "logs" {
  # checkov:skip=CKV_AWS_144: replication inter-regions hors perimetre du laboratoire / cross-region replication out of lab scope
  # checkov:skip=CKV_AWS_18: le bucket de journaux ne journalise pas ses propres acces (boucle) / log bucket does not log itself (loop)
  # checkov:skip=CKV2_AWS_62: notifications d'evenements inutiles pour un bucket de journaux / event notifications not needed for a log bucket
  bucket        = "${var.name_prefix}-logs"
  force_destroy = true

  tags = merge(local.tags, { Name = "${var.name_prefix}-logs", DataClassification = "interne" })
}

resource "aws_s3_bucket_versioning" "logs" {
  bucket = aws_s3_bucket.logs.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "logs" {
  bucket = aws_s3_bucket.logs.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = var.kms_key_arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_lifecycle_configuration" "logs" {
  bucket = aws_s3_bucket.logs.id

  rule {
    id     = "expire-logs"
    status = "Enabled"

    filter {}

    expiration {
      days = 365
    }

    noncurrent_version_expiration {
      noncurrent_days = 90
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

# ---- FR : Bucket de preuves (CTL-GOV-02) / EN : Evidence bucket (CTL-GOV-02) --------------------

# FR : Pas de replication inter-regions en laboratoire (une seule region emulee), exigence hors perimetre.
# EN : No cross-region replication in the lab (single emulated region), requirement out of scope.
resource "aws_s3_bucket" "evidence" {
  # checkov:skip=CKV_AWS_144: replication inter-regions hors perimetre du laboratoire / cross-region replication out of lab scope
  # checkov:skip=CKV2_AWS_62: les depots de preuves sont traces par le journal d'acces S3 et le versionnage / evidence uploads are traced by S3 access logs and versioning
  bucket              = "${var.name_prefix}-evidence"
  object_lock_enabled = true
  force_destroy       = true

  tags = merge(local.tags, { Name = "${var.name_prefix}-evidence", DataClassification = "audit" })
}

resource "aws_s3_bucket_versioning" "evidence" {
  bucket = aws_s3_bucket.evidence.id

  versioning_configuration {
    status = "Enabled"
  }
}

# FR : Mode GOVERNANCE : une suppression anticipee exige un droit IAM explicite et laisse une trace.
# EN : GOVERNANCE mode: early deletion requires an explicit IAM permission and leaves a trace.
resource "aws_s3_bucket_object_lock_configuration" "evidence" {
  bucket = aws_s3_bucket.evidence.id

  rule {
    default_retention {
      mode = "GOVERNANCE"
      days = var.evidence_retention_days
    }
  }

  depends_on = [aws_s3_bucket_versioning.evidence]
}

resource "aws_s3_bucket_server_side_encryption_configuration" "evidence" {
  bucket = aws_s3_bucket.evidence.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = var.kms_key_arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_public_access_block" "evidence" {
  bucket                  = aws_s3_bucket.evidence.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# FR : Les versions non courantes des preuves expirent apres la periode de verrouillage.
# EN : Non-current evidence versions expire after the lock period.
resource "aws_s3_bucket_lifecycle_configuration" "evidence" {
  bucket = aws_s3_bucket.evidence.id

  rule {
    id     = "expire-noncurrent-evidence"
    status = "Enabled"

    filter {}

    noncurrent_version_expiration {
      noncurrent_days = var.evidence_retention_days + 30
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_logging" "evidence" {
  bucket        = aws_s3_bucket.evidence.id
  target_bucket = aws_s3_bucket.logs.id
  target_prefix = "s3-access/evidence/"
}

# ---- FR : Groupes de securite par couche / EN : Per-tier security groups -----------------------

# FR : Couche web (Z1) : HTTPS depuis Internet uniquement, sortie vers la couche applicative.
# EN : Web tier (Z1): HTTPS from the Internet only, egress to the application tier.
resource "aws_security_group" "web" {
  # checkov:skip=CKV2_AWS_5: rattache a l'ingress k3s (VM) hors emulateur / attached to the k3s ingress (VM) outside the emulator
  name        = "${var.name_prefix}-sg-web"
  description = "Couche web, HTTPS entrant uniquement / Web tier, inbound HTTPS only"
  vpc_id      = var.vpc_id

  tags = merge(local.tags, { Name = "${var.name_prefix}-sg-web", Zone = "Z1" })
}

resource "aws_vpc_security_group_ingress_rule" "web_https" {
  security_group_id = aws_security_group.web.id
  description       = "HTTPS depuis Internet / HTTPS from the Internet"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"

  tags = local.tags
}

resource "aws_vpc_security_group_egress_rule" "web_to_app" {
  security_group_id            = aws_security_group.web.id
  description                  = "Vers la couche applicative / To the application tier"
  ip_protocol                  = "tcp"
  from_port                    = 8080
  to_port                      = 8080
  referenced_security_group_id = aws_security_group.app.id

  tags = local.tags
}

# FR : Couche applicative (Z2) : trafic depuis la couche web, SSH depuis la zone CI/CD seulement.
# EN : Application tier (Z2): traffic from the web tier, SSH from the CI/CD zone only.
resource "aws_security_group" "app" {
  # checkov:skip=CKV2_AWS_5: rattache a aws_instance.app dans le module compute (lien inter-modules non suivi par le graphe Checkov) / attached to aws_instance.app in the compute module (cross-module link not followed by the Checkov graph)
  name        = "${var.name_prefix}-sg-app"
  description = "Couche applicative / Application tier"
  vpc_id      = var.vpc_id

  tags = merge(local.tags, { Name = "${var.name_prefix}-sg-app", Zone = "Z2" })
}

resource "aws_vpc_security_group_ingress_rule" "app_from_web" {
  security_group_id            = aws_security_group.app.id
  description                  = "Depuis la couche web / From the web tier"
  ip_protocol                  = "tcp"
  from_port                    = 8080
  to_port                      = 8080
  referenced_security_group_id = aws_security_group.web.id

  tags = local.tags
}

resource "aws_vpc_security_group_ingress_rule" "app_ssh_admin" {
  for_each = toset(var.admin_cidrs)

  security_group_id = aws_security_group.app.id
  description       = "SSH depuis la zone CI/CD / SSH from the CI/CD zone"
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
  cidr_ipv4         = each.value

  tags = local.tags
}

resource "aws_vpc_security_group_egress_rule" "app_to_db" {
  security_group_id            = aws_security_group.app.id
  description                  = "Vers la base de donnees cloud / To the cloud database"
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
  referenced_security_group_id = aws_security_group.db.id

  tags = local.tags
}

resource "aws_vpc_security_group_egress_rule" "app_to_onprem_db" {
  for_each = toset(var.onprem_cidrs)

  security_group_id = aws_security_group.app.id
  description       = "Vers la base on-premise par le tunnel / To the on-premise database through the tunnel"
  ip_protocol       = "tcp"
  from_port         = 5432
  to_port           = 5432
  cidr_ipv4         = each.value

  tags = local.tags
}

resource "aws_vpc_security_group_egress_rule" "app_https_out" {
  security_group_id = aws_security_group.app.id
  description       = "Mises a jour et depots de paquets / Updates and package repositories"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"

  tags = local.tags
}

# FR : Couche donnees (Z2 restreinte) : PostgreSQL depuis la couche applicative uniquement.
# EN : Data tier (restricted Z2): PostgreSQL from the application tier only.
resource "aws_security_group" "db" {
  # checkov:skip=CKV2_AWS_5: rattache a la base de donnees (VM) hors emulateur / attached to the database (VM) outside the emulator
  name        = "${var.name_prefix}-sg-db"
  description = "Couche donnees / Data tier"
  vpc_id      = var.vpc_id

  tags = merge(local.tags, { Name = "${var.name_prefix}-sg-db", Zone = "Z2" })
}

resource "aws_vpc_security_group_ingress_rule" "db_from_app" {
  security_group_id            = aws_security_group.db.id
  description                  = "PostgreSQL depuis la couche applicative / PostgreSQL from the application tier"
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
  referenced_security_group_id = aws_security_group.app.id

  tags = local.tags
}
