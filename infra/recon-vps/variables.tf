variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS region for the recon VPS."
}

variable "instance_type" {
  type        = string
  default     = "t3.medium"
  description = "EC2 instance type. Use a t4g.* (cheaper, Graviton) with cpu_arch = arm64."
}

variable "cpu_arch" {
  type        = string
  default     = "x86_64"
  description = "CPU architecture of instance_type: x86_64 (t3/t3a) or arm64 (t4g). Selects the AMI and the Go/tool downloads."
  validation {
    condition     = contains(["x86_64", "arm64"], var.cpu_arch)
    error_message = "cpu_arch must be x86_64 or arm64."
  }
}

variable "ssh_key_name" {
  type        = string
  description = "Name of an existing EC2 key pair for SSH access to the box."
}

variable "ssh_allowed_cidr" {
  type        = string
  description = "CIDR allowed to reach SSH (22), e.g. your_ip/32. This box has no other inbound; SSH must still be locked to you."
  validation {
    condition     = var.ssh_allowed_cidr != "0.0.0.0/0"
    error_message = "Refusing 0.0.0.0/0 for SSH. Set ssh_allowed_cidr to your own address, e.g. 203.0.113.4/32."
  }
}

variable "assign_eip" {
  type        = bool
  default     = true
  description = "Allocate and attach an Elastic IP. Keep true for a stable clean IP during an engagement; set false to use the ephemeral public IP (a new IP every stop/start)."
}
