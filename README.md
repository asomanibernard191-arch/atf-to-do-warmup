Markdown
# ATF To-Do Warmup App

A lightweight multi-user to-do list web application built for the ATF Challenge warmup exercise. Users can register and log in securely, create and manage multiple lists, track open vs. completed items, and edit or delete tasks.

## Tech Stack
- **Backend:** Python, Flask, Werkzeug (password hashing), Gunicorn
- **Database:** SQLite (`todo.db`)
- **Frontend:** HTML, CSS, JavaScript (Jinja2 templates)
- **Hosting:** Render (Web Service, Free tier, HTTPS)

## Live Deployment
- **URL:** https://atf-to-do-warmup.onrender.com
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python init_db.py && gunicorn app:app`

## Local Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/asomanibernard191-arch/atf-to-do-warmup.git
   cd atf-to-do-warmup
   ```

Create and activate a virtual environment:

```bash
python -m venv venv
# Windows (PowerShell):
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```
Initialize the database:

```bash
python init_db.py
```

Run the app locally:

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

```bash
Environment Variables
SECRET_KEY – Secret key used for Flask session signing (configured in Render's Environment Variables for production).
```
```bash
Known Issues & Limitations
Cold starts (Render Free tier): The service spins down during inactivity, so the first request after a pause may take ~50 seconds or more.

Ephemeral SQLite storage: Render's free tier uses an ephemeral filesystem, so todo.db resets whenever the service restarts or redeploys.

Authentication: Passwords require a minimum of 8 characters; email-based password reset is not implemented for this warmup.
```