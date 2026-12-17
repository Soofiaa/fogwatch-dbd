FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY fogwatch ./fogwatch
COPY data ./data
ENV FOGWATCH_DB=/app/datos/fogwatch.sqlite3
VOLUME ["/app/datos"]
CMD ["python", "-m", "fogwatch.bot"]
