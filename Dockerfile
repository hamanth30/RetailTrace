FROM node:26-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
ENV VITE_API_BASE=/api/v1
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt backend/constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt
COPY backend/ backend/
COPY scripts/ scripts/
COPY --from=ui /ui/dist public/
USER 65532:65532
CMD ["python","-m","uvicorn","backend.app.serve:app","--host","0.0.0.0","--no-access-log"]
