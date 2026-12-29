FROM node:26-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
ENV VITE_API_BASE=/api/v1
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/runtime.txt backend/constraints.txt ./
RUN pip install --no-cache-dir -r runtime.txt -c constraints.txt
COPY backend/app/ backend/app/
COPY --from=ui /ui/dist frontend/dist/
ENV APP_ENV=production ASSESSMENT_DEMO=false CORS_ORIGINS=[] PORT=8000
USER 65532:65532
CMD ["sh","-c","exec python -m uvicorn backend.app.serve:app --host 0.0.0.0 --port \"$PORT\" --no-access-log --no-proxy-headers"]
