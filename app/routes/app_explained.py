from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

app_explained_bp = Blueprint("app_explained", __name__)

@app_explained_bp.route("/app-explained")
@login_required
def index():
    return render_template("app-explained.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))