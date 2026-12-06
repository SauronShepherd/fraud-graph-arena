FROM node:22-alpine AS frontend-build

WORKDIR /workspace/apps/web
COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci
COPY apps/web ./
RUN npm run build

FROM python:3.12-slim AS web

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FGA_ENVIRONMENT=development \
    FGA_ROUND_REPOSITORY=sqlite \
    FGA_SQLITE_PATH=/app/.fga/fga.sqlite3 \
    FGA_FRONTEND_DIST=/app/apps/web/dist

COPY pyproject.toml README.md ./
COPY src ./src
COPY case-data ./case-data
COPY case-packages ./case-packages
COPY config ./config
COPY contracts ./contracts
COPY schemas ./schemas
COPY apps/web/public ./apps/web/public
COPY --from=frontend-build /workspace/apps/web/dist ./apps/web/dist

RUN pip install --no-cache-dir .
RUN mkdir -p /app/.fga

EXPOSE 8000
CMD ["python", "-m", "fraud_graph_arena.runtime"]
