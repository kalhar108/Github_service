.PHONY: run test docker-build docker-run

run:
	uvicorn app.main:app --host 0.0.0.0 --port $${PORT:-8080} --reload

test:
	pytest -q --cov=app --cov-report=term-missing

docker-build:
	docker build -t issues-gw:latest .

docker-run:
	docker run --rm -p $${PORT:-8080}:8080 --env-file .env issues-gw:latest
