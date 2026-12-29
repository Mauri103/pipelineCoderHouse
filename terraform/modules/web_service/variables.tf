variable "name" {
  description = "Nombre del contenedor"
  type        = string
}

variable "image_name" {
  description = "Imagen de Docker a descargar"
  type        = string
}

variable "external_port" {
  description = "Puerto expuesto en el host"
  type        = number
}

variable "internal_port" {
  description = "Puerto interno del contenedor"
  type        = number
}

variable "labels" {
  description = "Etiquetas comunes para trazabilidad y FinOps"
  type        = map(string)
  default     = {}
}