locals {
  oob_domain = "${var.subdomain}.${var.parent_domain}"
}

data "aws_route53_zone" "parent" {
  name         = var.parent_domain
  private_zone = false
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
# published as its nameserver A records before the instance boots.
resource "aws_eip" "is" {
  domain = "vpc"
  tags   = { Name = "interactsh-${local.oob_domain}" }
}

resource "aws_security_group" "is" {
  name_prefix = "interactsh-"
  description = "interactsh-server OOB interaction ports"

  # OOB capture requires these reachable from anywhere (that is the whole point).
  ingress {
    description = "DNS (udp)"
    from_port   = 53
    to_port     = 53
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "DNS (tcp)"
    from_port   = 53
    to_port     = 53
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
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
  ingress {
    description = "SMTP"
    from_port   = 25
    to_port     = 25
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "LDAP"
    from_port   = 389
    to_port     = 389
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
  tags = { Name = "interactsh-${local.oob_domain}" }
}

resource "aws_instance" "is" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.instance_type
  key_name               = var.ssh_key_name
  vpc_security_group_ids = [aws_security_group.is.id]

  user_data = templatefile("${path.module}/user-data.sh.tftpl", {
    domain     = local.oob_domain
    public_ip  = aws_eip.is.public_ip
    auth_token = var.auth_token
    version    = var.interactsh_version
  })
  user_data_replace_on_change = true

  tags = { Name = "interactsh-${local.oob_domain}" }
}

resource "aws_eip_association" "is" {
  instance_id   = aws_instance.is.id
  allocation_id = aws_eip.is.id
}

# Delegate the OOB subdomain to the interactsh server, which IS the authoritative
# nameserver for it. Two NS labels pointing at the one EIP satisfy resolvers.
resource "aws_route53_record" "ns1_a" {
  zone_id = data.aws_route53_zone.parent.zone_id
  name    = "ns1.${local.oob_domain}"
  type    = "A"
  ttl     = 300
  records = [aws_eip.is.public_ip]
}

resource "aws_route53_record" "ns2_a" {
  zone_id = data.aws_route53_zone.parent.zone_id
  name    = "ns2.${local.oob_domain}"
  type    = "A"
  ttl     = 300
  records = [aws_eip.is.public_ip]
}

resource "aws_route53_record" "delegation" {
  zone_id = data.aws_route53_zone.parent.zone_id
  name    = local.oob_domain
  type    = "NS"
  ttl     = 300
  records = ["ns1.${local.oob_domain}", "ns2.${local.oob_domain}"]
}
