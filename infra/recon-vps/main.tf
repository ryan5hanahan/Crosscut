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

resource "aws_security_group" "recon" {
  name_prefix = "recon-vps-"
  description = "Disposable recon VPS: outbound recon only, SSH in from operator"

  # SSH restricted to the operator (variable validation forbids 0.0.0.0/0).
  # Nothing else is reachable — recon is outbound.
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
  tags = { Name = "recon-vps" }
}

resource "aws_instance" "recon" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.instance_type
  key_name               = var.ssh_key_name
  vpc_security_group_ids = [aws_security_group.recon.id]

  user_data                   = templatefile("${path.module}/user-data.sh.tftpl", {})
  user_data_replace_on_change = true

  tags = { Name = "recon-vps" }
}

# Optional stable clean IP for the duration of an engagement.
resource "aws_eip" "recon" {
  count    = var.assign_eip ? 1 : 0
  instance = aws_instance.recon.id
  domain   = "vpc"
  tags     = { Name = "recon-vps" }
}
