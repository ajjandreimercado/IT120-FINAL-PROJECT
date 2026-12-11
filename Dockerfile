# 1. Base image: small official Python runtime
FROM python:3.12-slim

# 2. Python settings: no .pyc files, log output straight to `docker logs`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. All following commands run inside /app in the image
WORKDIR /app

# 4. Install dependencies first so this layer is cached when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application source code
COPY . .

# 6. Run as a non-root user for security
RUN useradd --create-home appuser
USER appuser

# 7. Document the port the app listens on (mapped to the host in compose.yaml)
EXPOSE 8000

# 8. Start the production WSGI server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
