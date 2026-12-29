variable "project_name" {
  description = "Nombre base del proyecto"
  type        = string
  default     = "coderhouse-proyecto-final"
}

variable "environment" {
  description = "Entorno de despliegue (local, dev, prod)"
  type        = string
  default     = "local"
}

variable "image_name" {
  description = "Imagen publica en Docker Hub (usuario/repo:tag)"
  type        = string
  default     = "mauri103/api-clima:latest"
}

variable "external_port" {
  description = "Puerto expuesto en el host"
  type        = number
  default     = 8000
}

variable "internal_port" {
  description = "Puerto interno del contenedor FastAPI"
  type        = number
  default     = 8000
}

variable "owner" {
  description = "Responsable del recurso (FinOps)"
  type        = string
  default     = "mauricio-alvarez"
}

variable "cost_center" {
  description = "Centro de costos (FinOps)"
  type        = string
  default     = "lab-local"
}