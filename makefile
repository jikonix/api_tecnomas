.PHONY: help install watch migrate migrations collect dev superuser test freeze clean setup shell

# Using 'uv run' ensures the command runs in the project's environment 
# without needing to manually source 'activate' in every command.
RUN = uv run

help:
	@echo "Django + Tailwind Project Commands (uv version)"
	@echo "==============================================="
	@echo "make install          - Sync dependencies using uv"
	@echo "make migrate          - Run database migrations"
	@echo "make migrations       - Create new migrations"
	@echo "make dev              - Start Django development server"
	@echo "make superuser        - Create Django superuser"
	@echo "make test             - Run tests"
	@echo "make freeze           - Update requirements.txt (if needed)"
	@echo "make clean            - Remove Python cache files"
	@echo "make setup            - Complete project setup"
	@echo "make watch            - Updates tailwind css"

install:
	uv sync
	npm install

watch:
	npm run watch

migrate:
	$(RUN) uv run manage.py migrate

migrations:
	$(RUN) uv run manage.py makemigrations

collect:
	$(RUN) uv run manage.py collectstatic --no-input

dev:
	@echo "Starting Django..."
	$(RUN) uv run manage.py runserver 0.0.0.0:8000

superuser:
	$(RUN) uv run manage.py createsuperuser

test:
	$(RUN) uv run manage.py test

freeze:
	uv pip compile pyproject.toml -o requirements.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.py[co]" -delete
	find . -type f -name "*.coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache

shell:
	uv run python manage.py shell

setup:
	@echo "Initializing project with uv..."
	uv sync
	$(RUN) python manage.py makemigrations
	$(RUN) python manage.py migrate
	npm install
	@if [ ! -f ".env" ]; then \
		echo "Creating .env file..."; \
		echo "DEBUG=True\nSECRET_KEY=dev-key-$(shell date +%s)\nALLOWED_HOSTS=localhost,127.0.0.1" > .env; \
	fi
	@echo "Setup complete! Run 'make dev' to start."