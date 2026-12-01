# Day 03 — P1: FastAPI app and multi-stage Dockerfile

> [Day 03 plan](../../../daily-plan/day-03.md) · [Project](../README.md)

### Lab steps

1. Create `app/` in the P1 repo:
   ```
   app/
     main.py
     requirements.txt
     tests/test_health.py
   Dockerfile
   .dockerignore
   ```
2. `app/main.py`:
   ```python
   from fastapi import FastAPI
   import os

   app = FastAPI(title="rag-platform")

   @app.get("/healthz")
   def healthz():
       return {"status": "ok", "version": os.getenv("APP_VERSION", "dev")}
   ```
3. `app/tests/test_health.py` with `fastapi.testclient.TestClient` that checks status 200.
4. Multi-stage `Dockerfile`:
   ```dockerfile
   FROM python:3.12-slim AS build
   WORKDIR /app
   COPY app/requirements.txt .
   RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

   FROM python:3.12-slim
   RUN useradd -r -u 10001 appuser
   WORKDIR /app
   COPY --from=build /install /usr/local
   COPY app/ .
   USER appuser
   EXPOSE 8000
   HEALTHCHECK CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/healthz')"
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```
5. Build and run it: `docker build -t rag-platform:dev . && docker run -p 8000:8000 rag-platform:dev`. Then `curl localhost:8000/healthz`.
6. Check the image size (`docker images`). Note it in the README.
