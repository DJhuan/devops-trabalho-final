variable "image" {
  type    = string
  default = "ghcr.io/djhuan/devops-trabalho-final:latest"
}

job "devops-api" {
  datacenters = ["dc1"]
  type        = "service"

  update {
    max_parallel     = 1
    health_check     = "checks"
    min_healthy_time = "5s"
    healthy_deadline = "2m"
    auto_revert      = true
  }

  group "api" {
    count = 2

    network {
      port "http" {
        to = 8000
      }
    }

    service {
      name     = "devops-api"
      provider = "nomad"
      port     = "http"

      check {
        type     = "http"
        path     = "/health"
        interval = "10s"
        timeout  = "2s"
      }
    }

    restart {
      attempts = 3
      interval = "1m"
      delay    = "10s"
      mode     = "fail"
    }

    task "api" {
      driver = "docker"

      config {
        image = var.image
        ports = ["http"]
      }

      env {
        APP_NAME  = "devops-api"
        PLATFORM  = "Nomad"
        APP_COLOR = "#00ca8e"
      }

      resources {
        cpu    = 200 # MHz
        memory = 128 # MB
      }
    }
  }
}
