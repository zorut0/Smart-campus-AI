# Smart Campus

Full-stack web app with FastAPI backend and React frontend for five campus AI modules.

## Features
- Module 1: Occupancy detection with video upload and counting stub
- Module 2: Emotion detection with engagement score stub
- Module 3: Anomaly detection and safety alerts stub
- Module 4: Resource optimization recommendation stub
- Module 5: Dashboard insights and AI assistant stub

## Run Backend
1. Open a terminal in the workspace root.
2. Install dependencies:
   `pip install -r backend/requirements.txt`
3. Start the API:
   `uvicorn backend.app.main:app --reload --port 8000`

## Run Frontend
1. Open a second terminal.
2. Install dependencies:
   `npm install --prefix frontend`
3. Start the UI:
   `npm run dev --prefix frontend`

Frontend runs at http://localhost:5173
Backend runs at http://localhost:8000

## Videos
Upload three classroom videos using Module 1. They are stored in:
backend/data/videos

When you have specific classroom videos, place them in that folder or upload them via the UI.
