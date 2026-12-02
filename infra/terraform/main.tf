# Local IaC exercise: manage one disposable FlowTrack API preview.
# Compose continues to own its existing API, database, and Jenkins containers.
terraform {
  required_version = ">= 1.5, < 2.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.0"
    }
  }
}

# TF_VAR_docker_host supplies this value from your terminal environment.
variable "docker_host" {
  type        = string
  description = "Unix socket for the local Docker Desktop engine"

  validation {
    condition     = startswith(var.docker_host, "unix://")
    error_message = "Use the local Docker engine's unix:// socket for this lab."
  }
}

variable "preview_port" {
  type        = number
  default     = 4003
  description = "Unused host port for the disposable API preview"

  validation {
    condition     = var.preview_port == floor(var.preview_port) && var.preview_port >= 1024 && var.preview_port <= 65535
    error_message = "Choose a whole-number port between 1024 and 65535."
  }
}

# A provider is the plugin Terraform uses to talk to a service's API.
provider "docker" {
  host = var.docker_host
}

# A data source reads an existing object. Terraform does not own this image.
# Build it first with: docker compose build api
data "docker_image" "api" {
  name = "flowtrack-learning-api:latest"
}

# A resource describes an object Terraform will create and manage.
resource "docker_container" "preview" {
  name  = "flowtrack-iac-preview"
  image = data.docker_image.api.id
  env   = ["PORT=4000"]

  ports {
    internal = 4000
    external = var.preview_port
    ip       = "127.0.0.1"
  }
}

# Outputs make useful results available after applying the configuration.
output "preview_url" {
  value = "http://localhost:${var.preview_port}/"
}
