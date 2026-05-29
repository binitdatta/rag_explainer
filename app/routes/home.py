"""app/routes/home.py"""
import logging
from flask import Blueprint, render_template, session
from app.services.auth_service import login_required

logger = logging.getLogger(__name__)

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
@login_required
def index():
    roles = session.get("roles", [])
    logger.warning("HOME roles=%r  user=%r", roles, session.get("user", {}).get("username"))
    return render_template("home.html",
                           user=session.get("user"),
                           roles=roles)