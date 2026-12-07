FROM python:3.11-slim
WORKDIR /app

# Install git, Docker CLI + Compose, Ansible + Lint, and Terraform
RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl unzip ca-certificates docker.io docker-compose \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir ansible-core ansible-lint

ARG TARGETARCH=amd64
ARG TF_VERSION=1.9.8
RUN curl -fsSL "https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_${TARGETARCH}.zip" -o /tmp/terraform.zip \
    && unzip -o /tmp/terraform.zip -d /usr/local/bin/ \
    && rm -f /tmp/terraform.zip \
    && chmod +x /usr/local/bin/terraform \
    && apt-get update && apt-get install -y --no-install-recommends docker-cli && rm -rf /var/lib/apt/lists/*

COPY . /app
RUN pip install --no-cache-dir -e .
EXPOSE 8000
CMD ["uvicorn", "infrapilot.server:app", "--host", "0.0.0.0", "--port", "8000"]
