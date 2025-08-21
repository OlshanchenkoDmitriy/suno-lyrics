SHELL := /bin/bash

VENV := .venv
PY := $(shell command -v python3 2>/devnull || command -v python)
PYV := $(VENV)/bin/python

.PHONY: venv install run clean

venv:
	$(PY) -m venv $(VENV)

install: venv
	. $(VENV)/bin/activate; \
	$(PYV) -m pip install -U pip; \
	$(PYV) -m pip install -r requirements.txt; \
	if [ ! -f .env ] && [ -f .env.example ]; then cp .env.example .env; echo "Создан .env на основе .env.example — заполните TELEGRAM_TOKEN."; fi

run:
	. $(VENV)/bin/activate; $(PYV) bot.py

clean:
	rm -rf $(VENV) __pycache__ .pytest_cache
