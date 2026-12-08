FROM node:20-alpine AS frontend-builder

WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci || npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    POLICIES_DIR=/app/policies \
    FRONTEND_DIST=/app/frontend/dist

COPY requirements.txt .
COPY policies/ ./policies/
COPY src/ ./src/
COPY tests/ ./tests/
COPY --from=frontend-builder /frontend/dist ./frontend/dist

EXPOSE 8000

CMD ["python", "-m", "src.app"]
