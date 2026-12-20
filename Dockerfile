
# 1. Use official Python runtime
FROM python:3.12-slim-bookworm

# 2. Set application working directory
WORKDIR /app

# 3. Copy dependencies
COPY requirements.txt .

# 4. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy backend application
COPY backend/ ./backend/

# 6. Copy frontend assets (served by FastAPI from /app/frontend)
COPY frontend/ ./frontend/

# 7. Expose FastAPI port
EXPOSE 8000

# 8. Start FastAPI application
CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]
