<img width="1358" height="722" alt="dashboard" src="https://github.com/user-attachments/assets/55e7eadc-2582-40b4-b390-1a5bfcb3f2f1" />
# IntelliML — Machine Learning Workspace

IntelliML is an interactive machine-learning platform that allows users to upload CSV datasets, explore data, train machine-learning models, evaluate their performance, and track experiments through a unified web interface.

## Screenshots

### Dashboard
<img width="1358" height="722" alt="dashboard" src="https://github.com/user-attachments/assets/8445bdc5-0073-4046-9431-129376a836f1" />

### Dataset Preview
<img width="1051" height="428" alt="dataset" src="https://github.com/user-attachments/assets/e83698df-41be-4903-b746-952fe3c78224" />

### Model Training Results
<img width="1070" height="204" alt="results" src="https://github.com/user-attachments/assets/774b45e8-bc63-47b8-87be-d53b96f344e5" />

## Features

- Upload CSV datasets (maximum 10 MB).
- Preview datasets and inspect columns.
- Train classification models:
  - Logistic Regression
  - Random Forest
  - Decision Tree
- Train regression models:
  - Linear Regression
  - Random Forest Regressor
  - Decision Tree Regressor
- Train neural networks (a configurable tabular MLP) in **PyTorch** and **TensorFlow/Keras**, for both classification and regression.
- Evaluate model performance using metrics (the training-loss curve of every neural network is stored with the experiment).
- Save and review experiment history in PostgreSQL (or SQLite for quick local runs).

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, Django, Django REST Framework |
| Machine Learning | Scikit-learn |
| Deep Learning | PyTorch, TensorFlow (Keras) |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL (SQLite for quick local runs) |
| Testing | Django test runner, Vitest + Testing Library |
| Delivery | Docker, Docker Compose, nginx, gunicorn, GitHub Actions |

## Project Structure

```text
IntelliML/
├── backend/
│   ├── config/                 # Django settings (env-driven)
│   ├── experiments/            # models, REST API, API tests
│   ├── ml_engine/              # preprocessing, scikit-learn, PyTorch, TensorFlow, tests
│   ├── Dockerfile
│   ├── requirements.txt        # core (Django, scikit-learn, PostgreSQL driver, gunicorn)
│   ├── requirements-dl.txt     # optional: PyTorch + TensorFlow
│   └── requirements-dev.txt
├── frontend/
│   ├── src/                    # React app + Vitest tests
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
├── .github/workflows/          # CI + image publishing
├── docker-compose.yml
└── README.md
```

## Requirements

- Python 3.10+
- Node.js 20+
- npm
- Git
- Docker Desktop (optional, for the one-command setup)

## Quick start with Docker (PostgreSQL + everything)

```bash
cp .env.example .env        # set SECRET_KEY and POSTGRES_PASSWORD
docker compose up --build   # open http://localhost:8080
```

Set `INSTALL_DL=false` in `.env` for a much smaller image without PyTorch/TensorFlow.
See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for HTTPS and server deployment.

## Local development setup

### 1. Clone the repository

```bash
git clone https://github.com/Sooraj3045/IntelliML.git
cd IntelliML
```

### 2. Start the backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r requirements-dl.txt   # optional: PyTorch + TensorFlow (large download)
python manage.py migrate
python manage.py runserver
```

SQLite is used unless you set `DB_ENGINE=postgres` (see [POSTGRESQL.md](docs/POSTGRESQL.md)).
Without the optional deep-learning packages the app still works; those algorithms are shown as "not installed".

Backend API: http://127.0.0.1:8000/api/health/

### 3. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL provided by Vite, usually:

http://localhost:5173/

## Running the tests

```bash
cd backend  && python manage.py test        # API, trainer, PyTorch, TensorFlow (DL tests skip if not installed)
cd frontend && npm test                     # API client + UI behaviour
```

GitHub Actions (`.github/workflows/ci.yml`) runs both suites, the PyTorch/TensorFlow tests, the backend against a PostgreSQL service, and builds the Docker images.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health/` | API health check |
| GET, POST | `/api/datasets/` | List and upload datasets |
| GET | `/api/datasets/<id>/preview/` | Preview a dataset |
| GET | `/api/algorithms/` | Algorithms per task and whether each framework is installed |
| GET, POST | `/api/experiments/` | List and create (train) experiments |

Algorithm ids: `logistic_regression`, `linear_regression`, `random_forest`, `decision_tree`, `pytorch_mlp`, `tensorflow_mlp`.

## Current Limitations

- **No authentication:** every API endpoint is open (`AllowAny`) and all users share the same datasets. Do not expose a deployment to the public internet without putting authentication or an access-controlling reverse proxy in front of it.
- Training runs synchronously inside the HTTP request (gunicorn timeout 300 s). Neural networks on large datasets can exceed this; a background job queue (Celery) is on the roadmap.
- The neural networks are fixed-architecture tabular MLPs (64-32 hidden units, 40 epochs). Image/text workflows are not included.
- Trained models are not saved, so there is no prediction endpoint yet.
- Uploaded datasets are limited to 10 MB.
- The Docker setup was written for single-server deployment (one host, Docker Compose).

## Roadmap

See [ROADMAP.md](docs/ROADMAP.md) for planned improvements.

Planned areas include model export, prediction APIs, authentication, background training jobs and hyper-parameter tuning.
