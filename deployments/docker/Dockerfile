FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY pyproject.toml README.md LICENSE MANIFEST.in ./
COPY python ./python
RUN pip install --no-cache-dir .
COPY configs ./configs
COPY deployments/docker/entrypoint.sh /usr/local/bin/ultraf-entrypoint
RUN chmod +x /usr/local/bin/ultraf-entrypoint

EXPOSE 8000
USER 10001:10001
ENTRYPOINT ["ultraf-entrypoint"]
CMD ["ultraf", "run", "--host", "0.0.0.0", "--port", "8000"]
