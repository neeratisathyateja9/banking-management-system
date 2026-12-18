# Advanced Banking Management System (Educational Demo)

A small banking workflow simulation built with FastAPI, SQLAlchemy, and React.

## Features implemented
- Create demo customer accounts.
- Prevent duplicate email addresses.
- Deposit and withdraw demo amounts.
- Reject withdrawals that exceed the demo balance.
- Store transaction records.
- SQLite by default, with PostgreSQL support through `DATABASE_URL`.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r ../requirements.txt
uvicorn main:app --reload
```
API docs: http://127.0.0.1:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite, usually http://localhost:5173.

## PostgreSQL
Set `DATABASE_URL` to:
`postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/banking_demo`

## Important limitations
This is a learning simulation, not real banking software. It has no real authentication, authorization, audit-grade controls, encryption strategy, or integration with a bank. Do not deploy it for real financial use or enter real personal/financial information.
