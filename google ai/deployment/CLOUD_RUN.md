# Cloud Run deployment

## Prerequisites

Install Docker Desktop, the Google Cloud CLI, and Git on Windows. Restart VS Code after installation, then verify:

```powershell
docker --version
gcloud --version
git --version
```

Start Docker Desktop before building images. These commands also require an authenticated Google Cloud project.

```powershell
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com
```

Build and deploy the backend:

```powershell
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/civicpulse-backend -f deployment/Dockerfile.backend .
gcloud run deploy civicpulse-backend --image gcr.io/YOUR_PROJECT_ID/civicpulse-backend --region REGION --allow-unauthenticated
```

Build and deploy the frontend, replacing `BACKEND_URL` with the backend service URL:

```powershell
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/civicpulse-frontend -f deployment/Dockerfile.frontend .
gcloud run deploy civicpulse-frontend --image gcr.io/YOUR_PROJECT_ID/civicpulse-frontend --region REGION --allow-unauthenticated --set-env-vars BACKEND_URL=BACKEND_URL
```

Before production use, move API keys to Secret Manager. Do not commit `.env` or credentials.
