"""
app/routes/chat.py
RAG chat endpoint — retrieve context, call Anthropic, stream SSE response.
rag-admin  → full access (all collections)
rag-user   → read-only chat (all collections)
"""
import json
import logging
import os
from flask import (
    Blueprint, current_app, render_template, request,
    Response, session, stream_with_context,
)
from app.services.auth_service import login_required
from app.services.rag_service import list_collections, retrieve_context

chat_bp = Blueprint("chat", __name__, url_prefix="/chat")
logger  = logging.getLogger(__name__)


@chat_bp.route("/")
@login_required
def index():
    collections = list_collections(current_app.config["CHROMA_PATH"])
    roles = session.get("roles", [])
    return render_template("chat.html",
                           user=session.get("user"),
                           roles=roles,
                           collections=collections,
                           is_admin="rag-admin" in roles)


@chat_bp.route("/query", methods=["POST"])
@login_required
def query():
    """
    POST JSON: { "question": "...", "collection": "..." (optional) }
    Returns SSE stream.
    """
    body       = request.get_json(force=True, silent=True) or {}
    question   = (body.get("question") or "").strip()
    collection = body.get("collection") or None

    if not question:
        def _err():
            yield "event: error\ndata: Empty question\n\n"
        return Response(stream_with_context(_err()), mimetype="text/event-stream")

    chroma_path = current_app.config["CHROMA_PATH"]
    embed_model = current_app.config["EMBED_MODEL"]

    def generate():
        try:
            # ── Retrieve ────────────────────────────────────────────────────
            yield "event: status\ndata: 🔍 Retrieving relevant context…\n\n"
            chunks = retrieve_context(
                query=question,
                chroma_path=chroma_path,
                embed_model=embed_model,
                collection_name=collection,
                top_k=5,
            )

            if not chunks:
                yield "event: status\ndata: ⚠️  No indexed documents found. Upload documents first.\n\n"
                yield "event: done\ndata: \n\n"
                return

            context = "\n\n---\n\n".join(chunks)
            yield f"event: status\ndata: 📚 Found {len(chunks)} relevant passages. Generating answer…\n\n"

            # ── Build prompt ─────────────────────────────────────────────────
            system_prompt = (
                "You are a knowledgeable assistant that answers questions using ONLY the "
                "provided context documents. If the answer is not in the context, say so clearly. "
                "Be concise, factual, and cite which part of the context supports your answer."
            )
            user_message = (
                f"Context documents:\n\n{context}\n\n"
                f"---\n\nQuestion: {question}\n\nAnswer:"
            )

            # ── Call Anthropic ───────────────────────────────────────────────
            api_key = os.getenv("ANTHROPIC_API_KEY", "")
            if not api_key:
                yield "event: answer\ndata: ⚠️  ANTHROPIC_API_KEY not set. Set it in .env to enable LLM answers.\n\n"
                yield "event: context\ndata: " + json.dumps(chunks) + "\n\n"
                yield "event: done\ndata: \n\n"
                return

            import anthropic
            client = anthropic.Anthropic(api_key=api_key)

            full_answer = ""
            with client.messages.stream(
                model="claude-sonnet-4-5",
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            ) as stream:
                for text in stream.text_stream:
                    full_answer += text
                    safe = text.replace("\n", "\\n")
                    yield f"event: answer\ndata: {safe}\n\n"

            yield "event: context\ndata: " + json.dumps(chunks) + "\n\n"
            yield "event: done\ndata: \n\n"

        except Exception as exc:
            logger.exception("Chat query error")
            yield f"event: error\ndata: ❌ {exc}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
