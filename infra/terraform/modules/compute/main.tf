# FR : Module compute : instance applicative cloud durcie et son role IAM au moindre privilege.
#      Controles : CTL-NET-02 (pas d'IP publique), CTL-CRY-01 (volume chiffre KMS), CTL-IAM-01
#      (aucune action ni ressource en joker), CIS AWS 5.6 (IMDSv2 obligatoire).
# EN : Compute module: hardened cloud application instance and its least-privilege IAM role.
#      Controls: CTL-NET-02 (no public IP), CTL-CRY-01 (KMS-encrypted volume), CTL-IAM-01
#      (no wildcard action or resource), CIS AWS 5.6 (IMDSv2 required).
# Source : https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance

locals {
  tags = merge(var.tags, { Module = "compute" })
}

data "aws_iam_policy_document" "assume_ec2" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

# FR : L'instance ne peut qu'ecrire ses rapports dans le prefixe qui lui est reserve et publier ses
#      journaux. Aucune action de lecture des preuves des autres composants.
# EN : The instance may only write its reports to its own prefix and publish its logs. No read access
#      to other components' evidence.
data "aws_iam_policy_document" "app" {
  statement {
    sid       = "WriteOwnEvidence"
    actions   = ["s3:PutObject"]
    resources = ["${var.evidence_bucket_arn}/app/*"]
  }

  statement {
    sid = "PublishLogs"
    actions = [
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["arn:aws:logs:*:*:log-group:/badger/${var.name_prefix}/app:*"]
  }

  statement {
    sid       = "UseProjectKey"
    actions   = ["kms:GenerateDataKey", "kms:Decrypt"]
    resources = [var.kms_key_arn]
  }
}

resource "aws_iam_role" "app" {
  name               = "${var.name_prefix}-role-app"
  assume_role_policy = data.aws_iam_policy_document.assume_ec2.json

  tags = local.tags
}

resource "aws_iam_role_policy" "app" {
  name   = "${var.name_prefix}-policy-app"
  role   = aws_iam_role.app.id
  policy = data.aws_iam_policy_document.app.json
}

resource "aws_iam_instance_profile" "app" {
  name = "${var.name_prefix}-profile-app"
  role = aws_iam_role.app.name

  tags = local.tags
}

resource "aws_cloudwatch_log_group" "app" {
  name              = "/badger/${var.name_prefix}/app"
  retention_in_days = 365
  kms_key_id        = var.kms_key_arn

  tags = local.tags
}

resource "aws_instance" "app" {
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = var.private_subnet_id
  vpc_security_group_ids      = [var.app_sg_id]
  iam_instance_profile        = aws_iam_instance_profile.app.name
  associate_public_ip_address = false
  monitoring                  = true
  ebs_optimized               = true

  # FR : IMDSv2 obligatoire, protege contre le vol d'identifiants par SSRF (CIS AWS 5.6).
  # EN : IMDSv2 required, protects against credential theft through SSRF (CIS AWS 5.6).
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 20
    encrypted             = true
    kms_key_id            = var.kms_key_arn
    delete_on_termination = true
  }

  user_data = <<-EOT
    #cloud-config
    # FR : amorcage minimal, le durcissement complet est realise par Ansible (role cis_level1).
    # EN : minimal bootstrap, full hardening is done by Ansible (cis_level1 role).
    hostname: ${var.name_prefix}-app
    package_update: true
    packages: [unattended-upgrades]
  EOT

  tags = merge(local.tags, { Name = "${var.name_prefix}-app", Zone = "Z2" })

  lifecycle {
    ignore_changes = [ami]
  }
}
