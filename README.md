# Luxury Travel AI Lead Management System

## Backend setup
1. `cd backend`
2. `python -m venv .venv`
3. `.\.venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `copy .env.example .env` and fill values
6. Ensure PostgreSQL database exists (`luxury_leads`)
7. Optional schema load: `psql -U postgres -d luxury_leads -f schema.sql`
8. Run API: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## Frontend setup
1. `cd frontend`
2. `npm install`
3. `copy .env.example .env`
4. `npm run dev`

## API endpoints
- `POST /new-lead`
- `GET /leads`
- `GET /stats`
- `GET /health`
