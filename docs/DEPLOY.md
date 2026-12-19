# Deploying

**Recommended: Render** (hosts the Django API, a PostgreSQL database and the React site together; `render.yaml` describes all three). Vercel works for the React site only (`frontend/vercel.json`) and still needs a separate API host and database.

## Render (about 10 minutes, free plan)
1. Sign in at render.com with GitHub and allow it to read this repository.
2. New > Blueprint > choose the repository. Render reads `render.yaml` and proposes: database `reading-portal-db`, API `reading-portal-api`, site `reading-portal`.
3. It asks for the secrets (they are never stored in the repository):
   - `ADMIN_EMAIL` and `ADMIN_PASSWORD`: the first Admin (the password must be strong).
   - `CSRF_TRUSTED_ORIGINS`: the https address Render gives the site, for example `https://reading-portal.onrender.com`. If that name is taken, Render adds a suffix; use the real address, and also change the `destination` of the `/api/*` rewrite in `render.yaml` to the real API address.
   - `DEMO_PASSWORD` (optional): if set, the six demo books and three demo readers are created on first start.
4. Apply. The API runs migrations and creates the Admin on every start (both are safe to repeat). Open the site address and log in.

Free plan limits: the API sleeps after inactivity (the first request is slow), and Render's free database is deleted after 30 days.

## Vercel (React site only)
Import the repository, set Root Directory to `frontend`, and replace `YOUR-BACKEND-HOST` in `frontend/vercel.json` with the API's host. The API and database must already exist (for example the two Render pieces above).
