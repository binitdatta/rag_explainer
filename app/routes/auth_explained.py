from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

auth_explained_bp = Blueprint("auth_explained", __name__)

@auth_explained_bp.route("/auth-explained")
@login_required
def index():
    return render_template("auth_service_explained.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))