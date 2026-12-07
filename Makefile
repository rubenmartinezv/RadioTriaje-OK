# Atajos (equivalentes a run.sh)
.PHONY: run test docker clean
run:
	./run.sh
test:
	./run.sh test
docker:
	docker compose up --build
clean:
	rm -rf .venv storage .pytest_cache
