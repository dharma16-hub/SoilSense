.PHONY: install db test run
install:
	pip install -r requirements-dev.txt
db:
	python -m soilsense.db
test:
	python -m pytest -q
run:
	streamlit run app.py
