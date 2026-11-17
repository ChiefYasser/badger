# FR : Module serverless : trois fonctions Lambda (Python 3.12) et leur evenementiel.
#        drift-detector    : EventBridge toutes les 10 minutes (CTL-DRF-01, scenario S4)
#        evidence-collector: notification S3 a chaque manifest.json du bucket de preuves (CTL-GOV-02)
#        alert-enricher    : abonne au sujet SNS des alertes, enrichit avec Ollama (assistance IA)
#      Chaque fonction a son role IAM minimal, un groupe de journaux chiffre, des variables chiffrees
#      par la cle KMS du projet et le tracage actif (politique lambda_hardened).
# EN : Serverless module: three Lambda functions (Python 3.12) and their event wiring.
#        drift-detector    : EventBridge every 10 minutes (CTL-DRF-01, scenario S4)
#        evidence-collector: S3 notification on every manifest.json in the evidence bucket (CTL-GOV-02)
#        alert-enricher    : subscribed to the alerts SNS topic, enriches with Ollama (AI assistance)
#      Every function has a minimal IAM role, an encrypted log group, environment variables encrypted
#      with the project KMS key and active tracing (lambda_hardened policy).
# Source : https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/lambda_function

locals {
  tags = merge(var.tags, { Module = "serverless" })
  functions = {
    drift-detector = {
      description = "Detection de derive cloud toutes les 10 min / Cloud drift detection every 10 min"
      timeout     = 60
      environment = {
        STATE_BUCKET     = var.state_bucket
        STATE_KEY        = var.state_key
        EVIDENCE_BUCKET  = var.evidence_bucket
        TOPIC_ARN        = aws_sns_topic.alerts.arn
        ENVIRONMENT      = var.environment
        PUSHGATEWAY_URL  = var.pushgateway_url
        AWS_ENDPOINT_URL = var.aws_endpoint
      }
    }
    evidence-collector = {
      description = "Verification d'integrite des lots de preuves / Evidence bundle integrity check"
      timeout     = 60
      environment = {
        EVIDENCE_BUCKET  = var.evidence_bucket
        TOPIC_ARN        = aws_sns_topic.alerts.arn
        AWS_ENDPOINT_URL = var.aws_endpoint
      }
    }
    alert-enricher = {
      description = "Enrichissement des alertes par le modele local / Alert enrichment by the local model"
      timeout     = 150
      environment = {
        EVIDENCE_BUCKET  = var.evidence_bucket
        OLLAMA_URL       = var.ollama_url
        OLLAMA_MODEL     = var.ollama_model
        AWS_ENDPOINT_URL = var.aws_endpoint
      }
    }
  }
}

# ---- FR : Sujet des alertes / EN : Alerts topic ------------------------------------------------

resource "aws_sns_topic" "alerts" {
  name              = "${var.name_prefix}-alerts"
  kms_master_key_id = var.kms_key_arn

  tags = merge(local.tags, { Name = "${var.name_prefix}-alerts" })
}

# ---- FR : Paquets des fonctions / EN : Function packages ---------------------------------------

data "archive_file" "function" {
  for_each = local.functions

  type        = "zip"
  source_dir  = "${path.module}/functions/${each.key}"
  output_path = "${path.module}/.build/${each.key}.zip"
}

# ---- FR : Roles IAM, un par fonction, moindre privilege (CTL-IAM-01) / EN : One least-privilege role per function

data "aws_iam_policy_document" "assume_lambda" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "function" {
  for_each = local.functions

  name               = "${var.name_prefix}-role-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.assume_lambda.json

  tags = local.tags
}

data "aws_iam_policy_document" "common" {
  for_each = local.functions

  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.function[each.key].arn}:*"]
  }

  statement {
    sid       = "Trace"
    actions   = ["xray:PutTraceSegments", "xray:PutTelemetryRecords"]
    resources = ["*"]
  }

  statement {
    sid       = "Kms"
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [var.kms_key_arn]
  }
}

data "aws_iam_policy_document" "drift_detector" {
  statement {
    sid       = "ReadState"
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.state_bucket}/${var.state_key}"]
  }

  statement {
    sid       = "WriteDriftReports"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.evidence_bucket}/drift/*"]
  }

  statement {
    sid       = "ObserveResources"
    actions   = ["ec2:DescribeSecurityGroups", "ec2:DescribeInstances", "s3:GetBucketPublicAccessBlock", "s3:GetEncryptionConfiguration"]
    resources = ["*"]
  }

  statement {
    sid       = "Alert"
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.alerts.arn]
  }
}

data "aws_iam_policy_document" "evidence_collector" {
  statement {
    sid       = "ReadBundles"
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.evidence_bucket}/*"]
  }

  statement {
    sid       = "WriteIndex"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.evidence_bucket}/index/*"]
  }

  statement {
    sid       = "Alert"
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.alerts.arn]
  }
}

data "aws_iam_policy_document" "alert_enricher" {
  statement {
    sid       = "WriteIncidents"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.evidence_bucket}/incidents/*"]
  }
}

locals {
  specific_policies = {
    drift-detector     = data.aws_iam_policy_document.drift_detector.json
    evidence-collector = data.aws_iam_policy_document.evidence_collector.json
    alert-enricher     = data.aws_iam_policy_document.alert_enricher.json
  }
}

resource "aws_iam_role_policy" "common" {
  for_each = local.functions

  name   = "${var.name_prefix}-policy-${each.key}-common"
  role   = aws_iam_role.function[each.key].id
  policy = data.aws_iam_policy_document.common[each.key].json
}

resource "aws_iam_role_policy" "specific" {
  for_each = local.functions

  name   = "${var.name_prefix}-policy-${each.key}"
  role   = aws_iam_role.function[each.key].id
  policy = local.specific_policies[each.key]
}

# ---- FR : Journaux et fonctions / EN : Logs and functions ---------------------------------------

resource "aws_cloudwatch_log_group" "function" {
  for_each = local.functions

  name              = "/aws/lambda/${var.name_prefix}-${each.key}"
  retention_in_days = 365
  kms_key_id        = var.kms_key_arn

  tags = local.tags
}

resource "aws_lambda_function" "function" {
  for_each = local.functions

  function_name    = "${var.name_prefix}-${each.key}"
  description      = each.value.description
  role             = aws_iam_role.function[each.key].arn
  handler          = "handler.handler"
  runtime          = "python3.12"
  filename         = data.archive_file.function[each.key].output_path
  source_code_hash = data.archive_file.function[each.key].output_base64sha256
  timeout          = each.value.timeout
  memory_size      = 256
  kms_key_arn      = var.kms_key_arn

  environment {
    variables = each.value.environment
  }

  tracing_config {
    mode = "Active"
  }

  tags = merge(local.tags, { Name = "${var.name_prefix}-${each.key}" })

  depends_on = [aws_cloudwatch_log_group.function]
}

# ---- FR : Evenementiel / EN : Event wiring --------------------------------------------------------

# FR : drift-detector toutes les 10 minutes (indicateur : detection < 15 min).
# EN : drift-detector every 10 minutes (indicator: detection < 15 min).
resource "aws_cloudwatch_event_rule" "drift" {
  name                = "${var.name_prefix}-drift-every-10-min"
  description         = "Detection de derive planifiee / Scheduled drift detection"
  schedule_expression = "rate(10 minutes)"

  tags = local.tags
}

resource "aws_cloudwatch_event_target" "drift" {
  rule = aws_cloudwatch_event_rule.drift.name
  arn  = aws_lambda_function.function["drift-detector"].arn
}

resource "aws_lambda_permission" "drift" {
  statement_id  = "AllowEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.function["drift-detector"].function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.drift.arn
}

# FR : evidence-collector sur chaque manifest.json du bucket de preuves.
# EN : evidence-collector on every manifest.json in the evidence bucket.
resource "aws_lambda_permission" "evidence" {
  statement_id  = "AllowS3"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.function["evidence-collector"].function_name
  principal     = "s3.amazonaws.com"
  source_arn    = "arn:aws:s3:::${var.evidence_bucket}"
}

resource "aws_s3_bucket_notification" "evidence" {
  bucket = var.evidence_bucket

  lambda_function {
    lambda_function_arn = aws_lambda_function.function["evidence-collector"].arn
    events              = ["s3:ObjectCreated:*"]
    filter_suffix       = "manifest.json"
  }

  depends_on = [aws_lambda_permission.evidence]
}

# FR : alert-enricher abonne au sujet des alertes. / EN : alert-enricher subscribed to the alerts topic.
resource "aws_sns_topic_subscription" "enricher" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "lambda"
  endpoint  = aws_lambda_function.function["alert-enricher"].arn
}

resource "aws_lambda_permission" "enricher" {
  statement_id  = "AllowSns"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.function["alert-enricher"].function_name
  principal     = "sns.amazonaws.com"
  source_arn    = aws_sns_topic.alerts.arn
}
