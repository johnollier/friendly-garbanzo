# friendly-garbanzo

A simple Flask web application that renders and handles a text-based contact form.
Form submissions are saved in PostgreSQL.

## Run in Codespaces

The Codespaces dev container starts PostgreSQL and Keycloak automatically.
PostgreSQL data is kept in a Docker volume while the Codespace exists. Keycloak
is available on port 8080; its development admin credentials are `admin` /
`admin`.

```bash
python application.py
```

Open the forwarded port 5000 to use the application. PostgreSQL is available to the application
at `db:5432`; the development connection URL is configured in the Compose file.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose -f .devcontainer/docker-compose.yml up -d db keycloak
export DATABASE_URL=postgresql://friendly_garbanzo:friendly_garbanzo@localhost:5432/friendly_garbanzo
export SECRET_KEY="$(openssl rand -hex 32)"
export AUTH_ENABLED=true
export OIDC_ISSUER=http://localhost:8080/realms/friendly-garbanzo
export OIDC_CLIENT_ID=friendly-garbanzo
export OIDC_CLIENT_SECRET=replace-with-client-secret
export SESSION_COOKIE_SECURE=false
python application.py
```

Before logging in, configure a Keycloak realm and client:

1. Open <http://localhost:8080> and sign in with `admin` / `admin`.
2. Create a realm named `friendly-garbanzo`.
3. In that realm, create an OpenID Connect client named `friendly-garbanzo`.
   Enable client authentication and standard flow.
4. Set its valid redirect URI to `http://127.0.0.1:5000/auth/callback`, then
   copy its client secret from the Credentials tab into `OIDC_CLIENT_SECRET`.

Open <http://127.0.0.1:5000> to use the application. The application does not accept or save
file uploads. The Compose database and Keycloak credentials are for development
only.

## Run with Docker

Build and start the application image:

```bash
docker build -t friendly-garbanzo .
docker run --rm -p 5000:5000 \
  -e DATABASE_URL=postgresql://friendly_garbanzo:friendly_garbanzo@host.docker.internal:5432/friendly_garbanzo \
  -e SECRET_KEY=replace-with-a-secret \
  -e AUTH_ENABLED=true \
  -e OIDC_ISSUER=https://identity-provider.example \
  -e OIDC_CLIENT_ID=your-client-id \
  -e OIDC_CLIENT_SECRET=your-client-secret \
  friendly-garbanzo
```

Set `DATABASE_URL` to a PostgreSQL server reachable from the container, and
provide the OIDC settings described below. Keep secrets out of source control.

## OpenID Connect login

Set `AUTH_ENABLED=true` to require an OpenID Connect login. Authentication is
enabled by default. Set `AUTH_ENABLED=false` to bypass login (for trusted local
development only); OIDC settings are not required when authentication is
disabled. A `SECRET_KEY` is still required to protect form submissions with
CSRF validation. Configure an issuer that supports OIDC discovery, and register
this callback URL with the identity provider:

```text
http://127.0.0.1:5000/auth/callback
```

Set these environment variables before starting the application:

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export AUTH_ENABLED=true
export OIDC_ISSUER="https://identity-provider.example"
export OIDC_CLIENT_ID="your-client-id"
export OIDC_CLIENT_SECRET="your-client-secret"
```

For local HTTP development, also set
`SESSION_COOKIE_SECURE=false`. In production, serve the application over HTTPS and
leave secure session cookies enabled. Keep the client secret and session key
out of source control. Configure the identity provider's allowed callback URL
to match the public application URL, including `/auth/callback`.
