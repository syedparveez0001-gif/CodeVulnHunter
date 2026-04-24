CodeVulnHunter
=================

AI-powered vulnerability detection & exploit recommendation demo.
Quickstart (local development)

1. Backend

$ cd CodeVulnHunter/backend
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt
$ python seed_db.py   # creates patterns DB
$ cp .env.example .env   # optional, then edit values
$ uvicorn main:app --reload --host 0.0.0.0 --port 8000

2. Frontend

$ cd ../frontend
$ npm install
$ cp .env.example .env   # set VITE_API_BASE_URL if frontend/backend are on different domains
$ npm run dev

Production deployment (no localhost)

1) Push code to GitHub

$ cd CodeVulnHunter
$ git init
$ git add .
$ git commit -m "Initial CodeVulnHunter setup"
$ git branch -M main
$ git remote add origin https://github.com/<your-username>/CodeVulnHunter.git
$ git push -u origin main

2) Deploy backend (Render/Railway/Fly.io)

- Runtime: Python 3
- Build command: `pip install -r backend/requirements.txt`
- Start command: `cd backend && python seed_db.py && uvicorn main:app --host 0.0.0.0 --port $PORT`
- Environment variable: `ALLOWED_ORIGINS=https://<your-frontend-domain>`

3) Deploy frontend (Vercel/Netlify)

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `frontend/dist` (or `dist` if root is already `frontend`)
- Environment variable: `VITE_API_BASE_URL=https://<your-backend-domain>`

Overview

- backend/: FastAPI backend with a basic Python AST-based analyzer and an SQLite patterns DB.
- frontend/: Minimal React + Vite UI to paste code and get analysis.

This is an educational scaffold. Add more patterns, AST checks, and languages as next steps.
