output "oob_domain" {
  value       = local.oob_domain
  description = "The self-hosted OOB interaction domain."
}

output "public_ip" {
  value       = aws_eip.is.public_ip
  description = "Elastic IP of the interactsh server."
}

output "nameservers" {
  value       = ["ns1.${local.oob_domain}", "ns2.${local.oob_domain}"]
  description = "NS hostnames the subdomain is delegated to (both resolve to the EIP)."
}

output "dns_records" {
  description = "Records to create at your DNS host (auto-created in cloudflare/route53 mode; create by hand in manual mode). Add in your PARENT zone, all DNS-only / NOT proxied."
  value = {
    "A  ns1.${local.oob_domain}" = aws_eip.is.public_ip
    "A  ns2.${local.oob_domain}" = aws_eip.is.public_ip
    "NS ${local.oob_domain}"     = "ns1.${local.oob_domain} and ns2.${local.oob_domain}"
  }
}

output "ssh" {
  value       = "ssh ec2-user@${aws_eip.is.public_ip}"
  description = "SSH into the server (key = your ssh_key_name)."
}

output "client_command" {
  value       = "interactsh-client -server https://${local.oob_domain}"
  description = "Point crosscut's interactsh-client at your server. If you set auth_token, append: -token <your token>"
}
