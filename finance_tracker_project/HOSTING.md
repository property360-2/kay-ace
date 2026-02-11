# Hosting Instructions for Render (Web Service)

Follow these steps to host the Kay-Ace Finance Tracker on Render as a **Web Service** with manual configuration and SQLite persistence.

## Prerequisites
1. A [Render](https://render.com/) account.
2. Your project pushed to a GitHub or GitLab repository.

## Step-by-Step Deployment

### 1. Create a Web Service
1. Log in to your Render Dashboard.
2. Click **New +** and select **Web Service**.
3. Connect your GitHub/GitLab repository.
4. Configure the service:
   - **Name**: `kay-ace-finance`
   - **Environment**: `Python 3`
   - **Region**: Choose the one closest to you.
   - **Branch**: `main` (or your default branch)
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn finance_tracker.wsgi:application`
   - **Instance Type**: `Free` (or any paid tier)

### 2. Configure Persistent Storage (Disk)
Since we are using SQLite, you MUST add a disk so your data isn't lost on restarts.
1. Once the service is created, go to the **Disk** tab in the sidebar.
2. Click **Add Disk**.
3. Configure the disk:
   - **Name**: `sqlite-data`
   - **Mount Path**: `/data`
   - **Size**: `1 GB` (minimum)
4. Click **Create Disk**.

### 3. Set Environment Variables
Go to the **Environment** tab and add the following:
- `PYTHON_VERSION`: `3.11.0` (or your preferred version)
- `DJANGO_SETTINGS_MODULE`: `finance_tracker.settings`
- `SECRET_KEY`: (Click 'Generate' or enter a long random string)
- `DEBUG`: `False`
- `ALLOWED_HOSTS`: `your-app-name.onrender.com` (Update with your actual Render URL)
- `RENDER`: `true` (This tells Django to use the `/data/db.sqlite3` path)

### 4. Deploy
1. Render will automatically start the build process using `./build.sh`.
2. This script will install dependencies, collect static files, and run migrations.
3. Once the build is successful, your app will be live!

## Manual Commands (Creating a Superuser)
To access the Django admin online:
1. Go to the **Shell** tab in your Render service dashboard.
2. Run: `python manage.py createsuperuser`
3. Follow the prompts to set your admin credentials.

## Why the `/data` folder?
In Render's "Web Service" environment, the file system is reset on every deploy. By attaching a **Disk** to `/data`, we ensure that `db.sqlite3` is stored on a persistent drive that survives restarts and deployments.
