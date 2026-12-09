# Единый командный интерфейс проекта (Windows GNU Make и Linux)

ifeq ($(OS),Windows_NT)
	PYTHON ?= py
	PY := .venv\Scripts\python.exe
else
	PYTHON ?= python3
	PY := .venv/bin/python
endif

.DEFAULT_GOAL := help
.PHONY: help setup up down seed run verify

help:
	@echo setup  - создать .venv, установить зависимости и создать .env
	@echo up     - запустить локальную БД PostgreSQL в Docker
	@echo down   - остановить контейнер БД
	@echo seed   - создать таблицы, администратора и демо-каталог
	@echo run    - запустить приложение локально
	@echo verify - выполнить локальные проверки

setup:
	$(PYTHON) -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt
	$(PY) -c "import os, shutil; os.path.exists('.env') or shutil.copy('.env.example', '.env')"

up:
	docker compose up -d --wait db

down:
	docker compose down

seed:
	$(PY) -m app.seed --demo

run:
	$(PY) -m app

verify:
	$(PY) -m compileall -q app
	@echo Checks passed