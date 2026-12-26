terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
  }
}

# Works with OpenTofu too (`tofu` ships in crosscut). Compute is always AWS; no
# DNS is created — the fleet is reached by public IP over SSH only.
provider "aws" {
  region = var.aws_region
}
