output "fleet_ips" {
  value       = aws_instance.fleet[*].public_ip
  description = "Public IPs of the fleet nodes, one per instance. fleet-dispatch.sh reads this."
}

output "ssh" {
  value       = "ssh ec2-user@<ip>   # ips: terraform output -json fleet_ips (key = your ssh_key_name)"
  description = "How to SSH into a node. The recon toolset is installed for the 'recon' user under ~/go/bin."
}
