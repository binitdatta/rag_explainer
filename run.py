import os
import secrets
from flask import Flask, session
from dotenv import load_dotenv

load_dotenv()


def create_app():
    app = Flask(__name__, template_folder="app/templates", static_folder="app/static")

    app.config["SECRET_KEY"]           = os.getenv("SECRET_KEY", "rag-explainer-dev-secret-key-fixed")
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SECURE"]   = False

    app.config["KC_BASE_URL"]      = os.getenv("KC_BASE_URL",      "http://localhost:8080")
    app.config["KC_REALM"]         = os.getenv("KC_REALM",         "rag-explainer")
    app.config["KC_CLIENT_ID"]     = os.getenv("KC_CLIENT_ID",     "rag-explainer-app")
    app.config["KC_CLIENT_SECRET"] = os.getenv("KC_CLIENT_SECRET", "")
    app.config["APP_BASE_URL"]     = os.getenv("APP_BASE_URL",     "http://localhost:5000")

    app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
    app.config["CHROMA_PATH"]   = os.path.join(os.path.dirname(__file__), "vectorstore")
    app.config["CHUNK_SIZE"]    = int(os.getenv("CHUNK_SIZE", 500))
    app.config["CHUNK_OVERLAP"] = int(os.getenv("CHUNK_OVERLAP", 80))
    app.config["EMBED_MODEL"]   = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["CHROMA_PATH"],   exist_ok=True)

    from app.routes.auth  import auth_bp
    from app.routes.home  import home_bp
    from app.routes.admin import admin_bp
    from app.routes.chat  import chat_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(chat_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=6065, debug=True, use_reloader=False)