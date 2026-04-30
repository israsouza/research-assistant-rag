.PHONY: install run test coverage format lint

install:
	pip install -r requirements.txt

run:
	streamlit run app/main.py

test:
	pytest

coverage:
	pytest --cov=src --cov-report=term-missing

format:
	black src/ app/ tests/

lint:
	black --check src/ app/ tests/
