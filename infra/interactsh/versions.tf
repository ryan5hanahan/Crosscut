terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
  }
}

# Works with OpenTofu too (`tofu` ships in crosscut). AWS is the default provider;
# the module is structured so compute (aws_instance/aws_eip) and DNS
# (aws_route53_record) are the only provider-specific pieces — swap those two for a
# GCP/Azure equivalent to port it. No other provider is implemented until needed.
provider "aws" {
  region = var.aws_region
}
