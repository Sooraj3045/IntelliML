# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TF_CPP_MIN_LOG_LEVEL=2

WORKDIR /app

# Build with --build-arg INSTALL_DL=false for a much smaller scikit-learn-only image.
ARG INSTALL_DL=true
COPY requirements.txt requirements-dl.txt ./
RUN pip install -r requirements.txt \
    && if [ "$INSTALL_DL" = "true" ]; then \
         pip install torch --extra-index-url https://download.pytorch.org/whl/cpu \
         && pip install -r requirements-dl.txt; \
       fi

COPY . .
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /app/media /app/staticfiles \
    && chown -R app:app /app
USER app

EXPOSE 8000
ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--timeout", "300", "--access-logfile", "-"]
