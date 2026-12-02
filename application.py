import os

from authlib.integrations.flask_client import OAuth
import psycopg
from psycopg.types.json import Jsonb
from flask import Flask, redirect, render_template, request, session, url_for


auth_enabled_setting = os.environ.get("AUTH_ENABLED", "true").strip().lower()
if auth_enabled_setting in {"1", "true", "yes", "on"}:
    auth_enabled = True
elif auth_enabled_setting in {"0", "false", "no", "off"}:
    auth_enabled = False
else:
    raise ValueError("AUTH_ENABLED must be a boolean value.")

application = Flask(__name__)
application.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY"),
    AUTH_ENABLED=auth_enabled,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "true").lower()
    in {"1", "true", "yes"},
)

oauth = OAuth(application)
oidc_issuer = os.environ.get("OIDC_ISSUER")
oidc_client_id = os.environ.get("OIDC_CLIENT_ID")
oidc_client_secret = os.environ.get("OIDC_CLIENT_SECRET")
if oidc_issuer and oidc_client_id and oidc_client_secret:
    oauth.register(
        name="oidc",
        client_id=oidc_client_id,
        client_secret=oidc_client_secret,
        server_metadata_url=f"{oidc_issuer.rstrip('/')}/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


def missing_auth_configuration():
    required_settings = {
        "SECRET_KEY": application.config["SECRET_KEY"],
        "OIDC_ISSUER": oidc_issuer,
        "OIDC_CLIENT_ID": oidc_client_id,
        "OIDC_CLIENT_SECRET": oidc_client_secret,
    }
    return [name for name, value in required_settings.items() if not value]


@application.before_request
def require_login():
    if not application.config["AUTH_ENABLED"]:
        return None
    if request.endpoint in {"login", "auth_callback", "static"}:
        return None
    missing_settings = missing_auth_configuration()
    if missing_settings:
        return f"Missing required authentication configuration: {', '.join(missing_settings)}", 503
    if not session.get("authenticated"):
        return redirect(url_for("login"))
    return None


@application.route("/login")
def login():
    if not application.config["AUTH_ENABLED"]:
        return redirect(url_for("home"))
    missing_settings = missing_auth_configuration()
    if missing_settings:
        return f"Missing required authentication configuration: {', '.join(missing_settings)}", 503
    return oauth.oidc.authorize_redirect(url_for("auth_callback", _external=True))


@application.route("/auth/callback")
def auth_callback():
    if not application.config["AUTH_ENABLED"]:
        return redirect(url_for("home"))
    missing_settings = missing_auth_configuration()
    if missing_settings:
        return f"Missing required authentication configuration: {', '.join(missing_settings)}", 503
    token = oauth.oidc.authorize_access_token()
    userinfo = token.get("userinfo")
    if not userinfo or not userinfo.get("sub"):
        raise RuntimeError("The OIDC provider did not return a valid user identity.")
    session.clear()
    session["authenticated"] = True
    return redirect(url_for("home"))


@application.route("/logout")
def logout():
    if application.config["AUTH_ENABLED"]:
        session.clear()
    return render_template("logged_out.html")


def save_submission(form_data):
    database_url = os.environ["DATABASE_URL"]
    with psycopg.connect(database_url) as connection:
        connection.execute(
            "INSERT INTO form_submissions (form_data) VALUES (%s)",
            (Jsonb(form_data),),
        )


@application.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        if request.files:
            return render_template("form.html", error="File uploads are not supported."), 400
        save_submission(request.form.to_dict(flat=False))
        return render_template("form.html", submitted=True)
    return render_template("form.html")


if __name__ == "__main__":
    application.run(host="0.0.0.0", debug=True)
