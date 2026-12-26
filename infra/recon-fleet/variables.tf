variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS region for the recon fleet."
}

variable "cpu_arch" {
  type        = string
  default     = "x86_64"
  description = "CPU architecture of instance_type: x86_64 (t3/t3a) or arm64 (t4g). Selects the AMI."
  validation {
    condition     = contains(["x86_64", "arm64"], var.cpu_arch)
    error_message = "cpu_arch must be x86_64 or arm64."
  }
}

variable "instance_type" {
  type        = string
  default     = "t3.small"
  description = "EC2 instance type for each fleet node. Use t4g.small (cheaper) with cpu_arch = arm64."
}

variable "ssh_key_name" {
  type        = string
  description = "Name of an existing EC2 key pair for SSH access to every fleet node."
}

variable "ssh_allowed_cidr" {
  type        = string
  description = "CIDR allowed to reach SSH (22), e.g. your_ip/32. Do NOT use 0.0.0.0/0 — the fleet is dispatched over SSH and must not be world-open."
  validation {
    condition     = var.ssh_allowed_cidr != "0.0.0.0/0"
    error_message = "Refusing 0.0.0.0/0 for SSH. Set ssh_allowed_cidr to your own address, e.g. 203.0.113.4/32."
  }
}

variable "fleet_size" {
  type        = number
  default     = 3
  description = "Number of disposable recon instances to launch."
}
