FROM python:3.11-alpine

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ /app/src/
COPY pyproject.toml /app/

ENTRYPOINT ["python", "-m", "src.main"]
