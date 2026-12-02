install:
	pip install -r requirements-dev.txt

test:
	pytest -v

lint:
	ruff check .

run:
	uvicorn app.main:app --reload --port 8000

docker-build:
	docker build -t devops-api:local --build-arg APP_VERSION=local .

docker-run:
	docker run --rm -p 8000:8000 -e PLATFORM=Docker devops-api:local

.PHONY: install test lint run docker-build docker-run
