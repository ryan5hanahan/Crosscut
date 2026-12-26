output "public_ip" {
  value       = var.assign_eip ? aws_eip.recon[0].public_ip : aws_instance.recon.public_ip
  description = "Public IP of the recon box (Elastic IP when assign_eip = true, otherwise the ephemeral instance IP)."
}

output "ssh" {
  value       = "ssh ec2-user@${var.assign_eip ? aws_eip.recon[0].public_ip : aws_instance.recon.public_ip}"
  description = "SSH in as ec2-user (key = your ssh_key_name). The recon tools live under the 'recon' user: run `sudo -iu recon` once in, then subfinder/dnsx/httpx/nuclei/naabu/katana/ffuf are on PATH."
}

output "recon_output_dir" {
  value       = "/home/recon"
  description = "Run tools and keep recon output here (the 'recon' user's home); pull results off the box before you destroy it."
}
