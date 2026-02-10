# 1. Base Image: Start with a lightweight Python Linux setup
FROM python:3.11-slim

# 2. Set Environment Variables
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files (useless in containers)
# PYTHONUNBUFFERED: Ensures logs are printed immediately to the console
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Work Directory: Create a folder inside the container
WORKDIR /app

# 4. Install System Dependencies
# We need 'libpq-dev' and 'gcc' to build psycopg2 (Postgres driver)
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 5. Dependencies: Copy requirements first (Caching layer)
# If you change code but not requirements, Docker skips this slow step!
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy Code: Copy your entire 'app' folder into the container
COPY . .

# 7. Command: What happens when the container starts?
# Run uvicorn server on port 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]