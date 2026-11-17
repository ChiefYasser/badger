# FR : Image de l'application de demonstration. Construite et scannee a l'etape 4 du pipeline
#      (Trivy, SBOM Syft, signature cosign). Utilisateur non root, aucun shell interactif necessaire.
# EN : Demo application image. Built and scanned at pipeline stage 4 (Trivy, Syft SBOM, cosign
#      signature). Non-root user, no interactive shell required.
# Source : https://docs.docker.com/build/building/best-practices/
FROM python:3.12-slim-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# FR : Correctifs de securite du systeme de base. / EN : Base system security updates.
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# FR : Utilisateur dedie sans privilege (CIS Docker 4.1). / EN : Dedicated unprivileged user (CIS Docker 4.1).
RUN useradd --system --uid 10001 --no-create-home badger
USER 10001

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2).status == 200 else 1)"]
CMD ["python", "app.py"]
