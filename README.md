# ATF To-Do Warmup

Flask + SQLite baseline for the Stage 4 team warmup.

## Local Setup
1. Create and activate a virtual environment:
   python -m venv venv
   .\venv\Scripts\Activate.ps1
2. Install dependencies:
   pip install -r requirements.txt
3. Initialize and seed the database:
   python init_db.py
4. Run the app:
   python app.py

Seeded demo account (local testing only): reviewer@atf-demo.local / ChangeMe123!

## Ownership
- Backend & DB: app.py, init_db.py
- UI: templates/, static/*.css
- Integration: static/js/ (endpoint URLs and field names live in static/js/api/)
