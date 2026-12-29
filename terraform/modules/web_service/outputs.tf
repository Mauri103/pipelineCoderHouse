output "container_name" {
  value = docker_container.app.name
}

output "endpoint_url" {
  value = "http://localhost:${var.external_port}"
}