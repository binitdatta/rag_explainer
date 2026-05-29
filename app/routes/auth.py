"""
app/routes/auth.py
Keycloak 26 OIDC/PKCE — login, callback, logout.

state parameter = nonce = _pkce_store lookup key.
Keycloak echoes state back on callback — no session cookie required.
"""
import logging
from flask import Blueprint, redirect, render_template, request, session, url_for
from app.services.auth_service import (
    build_login_url, build_logout_url,
    decode_id_token_claims, exchange_code_for_tokens,
    get_user_roles, _pkce_store,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
logger  = logging.getLogger(__name__)


@auth_bp.route("/login")
def login():
    return redirect(build_login_url())


@auth_bp.route("/callback")
def callback():
    error = request.args.get("error")
    if error:
        return render_template("error.html",
                               message=request.args.get("error_description", error)), 400

    # state IS the nonce — Keycloak echoes it back verbatim
    state      = request.args.get("state", "")
    pkce_entry = _pkce_store.pop(state, None)

    if not pkce_entry:
        logger.warning("No pkce_entry for state=%r — store has %d keys",
                       state, len(_pkce_store))
        return render_template("error.html",
                               message="Session expired or invalid state — please log in again."), 400

    code = request.args.get("code")
    if not code:
        return render_template("error.html", message="Missing authorization code"), 400

    try:
        tokens = exchange_code_for_tokens(code, pkce_entry["verifier"])
    except Exception as exc:
        logger.exception("Token exchange failed")
        return render_template("error.html", message=f"Token exchange failed: {exc}"), 500

    id_token = tokens.get("id_token", "")
    claims   = decode_id_token_claims(id_token)
    roles    = get_user_roles(claims)
    logger.info("DEBUG claims keys: %s", list(claims.keys()))
    logger.info("DEBUG realm_access: %s", claims.get("realm_access"))
    logger.info("DEBUG roles extracted: %s", roles)

    session["user"] = {
        "sub":      claims.get("sub", ""),
        "username": claims.get("preferred_username", "unknown"),
        "email":    claims.get("email", ""),
        "name":     claims.get("name", claims.get("preferred_username", "User")),
    }
    session["roles"]        = roles
    session["access_token"] = tokens.get("access_token", "")
    session["id_token"]     = id_token

    logger.info("Login OK — user=%s roles=%s", session["user"]["username"], roles)

    next_url = session.pop("next_url", None)
    return redirect(next_url or url_for("home.index"))


@auth_bp.route("/logout")
def logout():
    logout_url = build_logout_url()
    session.clear()
    return redirect(logout_url)