FROM registry.access.redhat.com/ubi9/python-39:latest

LABEL name="package-info" \
      summary="Flask API returning PyPI package info and parsing YAML" \
      maintainer="Diana Shekhter"

WORKDIR /opt/app-root/src

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=dev

# Install dependencies first so this layer is cached between code changes
COPY --chown=1001:0 requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY --chown=1001:0 app/ app/

USER 1001

EXPOSE 8080

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app.main:app"]