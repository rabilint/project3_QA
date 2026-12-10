FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["sh", "-c", "python .claude/hooks/block_secrets.py --files tests/ pages/ features/ app/ && python .claude/hooks/lint_and_check.py --files tests/ pages/ features/ && pytest -m api && behave --no-capture"]
