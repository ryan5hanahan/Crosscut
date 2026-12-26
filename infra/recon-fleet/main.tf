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

# One shared security group for the whole fleet: SSH in from the operator only
# (variable validation forbids 0.0.0.0/0), egress open so the nodes can reach
# targets and fetch tooling.
resource "aws_security_group" "fleet" {
  name_prefix = "recon-fleet-"
  description = "recon fleet: SSH from operator only, egress all"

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
  tags = { Name = "recon-fleet" }
}

resource "aws_instance" "fleet" {
  count                  = var.fleet_size
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.instance_type
  key_name               = var.ssh_key_name
  vpc_security_group_ids = [aws_security_group.fleet.id]

  user_data                   = templatefile("${path.module}/user-data.sh.tftpl", {})
  user_data_replace_on_change = true

  tags = { Name = "recon-fleet-${count.index}" }
}
