output "url" {
  value       = "https://${local.host}"
  description = "Web control panel / payload host. The admin panel is at /admin/."
}

output "public_ip" {
  value       = aws_eip.xss.public_ip
  description = "Elastic IP of the XSS Hunter Express server."
}

output "ssh" {
  value       = "ssh ec2-user@${aws_eip.xss.public_ip}"
  description = "SSH into the server (key = your ssh_key_name)."
}

output "dns_records" {
  description = "Record to create at your DNS host (auto-created in cloudflare/route53 mode; create by hand in manual mode). Add in your PARENT zone, DNS-only / NOT proxied."
  value = {
    "A ${local.host}" = aws_eip.xss.public_ip
  }
}

output "admin_password_hint" {
  value       = "The web-panel admin password is generated on first boot and printed to the service log. Retrieve it: ssh ec2-user@${aws_eip.xss.public_ip} then 'sudo docker compose -f /opt/xsshunter-express/docker-compose.yml logs xsshunterexpress | grep -i password'"
  description = "How to fetch the auto-generated control-panel login password (XSS Hunter Express sets it itself; it is not configurable)."
}
