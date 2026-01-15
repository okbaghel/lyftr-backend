# Lyftr Backend Assignment

This is a FastAPI backend built as part of a technical assignment.

The service receives webhook messages, validates them, stores them in a database,
and provides APIs to query messages and basic stats.

---

## Tech Stack

- Python 3
- FastAPI
- SQLite
- Uvicorn

SQLite is used to keep the setup simple and self-contained.

---

## Project Structure
lyftr-backend/
-- app/
------main.py
------config.py
------ models.py
-------storage.py
-- data/
-------app.db
- venv/
- requirements.txt
- README.md


## Running with local

## Install dependencies
pip install -r requirements.txt


## environment variables
export DATABASE_URL=sqlite:///data/app.db
export WEBHOOK_SECRET=testsecret


## Setup Instructions
## Create virtual environment and activate it:

--Open terminal
cd lyftr-backend
python -m venv venv
venv\Scripts\activate

## Install dependencies:
pip install -r requirements.txt

## Set environment variables:
$env:DATABASE_URL="sqlite:///data/app.db"
$env:WEBHOOK_SECRET="testsecret"


## Run the server
python -m uvicorn app.main:app --reload


## Running with Docker 
cd lyftr-backend
docker compose up --build


