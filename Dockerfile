FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY fogwatch ./fogwatch
COPY data ./data
ENV FOGWATCH_DB=/app/datos/fogwatch.sqlite3
VOLUME ["/app/datos"]
HEALTHCHECK --interval=60s --timeout=10s --start-period=90s --retries=3 \
  CMD python -c "import os,time,sys; sys.exit(0 if time.time()-os.path.getmtime('/tmp/fogwatch-vivo')<120 else 1)"
CMD ["python", "-u", "-m", "fogwatch.bot"]
