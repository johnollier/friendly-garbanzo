# friendly-garbanzo

A simple Flask web app that renders and handles a text-based contact form.
Form submissions are saved in PostgreSQL.

## Run in Codespaces

The Codespaces dev container starts PostgreSQL automatically. Its data is kept
in a Docker volume while the Codespace exists.

```bash
python app.py
```

Open the forwarded port 5000 to use the app. PostgreSQL is available to the app
at `db:5432`; the development connection URL is configured in the Compose file.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose -f .devcontainer/docker-compose.yml up -d db
export DATABASE_URL=postgresql://friendly_garbanzo:friendly_garbanzo@localhost:5432/friendly_garbanzo
python app.py
```

Open <http://127.0.0.1:5000> to submit the form. The app does not accept or
save file uploads. The Compose database credentials are for development only.

## Run with Docker

Build and start the application image:

```bash
docker build -t friendly-garbanzo .
docker run --rm -p 5000:5000 \
  -e DATABASE_URL=postgresql://friendly_garbanzo:friendly_garbanzo@host.docker.internal:5432/friendly_garbanzo \
  -e SECRET_KEY=replace-with-a-secret \
  -e OIDC_ISSUER=https://identity-provider.example \
  -e OIDC_CLIENT_ID=your-client-id \
  -e OIDC_CLIENT_SECRET=your-client-secret \
  friendly-garbanzo
```

Set `DATABASE_URL` to a PostgreSQL server reachable from the container, and
provide the OIDC settings described below. Keep secrets out of source control.

## OpenID Connect login

The form requires an OpenID Connect login. Configure the application with an
issuer that supports OIDC discovery, and register this callback URL with the
identity provider:

```text
http://127.0.0.1:5000/auth/callback
```

Set these environment variables before starting the app:

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export OIDC_ISSUER="https://identity-provider.example"
export OIDC_CLIENT_ID="your-client-id"
export OIDC_CLIENT_SECRET="your-client-secret"
```

For local HTTP development, also set
`SESSION_COOKIE_SECURE=false`. In production, serve the app over HTTPS and
leave secure session cookies enabled. Keep the client secret and session key
out of source control. Configure the identity provider's allowed callback URL
to match the public app URL, including `/auth/callback`.
