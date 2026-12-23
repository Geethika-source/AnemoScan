FROM node:22-trixie-slim AS frontend
WORKDIR /build

ARG VITE_SUPABASE_URL
ARG VITE_SUPABASE_PUBLISHABLE_KEY

ENV VITE_SUPABASE_URL=${VITE_SUPABASE_URL}
ENV VITE_SUPABASE_PUBLISHABLE_KEY=${VITE_SUPABASE_PUBLISHABLE_KEY}

COPY 08_Application/frontend/package*.json ./
RUN npm ci
COPY 08_Application/frontend/ ./
RUN npm run build

FROM python:3.12-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
WORKDIR /srv/anemoscan
RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends libgomp1 tesseract-ocr tesseract-ocr-eng && rm -rf /var/lib/apt/lists/*
COPY requirements-production.txt ./
RUN pip install --no-cache-dir -r requirements-production.txt
COPY 08_Application/backend/app/ 08_Application/backend/app/
COPY 07_Model_Validation/HPLC/Final_Model_v1/btt_screening_model.joblib 07_Model_Validation/HPLC/Final_Model_v1/btt_screening_model.joblib
COPY --from=frontend /build/dist/ 08_Application/backend/static/
RUN useradd --create-home appuser
USER appuser
WORKDIR /srv/anemoscan/08_Application/backend
RUN python -c "from app.btt import load_bundle; load_bundle()"
EXPOSE 10000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '10000') + '/ready', timeout=3).close()" || exit 1
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1 --no-access-log"]
