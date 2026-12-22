# Build from the repository root with docker build -f backend/Dockerfile .
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /opt/enose
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt && \
    useradd --create-home --uid 10001 enose && \
    install -d -o enose -g enose /opt/enose/backend/instance
COPY backend/*.py backend/
COPY frontend/ frontend/
USER enose
WORKDIR /opt/enose/backend
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ['PORT'] + '/health', timeout=3)"
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:$PORT --threads 4 'app:create_app()'"]
