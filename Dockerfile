FROM node:22-alpine AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir supervisor

COPY backend/ ./backend/
RUN pip install --no-cache-dir ./backend/

COPY --from=frontend-build /app/frontend/.next/standalone ./frontend-standalone
COPY --from=frontend-build /app/frontend/.next/static ./frontend-standalone/frontend/.next/static
COPY --from=frontend-build /app/frontend/public ./frontend-standalone/frontend/public

COPY supervisord.conf /etc/supervisord.conf

EXPOSE 8080

ENV NODE_ENV=production
ENV BACKEND_URL=http://localhost:8000

CMD ["supervisord", "-c", "/etc/supervisord.conf"]
