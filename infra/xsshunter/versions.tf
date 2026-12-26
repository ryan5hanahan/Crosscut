terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.40"
    }
  }
}

# Works with OpenTofu too (`tofu` ships in crosscut). Compute is always AWS; the
# DNS A record is pluggable via var.dns_mode (manual | cloudflare | route53) — see
# dns.tf and README. The cloudflare provider is only exercised when dns_mode =
# cloudflare (token left empty otherwise).
provider "aws" {
  region = var.aws_region
}

provider "cloudflare" {
  api_token = var.cloudflare_api_token
}
