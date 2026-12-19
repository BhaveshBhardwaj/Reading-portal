# Deploying to Vercel

Vercel hosts the React app (static files). The Django API needs its own host and a cloud PostgreSQL database; Vercel forwards `/api/*` to it, so the browser still sees one origin (this keeps the session and CSRF cookies working).

## Steps
1. Create the cloud PostgreSQL database and a host for the Django API (any host that runs Python, for example Render, Railway or Fly.io). Set these variables on the API host:
   `DJANGO_SETTINGS_MODULE=config.settings.prod`, `DJANGO_SECRET_KEY`, `DATABASE_URL` (with `sslmode=require`), `DJANGO_ALLOWED_HOSTS=<api host>`, `CSRF_TRUSTED_ORIGINS=https://<your-app>.vercel.app`.
   Start command: `gunicorn config.wsgi` after `python manage.py migrate` and `python manage.py seed_admin`.
2. In `frontend/vercel.json`, replace `YOUR-BACKEND-HOST` with the API host name.
3. In Vercel choose "Add New Project", import the GitHub repository, and set **Root Directory** to `frontend`. Framework preset: Vite. Deploy.
4. Open the Vercel URL and log in with the admin you seeded.

Until step 1 is done the site loads but cannot log anyone in.
