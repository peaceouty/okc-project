# Deployment Guide

This repository now contains configuration for a two-part deployment that satisfies the project requirement of exposing a public URL while working within free-tier limits.

## 1. What was attempted on Railway

* Railway CLI and console were used to provision `backend`, `frontend`, and `Postgres` services.
* Trial plan limits prevent additional application deployments (`Your account is on a limited plan`), so no new build can start despite unused credits.
* The new flow keeps the Postgres export (`backend/scripts/dbexport.psql`) compatible with Railway should the account be upgraded in the future.

## 2. Updated production settings

The Django settings now source `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and `CORS_ALLOWED_ORIGINS` from environment variables. If these are absent during local development a safe fallback is generated so the app still boots. Ensure you set the secrets in production.

## 3. Render backend deployment

1. Create a **Render Managed PostgreSQL** instance (Free plan) and note the `DATABASE_URL`.
2. Push the latest code to GitHub (already done in this repo).
3. Add a new **Web Service** on Render, pointing to this repository.
   * **Root Directory:** `backend`
   * **Runtime:** Python
   * **Build Command:** `pip install -r requirements.txt`
   * **Pre-deploy Command:** `python manage.py migrate`
   * **Start Command:** `gunicorn app.wsgi:application`
   * **Environment Variables:**
     * `DJANGO_SECRET_KEY` – generate a secure random string.
     * `DEBUG` – `False`
     * `ALLOWED_HOSTS` – comma-separated list containing the Render domain, e.g. `okc-backend.onrender.com`
     * `CORS_ALLOWED_ORIGINS` – include your Netlify domain once it exists (optional; leave blank to allow all during staging).
4. Connect the service to the PostgreSQL instance and redeploy. The generated HTTPS domain will be used by the frontend.
5. Load data: open Render's shell for the service or connect via `psql` and run `\i backend/scripts/dbexport.psql`.

A ready-to-import definition is included in `render.yaml` if you use `render blueprint deploy`.

## 4. Netlify frontend deployment

1. Link your GitHub account at Netlify and import the repository.
2. Use the defaults provided in `netlify.toml` (build command `npm install && npm run build`, publish directory `frontend/dist/frontend`).
3. After the first successful backend deployment, update `frontend/src/environments/environment.prod.ts` with the actual Render domain (keep the `https://` prefix and omit the trailing slash) and push the commit so Netlify rebuilds.
4. Netlify will provision an HTTPS domain such as `https://okc-frontend.netlify.app`.

## 5. SUBMISSION.md

Once Netlify finishes building, copy the front-end domain into `SUBMISSION.md` under `Deployed Project URL`.

## 6. Optional: alternate Railway path

If the Railway account is upgraded later, the same environment variables can be reused. Generate backend and frontend service domains, update `environment.prod.ts`, and redeploy.
