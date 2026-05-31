"""
app/routes/auth.py
Keycloak 26 OIDC/PKCE — login, callback, logout.
"""
import logging
import time
from flask import Blueprint, redirect, render_template, request, session, url_for
from app.services.auth_service import (
    build_login_url, build_logout_url,
    decode_id_token_claims, exchange_code_for_tokens,
    get_user_roles, _pkce_store,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
logger  = logging.getLogger("rag_explainer.auth")


@auth_bp.route("/login")
def login():
    logger.info("AUTH | LOGIN INITIATED | ip=%s", request.remote_addr)
    url = build_login_url()
    logger.debug("AUTH | Redirecting to Keycloak authorisation endpoint")
    return redirect(url)


@auth_bp.route("/callback")
def callback():
    t_start = time.perf_counter()

    error = request.args.get("error")
    if error:
        logger.error("AUTH | KEYCLOAK ERROR | error=%s description=%s",
                     error, request.args.get("error_description", ""))
        return render_template("error.html",
                               message=request.args.get("error_description", error)), 400

    state      = request.args.get("state", "")
    pkce_entry = _pkce_store.pop(state, None)

    if not pkce_entry:
        logger.warning("AUTH | PKCE MISS | state=%r store_size=%d ip=%s",
                       state, len(_pkce_store), request.remote_addr)
        return render_template("error.html",
                               message="Session expired or invalid state — please log in again."), 400

    code = request.args.get("code")
    if not code:
        logger.warning("AUTH | MISSING CODE | ip=%s", request.remote_addr)
        return render_template("error.html", message="Missing authorization code"), 400

    # ── Token exchange ───────────────────────────────────────────────────
    logger.info("AUTH | TOKEN EXCHANGE | Calling Keycloak token endpoint")
    try:
        t_kc = time.perf_counter()
        tokens = exchange_code_for_tokens(code, pkce_entry["verifier"])
        kc_ms  = int((time.perf_counter() - t_kc) * 1000)
        logger.info("AUTH | TOKEN EXCHANGE OK | duration_ms=%d token_types=%s",
                    kc_ms, list(tokens.keys()))
    except Exception as exc:
        logger.exception("AUTH | TOKEN EXCHANGE FAILED | error=%s", exc)
        return render_template("error.html", message=f"Token exchange failed: {exc}"), 500

    # ── Decode claims ────────────────────────────────────────────────────
    id_token = tokens.get("id_token", "")
    claims   = decode_id_token_claims(id_token)
    roles    = get_user_roles(claims)
    username = claims.get("preferred_username", "unknown")
    email    = claims.get("email", "")

    logger.info("AUTH | LOGIN SUCCESS | user=%s email=%s roles=%s duration_ms=%d",
                username, email, roles, int((time.perf_counter() - t_start) * 1000))
    logger.debug("AUTH | TOKEN CLAIMS | sub=%s iss=%s exp=%s",
                 claims.get("sub", ""), claims.get("iss", ""), claims.get("exp", ""))

    session["user"] = {
        "sub":      claims.get("sub", ""),
        "username": username,
        "email":    email,
        "name":     claims.get("name", username),
    }
    session["roles"]        = roles
    session["access_token"] = tokens.get("access_token", "")
    session["id_token"]     = id_token

    next_url = session.pop("next_url", None)
    return redirect(next_url or url_for("home.index"))


@auth_bp.route("/logout")
def logout():
    user = session.get("user", {})
    logger.info("AUTH | LOGOUT | user=%s", user.get("username", "unknown"))
    logout_url = build_logout_url()
    session.clear()
    logger.debug("AUTH | Session cleared, redirecting to Keycloak logout")
    return redirect(logout_url)