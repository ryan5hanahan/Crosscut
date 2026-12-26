terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
  }
}

# Works with OpenTofu too (`tofu` ships in crosscut). A disposable recon box is
# pure outbound — no DNS, no inbound services — so this module is AWS compute only.
provider "aws" {
  region = var.aws_region
}
