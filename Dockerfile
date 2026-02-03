FROM node:22-alpine AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN pip install --no-cache-dir supervisor

COPY backend/pyproject.toml ./backend/
RUN pip install --no-cache-dir ./backend/

COPY backend/ ./backend/

COPY --from=frontend-build /app/frontend/.next/standalone/frontend ./frontend
COPY --from=frontend-build /app/frontend/.next/static ./frontend/.next/static
COPY --from=frontend-build /app/frontend/public ./frontend/public

COPY supervisord.conf /etc/supervisord.conf

EXPOSE 8080

ENV NODE_ENV=production
ENV BACKEND_URL=http://localhost:8000
ENV PORT=3000

CMD ["supervisord", "-c", "/etc/supervisord.conf"]
