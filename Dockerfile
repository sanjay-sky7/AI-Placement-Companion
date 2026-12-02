FROM node:22-bookworm-slim AS build
WORKDIR /app
COPY package.json vite.config.ts tailwind.config.cjs postcss.config.cjs tsconfig.match.json index.html ./
COPY src ./src
RUN npm install && npm run build
FROM python:3.12-slim-bookworm
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends nodejs antiword fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server ./server
COPY --from=build /app/server/matching ./server/matching
COPY --from=build /app/dist ./dist
RUN useradd --create-home --uid 10001 ascend && mkdir -p /app/data && chown -R ascend:ascend /app/data
USER ascend
EXPOSE 8000
CMD ["python","-m","uvicorn","server.app:app","--host","0.0.0.0","--port","8000"]
