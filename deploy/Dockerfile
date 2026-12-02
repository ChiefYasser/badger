# The BADGER website as a container image. Built and signed by the pipeline (stage 6b).
# Nginx runs as a non-root user and listens on 8080.
FROM docker.io/nginxinc/nginx-unprivileged:1.29-alpine@sha256:0c79d56aee561a1d81c63f00eee5fb5fe29279560cdc55e91425133104c7fbe6

LABEL org.opencontainers.image.title="badger-site" \
      org.opencontainers.image.source="https://github.com/ChiefYasser/PFA-5IIR5-badger-Nmar-lagrini"

COPY --chown=101:101 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 site/ /usr/share/nginx/html/

USER 101
EXPOSE 8080
