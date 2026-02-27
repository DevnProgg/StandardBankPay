FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV API_KEY=sbp_test_sk_8f3920
ENV CLIENT_ID=sbp-client-001
ENV WEBHOOK_SECRET=sbp_webhook_secret

# Install Python deps first (better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "2", "--bind", "0.0.0.0:5050", "app:create_app()"]