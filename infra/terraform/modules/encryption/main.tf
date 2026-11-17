# FR : Module encryption : cle KMS du projet avec rotation annuelle et politique de cle explicite.
#      Cree en premier, consomme par les modules network (journaux de flux), security (buckets) et
#      compute (volumes). Controle CTL-CRY-01.
# EN : Encryption module: project KMS key with yearly rotation and an explicit key policy. Created
#      first, consumed by the network (flow logs), security (buckets) and compute (volumes) modules.
#      Control CTL-CRY-01.
# Source : https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html

locals {
  tags = merge(var.tags, { Module = "encryption" })
}

data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

# FR : Politique de cle : administration par le compte (politique par defaut documentee par AWS, la
#      ressource "*" designe la cle elle-meme), usage par CloudWatch Logs limite aux groupes /badger/*.
# EN : Key policy: administration by the account (AWS-documented default policy, resource "*" means the
#      key itself), CloudWatch Logs usage limited to /badger/* log groups.
data "aws_iam_policy_document" "kms" {
  # checkov:skip=CKV_AWS_109: politique de cle KMS, la ressource "*" designe la cle elle-meme (modele AWS) / KMS key policy, "*" is the key itself (AWS pattern)
  # checkov:skip=CKV_AWS_111: idem / same
  # checkov:skip=CKV_AWS_356: idem / same
  statement {
    sid       = "AccountAdministration"
    actions   = ["kms:*"]
    resources = ["*"]

    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"]
    }
  }

  statement {
    sid = "CloudWatchLogsUse"
    actions = [
      "kms:Encrypt",
      "kms:Decrypt",
      "kms:ReEncrypt*",
      "kms:GenerateDataKey*",
      "kms:Describe*",
    ]
    resources = ["*"]

    principals {
      type        = "Service"
      identifiers = ["logs.${data.aws_region.current.region}.amazonaws.com"]
    }

    condition {
      test     = "ArnLike"
      variable = "kms:EncryptionContext:aws:logs:arn"
      values   = ["arn:aws:logs:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:log-group:/badger/*"]
    }
  }
}

resource "aws_kms_key" "this" {
  description             = "${var.name_prefix} cle de chiffrement au repos / encryption at rest key"
  deletion_window_in_days = 7
  enable_key_rotation     = true
  policy                  = data.aws_iam_policy_document.kms.json

  tags = merge(local.tags, { Name = "${var.name_prefix}-kms" })
}

resource "aws_kms_alias" "this" {
  name          = "alias/${var.name_prefix}"
  target_key_id = aws_kms_key.this.key_id
}
