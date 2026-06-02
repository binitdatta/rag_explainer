from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

faq_bp = Blueprint("faq", __name__)

@faq_bp.route("/faq")
@login_required
def index():
    return render_template("faq.html",
                           user=session.get("user"),
                           roles=session.get("roles", []))