"""
app/routes/chat.py
RAG chat endpoint — retrieve context, call Anthropic, stream SSE response.
"""
import json
import logging
import os
import time
from flask import (
    Blueprint, current_app, render_template, request,
    Response, session, stream_with_context,
)
from app.services.auth_service import login_required
from app.services.rag_service import list_collections, retrieve_context

chat_bp = Blueprint("chat", __name__, url_prefix="/chat")
logger  = logging.getLogger("rag_explainer.chat")


@chat_bp.route("/")
@login_required
def index():
    collections = list_collections(current_app.config["CHROMA_PATH"])
    roles = session.get("roles", [])
    logger.debug("CHAT | PAGE LOAD | user=%s collections=%s",
                 session.get("user", {}).get("username"), collections)
    return render_template("chat.html",
                           user=session.get("user"),
                           roles=roles,
                           collections=collections,
                           is_admin="rag-admin" in roles)


@chat_bp.route("/query", methods=["POST"])
@login_required
def query():
    body       = request.get_json(force=True, silent=True) or {}
    question   = (body.get("question") or "").strip()
    collection = body.get("collection") or None
    user       = session.get("user", {}).get("username", "unknown")

    if not question:
        logger.warning("CHAT | EMPTY QUESTION | user=%s", user)
        def _err():
            yield "event: error\ndata: Empty question\n\n"
        return Response(stream_with_context(_err()), mimetype="text/event-stream")

    logger.info("CHAT | QUERY START | user=%s question=%r collection=%s",
                user, question[:100], collection or "ALL")

    chroma_path = current_app.config["CHROMA_PATH"]
    embed_model = current_app.config["EMBED_MODEL"]

    def generate():
        t_total = time.perf_counter()
        try:
            # ── Retrieve ─────────────────────────────────────────────────
            yield "event: status\ndata: 🔍 Retrieving relevant context…\n\n"
            t_retrieve = time.perf_counter()
            chunks = retrieve_context(
                query=question,
                chroma_path=chroma_path,
                embed_model=embed_model,
                collection_name=collection,
                top_k=5,
            )
            retrieve_ms = int((time.perf_counter() - t_retrieve) * 1000)

            if not chunks:
                logger.warning("CHAT | NO CONTEXT | user=%s question=%r", user, question[:100])
                yield "event: status\ndata: ⚠️  No indexed documents found. Upload documents first.\n\n"
                yield "event: done\ndata: \n\n"
                return

            context_chars = sum(len(c) for c in chunks)
            logger.info("CHAT | CONTEXT RETRIEVED | user=%s chunks=%d "
                        "total_chars=%d retrieve_ms=%d",
                        user, len(chunks), context_chars, retrieve_ms)

            yield f"event: status\ndata: 📚 Found {len(chunks)} relevant passages. Generating answer…\n\n"

            # ── Build prompt ──────────────────────────────────────────────
            context = "\n\n---\n\n".join(chunks)
            system_prompt = (
                "You are a knowledgeable assistant that answers questions using ONLY the "
                "provided context documents. If the answer is not in the context, say so clearly. "
                "Be concise, factual, and cite which part of the context supports your answer."
            )
            user_message = (
                f"Context documents:\n\n{context}\n\n"
                f"---\n\nQuestion: {question}\n\nAnswer:"
            )

            prompt_chars = len(system_prompt) + len(user_message)
            logger.debug("CHAT | PROMPT BUILT | user=%s prompt_chars=%d "
                         "context_chunks=%d", user, prompt_chars, len(chunks))

            # ── Call Anthropic ────────────────────────────────────────────
            api_key = os.getenv("ANTHROPIC_API_KEY", "")
            if not api_key:
                logger.warning("CHAT | NO API KEY | ANTHROPIC_API_KEY not set")
                yield "event: answer\ndata: ⚠️  ANTHROPIC_API_KEY not set.\n\n"
                yield "event: context\ndata: " + json.dumps(chunks) + "\n\n"
                yield "event: done\ndata: \n\n"
                return

            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            model  = "claude-sonnet-4-5"

            logger.info("CHAT | LLM CALL START | user=%s model=%s max_tokens=1024 "
                        "question=%r", user, model, question[:100])
            t_llm        = time.perf_counter()
            full_answer  = ""
            char_count   = 0

            with client.messages.stream(
                model=model,
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            ) as stream:
                for text in stream.text_stream:
                    full_answer += text
                    char_count  += len(text)
                    safe = text.replace("\n", "\\n")
                    yield f"event: answer\ndata: {safe}\n\n"

            llm_ms    = int((time.perf_counter() - t_llm) * 1000)
            total_ms  = int((time.perf_counter() - t_total) * 1000)
            word_count = len(full_answer.split())

            logger.info("CHAT | LLM CALL DONE | user=%s model=%s "
                        "answer_words=%d answer_chars=%d llm_ms=%d total_ms=%d",
                        user, model, word_count, char_count, llm_ms, total_ms)
            logger.debug("CHAT | LLM ANSWER PREVIEW | user=%s answer_start=%r",
                         user, full_answer[:120])

            yield "event: context\ndata: " + json.dumps(chunks) + "\n\n"
            yield "event: done\ndata: \n\n"

        except Exception as exc:
            logger.exception("CHAT | QUERY ERROR | user=%s question=%r error=%s",
                             user, question[:100], exc)
            yield f"event: error\ndata: ❌ {exc}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )