FROM python:3.13-slim

WORKDIR /app

# Install uv (matches your local dev setup, so behavior stays consistent)
RUN pip install --no-cache-dir uv

# Copy dependency files first so Docker can cache this layer
# separately from your source code
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Now copy the actual source
COPY . .

EXPOSE 8001

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]