run:
	poetry run uvicorn app.main:app --reload

db-up:
	docker compose up -d

db-down:
	docker compose down
