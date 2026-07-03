from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

chat_explained_bp = Blueprint("chat_explained", __name__)

@chat_explained_bp.route("/chat-explained")
@login_required
def index():
    return render_template("chat_explained.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))