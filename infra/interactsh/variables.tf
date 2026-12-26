variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS region for the interactsh server."
}

variable "parent_domain" {
  type        = string
  description = "An EXISTING Route53 public hosted zone you control, e.g. example.com. The OOB subdomain is delegated inside it."
}

variable "subdomain" {
  type        = string
  default     = "oob"
  description = "Label under parent_domain to delegate to interactsh. The OOB domain becomes <subdomain>.<parent_domain> (e.g. oob.example.com)."
}

variable "instance_type" {
  type        = string
  default     = "t3.micro"
  description = "EC2 instance type. Use t4g.micro (cheaper) with cpu_arch = arm64."
}

variable "cpu_arch" {
  type        = string
  default     = "x86_64"
  description = "CPU architecture of instance_type: x86_64 (t3/t3a) or arm64 (t4g). Selects the AMI and the interactsh-server binary."
  validation {
    condition     = contains(["x86_64", "arm64"], var.cpu_arch)
    error_message = "cpu_arch must be x86_64 or arm64."
  }
}

variable "ssh_key_name" {
  type        = string
  description = "Name of an existing EC2 key pair for SSH access to the server."
}

variable "ssh_allowed_cidr" {
  type        = string
  description = "CIDR allowed to reach SSH (22), e.g. your_ip/32. Do NOT use 0.0.0.0/0 — the OOB ports are already world-open; SSH must not be."
  validation {
    condition     = var.ssh_allowed_cidr != "0.0.0.0/0"
    error_message = "Refusing 0.0.0.0/0 for SSH. Set ssh_allowed_cidr to your own address, e.g. 203.0.113.4/32."
  }
}

variable "auth_token" {
  type        = string
  default     = ""
  sensitive   = true
  description = "Client authentication token for interactsh-server. Leave empty to run an OPEN server (anyone can register — not recommended)."
}

variable "interactsh_version" {
  type        = string
  default     = "1.4.1"
  description = "interactsh-server release to install (github.com/projectdiscovery/interactsh)."
}
