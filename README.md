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
- `POST /api/attempts/start/` - start or resume an examination
- `GET /api/attempts/active/?student_id=<internal_id>&hsk_level=HSK1` - find an in-progress examination (`attempt` is `null` when none exists)
- `POST /api/attempts/<id>/answers/` - save examination answers
- `POST /api/attempts/<id>/submit/` - submit and score answers
- `GET /api/attempts/<id>/?student_id=<internal_id>` - fetch an examination and its result/review

Set the backend environment variables from `.env.example` when needed. For local development, the frontend uses Vite's API default at `http://127.0.0.1:8000/api`; the production deployment uses same-origin API requests.

## Mock examinations
HSK 1 and HSK 2 simulations use server-timed attempts, autosaved answers, scoring, and post-submission answer review. The current question bank has 10 questions per level, so simulations are explicitly shortened compared with the 40-question HSK 1 and 60-question HSK 2 targets; they are practice simulations, not official-length exams.

## Deploy the combined app on Render

The Render Blueprint in `render.yaml` deploys the Django API and serves the built React frontend from the same web service. In production, frontend API requests use the same origin; do not set `VITE_API_URL`. Django serves the Vite build at `/` and its assets at `/static/`.

The database is separate from the web service. Create a persistent Render PostgreSQL database in the same region as the web service, then create the web service from this repository's Blueprint and provide that database's internal connection URL as `DATABASE_URL`. The Blueprint generates `DJANGO_SECRET_KEY` and disables Django debug mode. The Render hostname is automatically allowed. Choose a database plan that fits your budget and data-retention needs; free web instances may sleep when idle, and database pricing/retention depends on the plan.

The web service runs migrations during startup. On a brand-new empty database only, seed the practice questions once from the Render Shell:

```sh
cd backend
python manage.py seed_hsk
```

Do not run the seed command on a database with existing questions: it deletes and recreates the question bank. Existing student records are separate data and are not copied just by deploying this code. Before retiring an old deployment, identify where its database lives, export and back up any records to keep, and migrate them into PostgreSQL. SQLite files are excluded from Git and are not a production backup.

Keep the current GitHub repository and push these changes to its existing branch; the repository contains source code and history, while Render hosts the running app and database. Do not delete the old deployment or database until the new site is verified and any needed data migration is complete. This project currently uses browser-stored student profiles rather than password-based login.

## Session continuity
In-progress quiz questions, selected answers, and the current position are autosaved in this browser's local storage per student and HSK level. Returning to the quiz on the same browser restores that session. Mock-exam attempts and answers are stored in the backend and can be resumed for the same registered student; the countdown uses the server-recorded start time and continues while the page is closed. Clearing browser data removes the locally stored student profile, which is currently needed to identify the student; real authentication and cross-device student access remain future production work.

## Content
The current seeded question set contains original HSK-standard practice questions. It is not a collection of official or leaked examination questions. Additional documents must be reviewed before import.
