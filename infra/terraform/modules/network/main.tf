# FR : Module network : VPC cloud, sous-reseaux, routage et journalisation des flux.
#      Controles couverts : CTL-NET-02 (pas d'IP publique par defaut), CTL-LOG-01 (journaux de flux
#      actives), CTL-NET-03 (groupe de securite par defaut sans regle, CIS AWS Foundations 5.4).
# EN : Network module: cloud VPC, subnets, routing and flow logging.
#      Controls covered: CTL-NET-02 (no public IP by default), CTL-LOG-01 (flow logs enabled),
#      CTL-NET-03 (default security group without rules, CIS AWS Foundations 5.4).
# Source : https://registry.terraform.io/providers/hashicorp/aws/latest/docs

locals {
  tags = merge(var.tags, {
    Module = "network"
  })
}

resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = merge(local.tags, { Name = "${var.name_prefix}-vpc" })
}

# FR : Le groupe de securite par defaut est vide, aucun flux implicite (CIS AWS 5.4).
# EN : The default security group is empty, no implicit traffic (CIS AWS 5.4).
resource "aws_default_security_group" "this" {
  vpc_id = aws_vpc.this.id

  tags = merge(local.tags, { Name = "${var.name_prefix}-sg-default-deny" })
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.public_subnet_cidr
  availability_zone       = var.availability_zone
  map_public_ip_on_launch = false

  tags = merge(local.tags, {
    Name = "${var.name_prefix}-subnet-public"
    Zone = "Z1-dmz-cloud"
  })
}

resource "aws_subnet" "private" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.private_subnet_cidr
  availability_zone       = var.availability_zone
  map_public_ip_on_launch = false

  tags = merge(local.tags, {
    Name = "${var.name_prefix}-subnet-private"
    Zone = "Z2-cloud-prive"
  })
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id

  tags = merge(local.tags, { Name = "${var.name_prefix}-igw" })
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.this.id
  }

  tags = merge(local.tags, { Name = "${var.name_prefix}-rt-public" })
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# FR : Le sous-reseau prive n'a aucune route vers Internet, les flux sortants passent par le tunnel VPN.
# EN : The private subnet has no route to the Internet, egress goes through the VPN tunnel.
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.this.id

  tags = merge(local.tags, { Name = "${var.name_prefix}-rt-private" })
}

resource "aws_route_table_association" "private" {
  subnet_id      = aws_subnet.private.id
  route_table_id = aws_route_table.private.id
}

# ---- FR : Journaux de flux VPC (CTL-LOG-01) / EN : VPC flow logs (CTL-LOG-01) ----

resource "aws_cloudwatch_log_group" "flow_logs" {
  name              = "/badger/${var.name_prefix}/vpc-flow-logs"
  retention_in_days = var.flow_logs_retention_days
  kms_key_id        = var.kms_key_arn

  tags = local.tags
}

data "aws_iam_policy_document" "flow_logs_assume" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["vpc-flow-logs.amazonaws.com"]
    }
  }
}

# FR : Moindre privilege, ecriture limitee au groupe de journaux du module (CTL-IAM-01).
# EN : Least privilege, write access limited to this module's log group (CTL-IAM-01).
data "aws_iam_policy_document" "flow_logs_write" {
  statement {
    sid = "WriteFlowLogs"
    actions = [
      "logs:CreateLogStream",
      "logs:PutLogEvents",
      "logs:DescribeLogGroups",
      "logs:DescribeLogStreams",
    ]
    resources = ["${aws_cloudwatch_log_group.flow_logs.arn}:*"]
  }
}

resource "aws_iam_role" "flow_logs" {
  name               = "${var.name_prefix}-role-vpc-flow-logs"
  assume_role_policy = data.aws_iam_policy_document.flow_logs_assume.json

  tags = local.tags
}

resource "aws_iam_role_policy" "flow_logs" {
  name   = "${var.name_prefix}-policy-vpc-flow-logs"
  role   = aws_iam_role.flow_logs.id
  policy = data.aws_iam_policy_document.flow_logs_write.json
}

resource "aws_flow_log" "this" {
  vpc_id                   = aws_vpc.this.id
  traffic_type             = "ALL"
  log_destination_type     = "cloud-watch-logs"
  log_destination          = aws_cloudwatch_log_group.flow_logs.arn
  iam_role_arn             = aws_iam_role.flow_logs.arn
  max_aggregation_interval = 60

  tags = merge(local.tags, { Name = "${var.name_prefix}-flow-log" })
}
