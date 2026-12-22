# sso deployment (dostx-sv2)

Run commands as `dostx` with `sudo` where shown. Paste each stage's output before moving on.

## 1. Clone

```bash
sudo mkdir -p /srv/sso && sudo chown dostx:dostx /srv/sso
git clone git@github-dostx-ro-sso:dostregionx/sso.git /srv/sso
```

The `github-dostx-ro-sso` host alias uses a read-only deploy key (`~/.ssh/config`).

## 2. Settings

```bash
cd /srv/sso
cp .env.example .env && chmod 600 .env
sed -i "s|^PG_PASS=.*|PG_PASS=$(openssl rand -base64 36 | tr -d '\n/+=')|" .env
sed -i "s|^AUTHENTIK_SECRET_KEY=.*|AUTHENTIK_SECRET_KEY=$(openssl rand -base64 60 | tr -d '\n/+=')|" .env
sed -i "s|^AUTHENTIK_BOOTSTRAP_PASSWORD=.*|AUTHENTIK_BOOTSTRAP_PASSWORD=$(openssl rand -base64 24 | tr -d '\n/+=')|" .env
mkdir -p data certs backups && chmod 700 backups
```

Copy the `AUTHENTIK_BOOTSTRAP_PASSWORD` value into the office vault as "SSO akadmin".

### mailgw login

Add to `/srv/mailgw/config/mailgw.toml`, then `cd /srv/mailgw && docker compose restart mailgw`:

```toml
[systems.sso]
password = "<openssl rand -hex 24>"
route = "mis"
from_name = "DOST NM Sign-in"
reply_to = "mis@region10.dost.gov.ph"
```

Put the same password in `.env` as `AUTHENTIK_EMAIL__PASSWORD`.

## 3. Start

```bash
cd /srv/sso
docker compose pull
docker compose up -d
docker compose ps
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8143/-/health/ready/
```

`200` means ready (the first start runs migrations and can take a few minutes).

After the first successful admin sign-in, delete the `AUTHENTIK_BOOTSTRAP_PASSWORD` line from `.env`
and run `docker compose up -d` (it is only read on the very first start).

## 4. Certificate and Nginx

```bash
sudo cp nginx/sso-step1-http.conf /etc/nginx/sites-available/sso.region10.dost.gov.ph
sudo ln -sf /etc/nginx/sites-available/sso.region10.dost.gov.ph /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot certonly --webroot -w /var/www/certbot -d sso.region10.dost.gov.ph
sudo cp nginx/sso.region10.dost.gov.ph.conf /etc/nginx/sites-available/sso.region10.dost.gov.ph
sudo nginx -t && sudo systemctl reload nginx
```

Renewal uses the existing certbot timer and the port-80 ACME location.

## 5. Office DNS

Copy `dnsmasq/sso.conf` next to the other office names and restart dnsmasq, then from an office PC
and from VPN: `nslookup sso.region10.dost.gov.ph` should answer `172.16.0.2`.

## 6. Backups

`scripts/db-dump.sh` writes `backups/sso-db-*.sql.gz` (keeps 14). Run it before the nightly restic job
and include `/srv/sso/.env`, `/srv/sso/data` and `/srv/sso/backups` in the restic paths.

## Upgrades

Authentik supports upgrading one release at a time (2026.11 → 2027.2 → …); skipping releases is
not supported. For each step:

```bash
cd /srv/sso
./scripts/db-dump.sh
sed -i 's/^AUTHENTIK_TAG=.*/AUTHENTIK_TAG=<next version>/' .env
docker compose pull && docker compose up -d
```

Read that release's notes first for breaking changes.

## Restore

```bash
cd /srv/sso
docker compose stop server worker
gunzip -c backups/sso-db-<stamp>.sql.gz | docker compose exec -T postgresql sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
docker compose start server worker
```

`.env` must be the same one used when the dump was made (the secret key signs stored data).

## If SSO is down

Every system keeps its local break-glass admin. Staff can sign in to systems that still accept
local passwords until SSO is back.
