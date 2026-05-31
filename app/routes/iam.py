from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

iam_bp = Blueprint("iam", __name__)

@iam_bp.route("/iam")
@login_required
def index():
    return render_template("oauth2-oidc-keycloak.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))