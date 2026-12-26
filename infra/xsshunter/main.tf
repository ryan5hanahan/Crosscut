locals {
  host = "${var.subdomain}.${var.parent_domain}"
}

data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-${var.cpu_arch}"]
  }
  filter {
    name   = "architecture"
    values = [var.cpu_arch]
  }
}

# Static IP: allocated first so it can be baked into the server's user-data and
# published as the host's A record before the instance boots (LetsEncrypt needs
# the hostname resolving to this IP to issue TLS).
resource "aws_eip" "xss" {
  domain = "vpc"
  tags   = { Name = "xsshunter-${local.host}" }
}

resource "aws_security_group" "xss" {
  name_prefix = "xsshunter-"
  description = "XSS Hunter Express callback server (HTTP/HTTPS) + ACME"

  # The blind-XSS callback server must be reachable from anywhere (that is the
  # whole point); 80 also serves ACME HTTP-01 for TLS issuance.
  ingress {
    description = "HTTP / ACME"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  # SSH restricted to the operator (variable validation forbids 0.0.0.0/0).
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_allowed_cidr]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = { Name = "xsshunter-${local.host}" }
}

resource "aws_instance" "xss" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.instance_type
  key_name               = var.ssh_key_name
  vpc_security_group_ids = [aws_security_group.xss.id]

  user_data = templatefile("${path.module}/user-data.sh.tftpl", {
    host           = local.host
    admin_email    = var.admin_email
    admin_password = var.admin_password
    xsshunter_ref  = var.xsshunter_ref
  })
  user_data_replace_on_change = true

  tags = { Name = "xsshunter-${local.host}" }
}

resource "aws_eip_association" "xss" {
  instance_id   = aws_instance.xss.id
  allocation_id = aws_eip.xss.id
}

# The A record lives in dns.tf (pluggable per var.dns_mode).
