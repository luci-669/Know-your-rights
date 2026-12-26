FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
COPY data/processed/chunks.json ./data/processed/chunks.json
RUN uv sync --frozen --no-dev

CMD ["sh", "-c", "uv run --no-sync uvicorn know_your_rights.api:app --host 0.0.0.0 --port ${PORT:-8000}"]