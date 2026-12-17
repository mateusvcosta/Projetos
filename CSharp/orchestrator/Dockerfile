FROM python:3.12-slim AS build
WORKDIR /src
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels fastapi uvicorn kubernetes && rm -rf /wheels
COPY model_client.py policy.py server.py ./
USER 65532:65532
CMD ["python","-m","uvicorn","server:app","--host","0.0.0.0","--port","8080"]
