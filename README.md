# HSK MASTERCLASS

HSK 1 and HSK 2 Mandarin examination preparation platform built with React, Vite, Django REST Framework and SQLite.

## Run locally

### Backend
```powershell
cd backend
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_hsk
py manage.py runserver
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API
- `POST /api/students/register/` - register a student
- `GET /api/questions/?level=HSK1&limit=10` - fetch practice questions
- `POST /api/questions/grade/` - grade a quiz and save registered-student responses
- `GET /api/students/<internal_id>/progress/` - fetch saved progress statistics
- `POST /api/attempts/start/` - start an attempt
- `POST /api/attempts/<id>/submit/` - submit and score answers

Copy `.env.example` values into your local environment. Production PostgreSQL configuration and secret management should be configured before deployment.

## GitHub and Vercel
This is a monorepo. Configure Vercel's project root directory as `frontend`; add `VITE_API_URL` in Vercel's environment variables once the Django API is hosted. Vercel serves the React frontend only: the Django backend needs a separate Python-capable host and a persistent production database. The local SQLite database is intentionally excluded from Git.

## Session continuity
In-progress quiz questions, selected answers, and the current position are autosaved in this browser's local storage per student and HSK level. Returning to the quiz on the same browser restores that session. The mock-exam countdown also restores from its original start time and continues counting while the page is closed. Clearing browser data removes these local resume records; quiz results submitted by registered students remain stored in the backend.

## Content
The current seeded question set contains original HSK-standard practice questions. It is not a collection of official or leaked examination questions. Additional documents must be reviewed before import.
