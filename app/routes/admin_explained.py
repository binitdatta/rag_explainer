from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

admin_explained_bp = Blueprint("admin_explained", __name__)

@admin_explained_bp.route("/admin-explained")
@login_required
def index():
    return render_template("admin_explained.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))