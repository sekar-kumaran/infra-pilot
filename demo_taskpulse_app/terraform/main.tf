terraform {
  required_version = ">= 1.6.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "taskpulse_net" {
  name   = "taskpulse_microservices_net"
  driver = "bridge"
}

resource "docker_volume" "taskpulse_data" {
  name = "taskpulse_data"
}

resource "docker_image" "taskpulse_db" {
  name = "taskpulse/db-service:local"

  build {
    context = "${path.module}/../services/db_service"
  }
}

resource "docker_image" "taskpulse_backend" {
  name = "taskpulse/backend-api:local"

  build {
    context = "${path.module}/../services/backend_api"
  }
}

resource "docker_image" "taskpulse_frontend" {
  name = "taskpulse/frontend-web:local"

  build {
    context = "${path.module}/../services/frontend_web"
  }
}

resource "docker_container" "taskpulse_db" {
  name  = "taskpulse-db"
  image = docker_image.taskpulse_db.image_id
  env   = ["DB_SERVICE_PORT=5103", "TASKPULSE_DB_PATH=/data/taskpulse_app.db"]
  labels {
    label = "taskpulse.environment"
    value = var.environment
  }

  ports {
    internal = 5103
    external = 5103
    ip       = "127.0.0.1"
  }

  volumes {
    volume_name    = docker_volume.taskpulse_data.name
    container_path = "/data"
  }

  networks_advanced {
    name = docker_network.taskpulse_net.name
  }

  restart = "unless-stopped"
}

resource "docker_container" "taskpulse_backend" {
  name  = "taskpulse-backend"
  image = docker_image.taskpulse_backend.image_id
  env   = ["BACKEND_API_PORT=5102", "DB_SERVICE_URL=http://taskpulse-db:5103"]
  labels {
    label = "taskpulse.environment"
    value = var.environment
  }

  ports {
    internal = 5102
    external = 5102
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name    = docker_network.taskpulse_net.name
    aliases = ["taskpulse-backend"]
  }

  depends_on = [docker_container.taskpulse_db]
  restart    = "unless-stopped"
}

resource "docker_container" "taskpulse_frontend" {
  name  = "taskpulse-frontend"
  image = docker_image.taskpulse_frontend.image_id
  env   = ["FRONTEND_WEB_PORT=5101", "BACKEND_API_URL=http://127.0.0.1:5102"]
  labels {
    label = "taskpulse.environment"
    value = var.environment
  }

  ports {
    internal = 5101
    external = 5101
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name = docker_network.taskpulse_net.name
  }

  depends_on = [docker_container.taskpulse_backend]
  restart    = "unless-stopped"
}
