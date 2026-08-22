# CivicPulse AI

From Citizen Voice to Government Action.

CivicPulse AI is a prototype public-investment decision-support platform. It will accept multilingual citizen requests, combine them with synthetic infrastructure data, calculate explainable priorities, and support project planning.

## Phase 1: Local setup

Use the installed Python 3.11 interpreter on Windows:

```powershell
$python = "C:\Users\User\AppData\Local\Programs\Python\Python311\python.exe"
& $python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the API in one terminal:

```powershell
& .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Run Streamlit in another terminal:

```powershell
& .\.venv\Scripts\python.exe -m streamlit run frontend/app.py
```

The API health check is available at `http://127.0.0.1:8000/health`. The Streamlit app opens at `http://localhost:8501`.

Run automated tests:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
```

Set `GOOGLE_API_KEY` in a local `.env` file to enable Gemini structured analysis. Without it, the local classifier keeps the prototype usable.

## Roadmap

1. Project foundation
2. Synthetic datasets
3. Citizen request intake
4. Gemini and multilingual processing
5. Similar-request clustering
6. Data fusion and priority scoring
7. Policymaker dashboard, recommendations, budget, and impact tracking
8. Testing and Cloud Run deployment
