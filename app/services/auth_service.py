"""
app/services/auth_service.py

The OAuth2 state parameter carries the nonce directly — Keycloak echoes it
back verbatim on the callback. No session cookie, no process-memory dict
needs to survive the redirect. The verifier is stored in _pkce_store keyed
by nonce, looked up on callback using the echoed state value.
"""
import base64
import hashlib
import secrets
import logging
from functools import wraps
from flask import current_app, redirect, request, session, url_for

logger = logging.getLogger(__name__)

# nonce -> {"verifier": str}
# The state IS the nonce — Keycloak echoes state back, we look up the verifier.
_pkce_store: dict = {}


def _generate_pkce_pair():
    verifier  = secrets.token_urlsafe(64)
    digest    = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def _kc_url(path):
    base  = current_app.config["KC_BASE_URL"].rstrip("/")
    realm = current_app.config["KC_REALM"]
    return f"{base}/realms/{realm}/protocol/openid-connect{path}"


def build_login_url():
    verifier, challenge = _generate_pkce_pair()
    # The state IS the lookup key — Keycloak echoes it back on callback.
    # No session cookie needs to survive the redirect.
    state = secrets.token_urlsafe(16)
    _pkce_store[state] = {"verifier": verifier}

    redirect_uri = current_app.config["APP_BASE_URL"] + "/auth/callback"
    client_id    = current_app.config["KC_CLIENT_ID"]

    params = (
        f"?response_type=code"
        f"&client_id={client_id}"
        f"&redirect_uri={redirect_uri}"
        f"&scope=openid profile email"
        f"&state={state}"
        f"&code_challenge={challenge}"
        f"&code_challenge_method=S256"
    )
    return _kc_url("/auth") + params


def exchange_code_for_tokens(code, verifier):
    import requests as req
    redirect_uri = current_app.config["APP_BASE_URL"] + "/auth/callback"
    data = {
        "grant_type":    "authorization_code",
        "client_id":     current_app.config["KC_CLIENT_ID"],
        "code":          code,
        "redirect_uri":  redirect_uri,
        "code_verifier": verifier,
    }
    secret = current_app.config.get("KC_CLIENT_SECRET", "")
    if secret:
        data["client_secret"] = secret
    resp = req.post(_kc_url("/token"), data=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def decode_id_token_claims(id_token: str) -> dict:
    try:
        payload_b64 = id_token.split(".")[1]
        padding = 4 - len(payload_b64) % 4
        payload_b64 += "=" * (padding % 4)
        import json
        return json.loads(base64.urlsafe_b64decode(payload_b64))
    except Exception as exc:
        logger.warning("id_token decode failed: %s", exc)
        return {}


def get_user_roles(claims: dict) -> list:
    return claims.get("realm_access", {}).get("roles", [])


def build_logout_url():
    redirect_uri  = current_app.config["APP_BASE_URL"] + "/"
    id_token_hint = session.get("id_token", "")
    base = (
        _kc_url("/logout")
        + f"?post_logout_redirect_uri={redirect_uri}"
        + f"&client_id={current_app.config['KC_CLIENT_ID']}"
    )
    if id_token_hint:
        base += f"&id_token_hint={id_token_hint}"
    return base


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user"):
            session["next_url"] = request.url
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated(*args, **kwargs):
            user_roles = session.get("roles", [])
            if not any(r in user_roles for r in roles):
                from flask import render_template
                return render_template("403.html"), 403
            return f(*args, **kwargs)
        return decorated
    return decorator