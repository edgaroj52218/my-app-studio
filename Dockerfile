FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN groupadd --gid 10001 studio && useradd --uid 10001 --gid studio --no-create-home studio \
    && install -d -m 700 -o studio -g studio /app/runtime
COPY app/ app/
COPY studio_tools/ studio_tools/
USER studio
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
