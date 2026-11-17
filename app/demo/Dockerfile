# FR : Image de la plateforme BADGER GRC. Construite et scannee a l'etape 4 du pipeline (Trivy, SBOM
#      Syft, signature cosign). Construction en deux etapes : les dependances sont installees dans une
#      couche jetable, seule la bibliotheque resultante est copiee, ce qui retire pip, les outils de
#      compilation et les caches de l'image finale et reduit d'autant la surface scannee.
#      Utilisateur non root, aucun shell necessaire a l'execution.
# EN : BADGER GRC platform image. Built and scanned at pipeline stage 4 (Trivy, Syft SBOM, cosign
#      signature). Two-stage build: dependencies are installed in a throwaway layer and only the
#      resulting library tree is copied, which removes pip, build tooling and caches from the final
#      image and shrinks the scanned surface accordingly. Non-root user, no shell needed at runtime.
# Source : https://docs.docker.com/build/building/best-practices/
FROM python:3.12-slim-bookworm AS build

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

# FR : Correctifs de securite du systeme de base, puis suppression des listes de paquets.
# EN : Base system security updates, then removal of the package lists.
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

COPY --from=build /install /usr/local

WORKDIR /app
COPY app.py auth.py db.py ./
COPY static/ ./static/

# FR : Utilisateur dedie sans privilege (CIS Docker 4.1). Le conteneur tourne avec une racine en
#      lecture seule : rien n'est ecrit en dehors de /tmp monte en volume.
# EN : Dedicated unprivileged user (CIS Docker 4.1). The container runs with a read-only root
#      filesystem: nothing is written outside the mounted /tmp volume.
RUN useradd --system --uid 10001 --no-create-home badger \
 && chown -R 10001:0 /app
USER 10001

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2).status == 200 else 1)"]
CMD ["python", "app.py"]
