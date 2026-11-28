#!/usr/bin/env bash
# One-time VPS setup for the BADGER website. Safe to run again.
#
#   sudo bash setup-vps.sh badger_ci.pub
#
# It only ADDS things: a locked "badger-ci" user, /var/www/badger, one Nginx site and one
# certificate. It never edits another site, never touches Docker, and undoes its own Nginx
# change if the configuration test fails or the other website stops answering the same way.
set -euo pipefail

DOMAIN="badger.snmi.sarl"
OTHER_DOMAIN="quarawain.com"
CI_USER="badger-ci"
WEB_ROOT="/var/www/badger"
ACME_ROOT="/var/www/badger-acme"
TMP_CERT_DIR="/etc/ssl/badger"
# "zz-" makes Nginx load this file last, so it never becomes the default site.
SITE="/etc/nginx/sites-available/zz-badger"
LINK="/etc/nginx/sites-enabled/zz-badger"

die() { echo "ERROR: $*" >&2; exit 1; }
step() { echo; echo "==> $*"; }

[ "$(id -u)" = 0 ] || die "run this with sudo"
PUBKEY_FILE="${1:-}"
[ -f "$PUBKEY_FILE" ] || die "usage: sudo bash setup-vps.sh badger_ci.pub"
PUBKEY="$(tr -d '\r\n' < "$PUBKEY_FILE")"
case "$PUBKEY" in ssh-ed25519\ *) ;; *) die "$PUBKEY_FILE is not an ed25519 public key" ;; esac

other_status() {
  curl -s -o /dev/null -m 15 -w '%{http_code}' --resolve "$OTHER_DOMAIN:443:127.0.0.1" "https://$OTHER_DOMAIN/" || true
}

step "Checking $OTHER_DOMAIN before any change"
BEFORE="$(other_status)"
echo "$OTHER_DOMAIN answers: $BEFORE"
nginx -t >/dev/null 2>&1 || die "the Nginx configuration is already invalid; nothing was changed"

step "Installing rsync if missing"
command -v rsync >/dev/null || apt-get install -y rsync
command -v rrsync >/dev/null || die "rrsync not found (it ships with the rsync package)"

step "Creating the deploy user (no password, no sudo, no docker)"
id "$CI_USER" >/dev/null 2>&1 || useradd --create-home --shell /bin/bash "$CI_USER"
install -d -m 755 -o "$CI_USER" -g "$CI_USER" "$WEB_ROOT"
install -d -m 755 "$ACME_ROOT"
install -d -m 700 -o "$CI_USER" -g "$CI_USER" "/home/$CI_USER/.ssh"
# The CI key can do one thing only: write files into the web folder.
printf 'restrict,command="%s -wo %s" %s\n' "$(command -v rrsync)" "$WEB_ROOT" "$PUBKEY" > "/home/$CI_USER/.ssh/authorized_keys"
chown "$CI_USER:$CI_USER" "/home/$CI_USER/.ssh/authorized_keys"
chmod 600 "/home/$CI_USER/.ssh/authorized_keys"
if [ ! -f "$WEB_ROOT/index.html" ]; then
  echo '<!doctype html><title>BADGER</title><p>BADGER: waiting for the first deployment.</p>' > "$WEB_ROOT/index.html"
  chown "$CI_USER:$CI_USER" "$WEB_ROOT/index.html"
fi

write_site() { # certificate key
  cat > "$SITE" <<EOF
# Managed by BADGER deploy/setup-vps.sh
server {
    listen 80;
    listen [::]:80;
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name $DOMAIN;

    ssl_certificate     $1;
    ssl_certificate_key $2;

    root $WEB_ROOT;
    index index.html;

    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options DENY always;
    add_header Referrer-Policy strict-origin-when-cross-origin always;

    location ^~ /.well-known/acme-challenge/ {
        root $ACME_ROOT;
    }

    location / {
        expires -1;
        try_files \$uri \$uri/ =404;
    }

    location /assets/ {
        expires 7d;
    }
}
EOF
}

undo() {
  rm -f "$LINK"
  nginx -t >/dev/null 2>&1 && systemctl reload nginx
}

apply_site() {
  ln -sfn "$SITE" "$LINK"
  if ! nginx -t; then undo; die "Nginx rejected the new site; it has been removed"; fi
  systemctl reload nginx
  sleep 2
  local after
  after="$(other_status)"
  if [ "$after" != "$BEFORE" ]; then undo; die "$OTHER_DOMAIN changed from $BEFORE to $after; the BADGER site has been removed"; fi
}

# Remove the earlier hand-made BADGER entry, if any, to avoid a duplicate server name.
if [ -f /etc/nginx/sites-available/badger ] && grep -q "server_name $DOMAIN;" /etc/nginx/sites-available/badger; then
  rm -f /etc/nginx/sites-enabled/badger /etc/nginx/sites-available/badger
fi

LIVE="/etc/letsencrypt/live/$DOMAIN"
if [ ! -f "$LIVE/fullchain.pem" ]; then
  step "Adding the site with a temporary certificate"
  install -d -m 700 "$TMP_CERT_DIR"
  openssl req -x509 -nodes -newkey rsa:2048 -days 30 -subj "/CN=$DOMAIN" -addext "subjectAltName=DNS:$DOMAIN" \
    -keyout "$TMP_CERT_DIR/key.pem" -out "$TMP_CERT_DIR/cert.pem" >/dev/null 2>&1
  write_site "$TMP_CERT_DIR/cert.pem" "$TMP_CERT_DIR/key.pem"
  apply_site

  step "Requesting a Let's Encrypt certificate"
  certbot certonly --webroot -w "$ACME_ROOT" -d "$DOMAIN" --non-interactive --agree-tos \
    --deploy-hook "systemctl reload nginx" || echo "WARNING: certificate request failed; the temporary certificate stays in place."
fi

if [ -f "$LIVE/fullchain.pem" ]; then
  step "Using the Let's Encrypt certificate"
  write_site "$LIVE/fullchain.pem" "$LIVE/privkey.pem"
  apply_site
fi

step "Result"
echo "$DOMAIN on this server: $(curl -sk -m 15 --resolve "$DOMAIN:443:127.0.0.1" "https://$DOMAIN/" | grep -o '<title>[^<]*' | head -1 | cut -c8-)"
echo "$OTHER_DOMAIN before: $BEFORE, after: $(other_status)"
[ -f "$LIVE/fullchain.pem" ] && echo "certificate: Let's Encrypt" || echo "certificate: TEMPORARY"
echo
echo "VPS_KNOWN_HOSTS secret (one line):"
echo "$(curl -4 -s -m 10 ifconfig.me) $(cut -d' ' -f1,2 /etc/ssh/ssh_host_ed25519_key.pub)"
