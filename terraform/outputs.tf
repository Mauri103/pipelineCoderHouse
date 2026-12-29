output "container_name" {
  description = "Nombre del contenedor creado"
  value       = module.web_service.container_name
}

output "endpoint_url" {
  description = "URL local de acceso a la API"
  value       = module.web_service.endpoint_url
}

output "health_url" {
  description = "Endpoint de healthcheck"
  value       = "${module.web_service.endpoint_url}/health"
}