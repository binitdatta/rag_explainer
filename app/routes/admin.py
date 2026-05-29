"""
app/routes/admin.py
Admin page: document upload + SSE-streamed RAG processing
Requires Keycloak realm role 'rag-admin'
"""
import logging
import os
from pathlib import Path
from flask import (
    Blueprint, current_app, render_template, request,
    Response, session, stream_with_context, jsonify,
)
from werkzeug.utils import secure_filename
from app.services.auth_service import role_required, login_required
from app.services.rag_service import process_document_sse, list_collections

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
logger   = logging.getLogger(__name__)

ALLOWED_EXT = {".pdf", ".docx", ".doc"}


def _allowed(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXT


@admin_bp.route("/")
@role_required("rag-admin")
def index():
    collections = list_collections(current_app.config["CHROMA_PATH"])
    return render_template("admin.html",
                           user=session.get("user"),
                           roles=session.get("roles", []),
                           collections=collections)


@admin_bp.route("/upload", methods=["POST"])
@role_required("rag-admin")
def upload():
    if "document" not in request.files:
        return jsonify({"error": "No file part"}), 400
    f = request.files["document"]
    if not f.filename or not _allowed(f.filename):
        return jsonify({"error": "Invalid or unsupported file type (PDF / DOCX only)"}), 400

    filename = secure_filename(f.filename)
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    f.save(save_path)
    logger.info("Uploaded: %s (%d bytes)", filename, os.path.getsize(save_path))
    return jsonify({"ok": True, "filename": filename})


@admin_bp.route("/process")
@role_required("rag-admin")
def process_stream():
    """SSE endpoint — streams RAG pipeline progress for the last uploaded file."""
    filename = request.args.get("filename", "")
    if not filename:
        return Response("data: missing filename\n\n", mimetype="text/event-stream")

    file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], secure_filename(filename))
    if not os.path.exists(file_path):
        return Response("data: file not found\n\n", mimetype="text/event-stream")

    chroma_path = current_app.config["CHROMA_PATH"]
    embed_model = current_app.config["EMBED_MODEL"]
    chunk_size  = current_app.config["CHUNK_SIZE"]
    overlap     = current_app.config["CHUNK_OVERLAP"]

    gen = process_document_sse(
        file_path=file_path,
        original_filename=filename,
        chroma_path=chroma_path,
        embed_model=embed_model,
        chunk_size=chunk_size,
        overlap=overlap,
    )
    return Response(stream_with_context(gen), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@admin_bp.route("/collections")
@login_required
def collections():
    cols = list_collections(current_app.config["CHROMA_PATH"])
    return jsonify({"collections": cols})
