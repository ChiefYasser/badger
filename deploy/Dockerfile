# The BADGER website as a container image. Built and signed by the pipeline (stage 6b).
# Nginx runs as a non-root user (uid 101) and listens on 8080.
#
# Built on Alpine, not on the nginxinc/nginx-unprivileged image: that image still shipped
# nginx 1.30.6, which is affected by CVE-2026-123007 (CRITICAL, fixed in 1.30.7). Alpine's
# own repository carries the patched nginx, so the version is required here.
FROM docker.io/library/alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf

# The build fails rather than fall back to a vulnerable nginx.
RUN apk upgrade --no-cache \
 && apk add --no-cache "nginx>=1.30.8" \
 && nginx -v

# Main configuration. Everything nginx writes goes to /tmp or to stdout, so the
# container works with a read-only root filesystem and no privileges.
COPY <<'EOF' /etc/nginx/nginx.conf
worker_processes auto;
error_log /dev/stderr notice;
pid /tmp/nginx.pid;

events {
    worker_connections 1024;
}

http {
    proxy_temp_path /tmp/proxy_temp;
    client_body_temp_path /tmp/client_temp;
    fastcgi_temp_path /tmp/fastcgi_temp;
    uwsgi_temp_path /tmp/uwsgi_temp;
    scgi_temp_path /tmp/scgi_temp;

    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    access_log /dev/stdout;
    sendfile on;
    keepalive_timeout 65;

    include /etc/nginx/conf.d/*.conf;
}
EOF

LABEL org.opencontainers.image.title="badger-site" \
      org.opencontainers.image.source="https://github.com/ChiefYasser/badger"

RUN rm -f /etc/nginx/http.d/*.conf && mkdir -p /etc/nginx/conf.d /usr/share/nginx/html
COPY --chown=101:101 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 site/ /usr/share/nginx/html/

USER 101
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
