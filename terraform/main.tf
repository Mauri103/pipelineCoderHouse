locals {
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    Owner       = var.owner
    CostCenter  = var.cost_center
    ManagedBy   = "terraform"
  }
}

module "web_service" {
  source = "./modules/web_service"

  name          = "${var.project_name}-${var.environment}"
  image_name    = var.image_name
  external_port = var.external_port
  internal_port = var.internal_port
  labels        = local.common_tags
}