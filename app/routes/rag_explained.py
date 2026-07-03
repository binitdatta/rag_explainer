from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

rag_explained_bp = Blueprint("rag_explained", __name__)

@rag_explained_bp.route("/rag-explained")
@login_required
def index():
    return render_template("rag_service_explained.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))