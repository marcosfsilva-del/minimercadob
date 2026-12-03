FROM python:3.12-slim

WORKDIR /app

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-slim

WORKDIR /app
ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY --from=builder /install /usr/local
COPY . .

RUN mkdir -p data

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
