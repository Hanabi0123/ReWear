# Deploy ReWear to Render

## Important notes
- This package is configured for Render PostgreSQL, Gunicorn, and WhiteNoise.
- Render's default filesystem is ephemeral. Product images uploaded at runtime need persistent storage. For production image uploads, attach a persistent disk to a paid web service and set `MEDIA_ROOT=/var/data/media` (mount disk at `/var/data`), or configure object storage.
- The included free PostgreSQL plan is for testing; check current Render limits/expiry before relying on it for production.
- The existing local SQLite database is not migrated automatically to Render PostgreSQL. Start with a fresh hosted database or separately export/import data.

## Deploy
1. Extract this ZIP. The folder containing `manage.py`, `render.yaml`, and `build.sh` is the repository root.
2. Create a GitHub repository and upload/push the contents of that folder (not the enclosing ZIP folder).
3. In Render, choose **New + → Blueprint**, connect the GitHub repository, and apply the `render.yaml`.
4. Wait for the build and deploy to finish. Open the service URL.
5. In the Render service page, open **Shell** and run:
   `python manage.py createsuperuser`
6. Sign in to the website with that superuser. Ensure the Admin Dashboard link is visible.

## If deploying manually instead of Blueprint
- Create a Render PostgreSQL database first.
- Create a Python Web Service connected to the GitHub repo.
- Build command: `bash build.sh`
- Start command: `gunicorn ReWear.wsgi:application`
- Environment variables:
  - `DATABASE_URL`: Internal Database URL from Render Postgres
  - `SECRET_KEY`: generate a secret
  - `DEBUG`: `False`

## Local development
The settings fall back to SQLite and DEBUG=True when no environment variables are set, so local development remains available.
