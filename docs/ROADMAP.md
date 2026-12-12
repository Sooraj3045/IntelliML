# IntelliML roadmap

## Phase 1 — Starter MVP ✅
- CSV upload and preview
- Scikit-learn classification and regression
- Basic model metrics and experiment history
- React + Django REST API

## Phase 2 — Engineering foundations ✅
- PostgreSQL support (driver included, used by Docker and CI)
- PyTorch and TensorFlow tabular models with stored loss history
- Backend (API, trainer, deep learning) and frontend tests
- Docker Compose deployment, GitHub Actions CI, image publishing

## Phase 3 — Stronger ML workflow
- Data profiling, missing-value report and charts
- Configurable train/test split and preprocessing
- Hyperparameter tuning and cross-validation
- Model comparison leaderboard
- Loss-curve charts in the UI (data is already stored in `details.loss_history`)

## Phase 4 — Platform maturity
- Authentication and per-user permissions
- Background training jobs with Celery + Redis
- Model registry and prediction API
- TensorFlow/PyTorch image-classification workflow
