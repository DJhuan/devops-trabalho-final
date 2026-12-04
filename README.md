# devops-api

## Team

- Jhuan Carlos Sabaini Dassie
- Matheus Piassi de Carvalho

![Vídeo da apresentação](https://drive.google.com/file/d/1JOif8Yy8iZt1FGyYJzoKQ-mBS_LfOP5G/view?usp=drivesdk)

---

![CI/CD](https://github.com/DJhuan/devops-trabalho-final/actions/workflows/ci-cd.yml/badge.svg)

A small Python (FastAPI) microservice, tested and containerized, with a complete
**GitHub Actions** pipeline that builds the image, publishes it to the **GitHub Container
Registry** and deploys it to both **Kubernetes** and **HashiCorp Nomad**.

![Dashboard](docs/img/dashboard.png)

## Pipeline

```mermaid
flowchart LR
    push([push to main]) --> test["🧪 Test<br/>ruff + pytest"]
    test --> build["🐳 Build & Push<br/>Docker → GHCR"]
    build --> k8s["☸️ Deploy Kubernetes<br/>kind cluster"]
    build --> nomad["🟢 Deploy Nomad<br/>dev agent"]
```

| Job                      | What it does                                                                                 |
| ------------------------ | -------------------------------------------------------------------------------------------- |
| 🧪 **Test**              | Lints the code with `ruff` and runs the `pytest` suite                                       |
| 🐳 **Build & Push**      | Builds the multi-stage Docker image and pushes it to GHCR tagged `:<sha7>` and `:latest`     |
| ☸️ **Deploy Kubernetes** | Creates a `kind` cluster, applies the manifests, waits for the rollout and runs a smoke test |
| 🟢 **Deploy Nomad**      | Starts a Nomad dev agent, runs the job, waits for healthy instances and runs a smoke test    |

Each deploy job writes the `/api/info` response and the resource status to the run's **Summary** page.
Pull requests run only the test and build jobs (the image is built but not pushed).

![Blue pipeline](docs/img/pipeline.png)

## Endpoints

| Method | Path         | Description                                                                                |
| ------ | ------------ | ------------------------------------------------------------------------------------------ |
| `GET`  | `/`          | HTML dashboard: app name, version, platform, hostname/pod and uptime (refreshes every 5 s) |
| `GET`  | `/health`    | Health check, returns `{"status": "ok"}`. Used by the probes and checks                    |
| `GET`  | `/api/info`  | JSON with `app`, `version`, `platform`, `hostname`, `uptime_seconds`                       |
| `GET`  | `/api/tasks` | Lists the tasks (stored in memory)                                                         |
| `POST` | `/api/tasks` | Creates a task from `{"title": "..."}`, returns `201`                                      |
| `GET`  | `/docs`      | Interactive API docs (Swagger UI)                                                          |

### Configuration

| Variable      | Default      | Description                                                   |
| ------------- | ------------ | ------------------------------------------------------------- |
| `APP_NAME`    | `devops-api` | Name shown on the dashboard                                   |
| `APP_VERSION` | `dev`        | Version; the pipeline sets it to the commit SHA at build time |
| `PLATFORM`    | `Docker`     | Where the app is running (`Docker`, `Kubernetes`, `Nomad`)    |
| `APP_COLOR`   | per platform | Badge color on the dashboard                                  |
| `POD_NAME`    | —            | Set by Kubernetes (Downward API); shown as the hostname       |

## Running

### Locally

Requires Python 3.12+.

```bash
python -m venv .venv && source .venv/bin/activate
make install        # pip install -r requirements-dev.txt
make lint test      # ruff check . && pytest -v
make run            # http://localhost:8000
```

### Docker

```bash
make docker-build   # docker build -t devops-api:local --build-arg APP_VERSION=local .
make docker-run     # docker run --rm -p 8000:8000 -e PLATFORM=Docker devops-api:local
curl localhost:8000/api/info
```

### Kubernetes (kind)

```bash
kind create cluster --name devops
kind load docker-image devops-api:local --name devops

# Use the local image instead of the GHCR one
mkdir -p rendered && cp k8s/*.yaml rendered/
sed -i "s|image: [^ ]*|image: devops-api:local|" rendered/02-deployment.yaml
kubectl apply -f rendered/
kubectl -n devops-app rollout status deployment/devops-api

kubectl -n devops-app port-forward svc/devops-api 8080:80   # http://localhost:8080
```

Clean up with `kind delete cluster --name devops`.

### Nomad (dev agent)

```bash
nomad agent -dev    # in another terminal; your user must be able to use Docker

nomad job run -var image=devops-api:local nomad/devops-api.nomad.hcl
nomad job status devops-api
nomad service info devops-api   # address:port of each instance
```

The web UI is at http://localhost:4646. Clean up with `nomad job stop -purge devops-api`.

## Project structure

```
.
├── .github/workflows/ci-cd.yml   # Pipeline: test → build → deploy-k8s + deploy-nomad
├── app/
│   ├── config.py                 # Settings read from environment variables
│   ├── main.py                   # FastAPI routes
│   └── dashboard.py              # HTML dashboard (inline CSS)
├── tests/test_api.py             # Route tests
├── k8s/
│   ├── 00-namespace.yaml         # Numeric prefixes keep the `kubectl apply` order
│   ├── 01-configmap.yaml
│   ├── 02-deployment.yaml
│   └── 03-service.yaml
├── nomad/devops-api.nomad.hcl    # Nomad service job (docker driver + health check)
├── docs/img/                     # Screenshots used in this README
├── Dockerfile                    # Multi-stage build, non-root user
├── Makefile                      # install, lint, test, run, docker-build, docker-run
├── pyproject.toml                # ruff and pytest settings
├── requirements.txt              # Runtime dependencies
└── requirements-dev.txt          # + pytest, httpx, ruff
```
