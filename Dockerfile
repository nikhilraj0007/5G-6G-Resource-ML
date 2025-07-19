# Multi-stage Dockerfile for 5G/6G Bandwidth Allocation RL Application

# Stage 1: Backend
FROM python:3.9-slim as backend

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY data/ ./data/
COPY rl/ ./rl/
COPY backend/ ./backend/
COPY models/ ./models/

# Create necessary directories
RUN mkdir -p logs

# Expose backend port
EXPOSE 8000

# Stage 2: Frontend
FROM node:16-alpine as frontend

WORKDIR /app

# Copy frontend package files
COPY frontend/package*.json ./

# Install frontend dependencies
RUN npm ci --only=production

# Copy frontend source code
COPY frontend/src/ ./src/
COPY frontend/public/ ./public/
COPY frontend/tailwind.config.js .
COPY frontend/postcss.config.js .

# Build frontend
RUN npm run build

# Stage 3: Final image
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend from stage 1
COPY --from=backend /app/data/ ./data/
COPY --from=backend /app/rl/ ./rl/
COPY --from=backend /app/backend/ ./backend/
COPY --from=backend /app/models/ ./models/
COPY --from=backend /app/logs/ ./logs/

# Copy frontend build from stage 2
COPY --from=frontend /app/build/ ./frontend/build/

# Copy nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Create startup script
COPY start.sh .
RUN chmod +x start.sh

# Expose ports
EXPOSE 80 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start the application
CMD ["./start.sh"] 