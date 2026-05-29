"""
app/services/rag_service.py
RAG pipeline: parse → chunk → embed → store in ChromaDB
Yields Server-Sent Event (SSE) progress strings.
"""
import logging
import re
import time
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Lazy imports (heavy deps — only load when needed)
# ─────────────────────────────────────────────────────────────────────────────
_embedder      = None
_chroma_client = None


def _get_embedder(model_name: str):
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading embedding model: %s", model_name)
        _embedder = SentenceTransformer(model_name)
    return _embedder


def _get_chroma(chroma_path: str):
    global _chroma_client
    if _chroma_client is None:
        import chromadb
        _chroma_client = chromadb.PersistentClient(path=chroma_path)
    return _chroma_client


# ─────────────────────────────────────────────────────────────────────────────
# Document parsing
# ─────────────────────────────────────────────────────────────────────────────

def parse_pdf(file_path: str) -> str:
    import PyPDF2
    text_parts = []
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text = page.extract_text() or ""
            text_parts.append(text)
    return "\n".join(text_parts)


def parse_docx(file_path: str) -> str:
    from docx import Document
    doc = Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def parse_document(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return parse_pdf(file_path)
    elif ext in (".docx", ".doc"):
        return parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ─────────────────────────────────────────────────────────────────────────────
# Chunking
# ─────────────────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list:
    """
    Sentence-aware sliding window chunker.
    Splits on sentence boundaries, then groups into ~chunk_size word chunks
    with `overlap` word overlap between consecutive chunks.
    """
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r'(?<=[.!?])\s+', text)

    chunks    = []
    current   = []
    cur_words = 0

    for sentence in sentences:
        words = sentence.split()
        if cur_words + len(words) > chunk_size and current:
            chunks.append(" ".join(current))
            overlap_words = current[-overlap:] if overlap < len(current) else current[:]
            current   = overlap_words + words
            cur_words = len(current)
        else:
            current.extend(words)
            cur_words += len(words)

    if current:
        chunks.append(" ".join(current))

    return [c for c in chunks if c.strip()]


# ─────────────────────────────────────────────────────────────────────────────
# Main pipeline — SSE generator
# ─────────────────────────────────────────────────────────────────────────────

def process_document_sse(file_path: str, original_filename: str,
                          chroma_path: str, embed_model: str,
                          chunk_size: int = 500, overlap: int = 80):
    """
    Generator that yields SSE-formatted strings.
    Caller wraps in Flask Response(stream_with_context(...), mimetype='text/event-stream').
    """

    def sse(event: str, data: str):
        safe = data.replace("\n", " ")
        return f"event: {event}\ndata: {safe}\n\n"

    try:
        # ── Step 1: Parse ────────────────────────────────────────────────────
        yield sse("progress", "📄 Step 1/5 — Parsing document…")
        time.sleep(0.1)
        raw_text   = parse_document(file_path)
        word_count = len(raw_text.split())
        yield sse("progress", f"✅ Parsed {word_count:,} words from «{original_filename}»")

        # ── Step 2: Chunk ────────────────────────────────────────────────────
        yield sse("progress", f"✂️  Step 2/5 — Chunking (size={chunk_size}, overlap={overlap})…")
        time.sleep(0.1)
        chunks = chunk_text(raw_text, chunk_size=chunk_size, overlap=overlap)
        yield sse("progress", f"✅ Created {len(chunks)} chunks")

        # ── Step 3: Load embedder ────────────────────────────────────────────
        yield sse("progress", f"🧠 Step 3/5 — Loading embedding model «{embed_model}»…")
        embedder = _get_embedder(embed_model)
        yield sse("progress", "✅ Embedding model ready")

        # ── Step 4: Generate embeddings ──────────────────────────────────────
        yield sse("progress", f"⚙️  Step 4/5 — Generating embeddings for {len(chunks)} chunks…")
        batch_size = 32
        embeddings = []
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i: i + batch_size]
            vecs  = embedder.encode(batch, show_progress_bar=False).tolist()
            embeddings.extend(vecs)
            pct = min(100, int((i + len(batch)) / len(chunks) * 100))
            yield sse("progress", f"   Embedding… {pct}% ({i + len(batch)}/{len(chunks)} chunks)")

        yield sse("progress", f"✅ All embeddings generated (dim={len(embeddings[0])})")

        # ── Step 5: Store in ChromaDB ────────────────────────────────────────
        yield sse("progress", "🗄️  Step 5/5 — Storing in ChromaDB vector store…")
        client          = _get_chroma(chroma_path)
        collection_name = re.sub(r"[^a-zA-Z0-9_-]", "_", Path(original_filename).stem)[:60]

        # Drop and recreate so re-uploads are idempotent
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass
        collection = client.create_collection(
            name=collection_name,
            metadata={"source": original_filename, "hnsw:space": "cosine"},
        )

        ids   = [str(uuid.uuid4()) for _ in chunks]
        metas = [{"source": original_filename, "chunk_index": i} for i in range(len(chunks))]
        collection.add(documents=chunks, embeddings=embeddings, ids=ids, metadatas=metas)

        yield sse("progress", f"✅ Stored {len(chunks)} vectors in collection «{collection_name}»")
        yield sse("done", f"🎉 Document «{original_filename}» fully processed and indexed! Collection: {collection_name}")

    except Exception as exc:
        logger.exception("RAG pipeline error")
        yield sse("error", f"❌ Error: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# Query / retrieve  — ChromaDB v0.6+ compatible
# list_collections() now returns list[str] not list[Collection]
# ─────────────────────────────────────────────────────────────────────────────

def list_collections(chroma_path: str) -> list:
    try:
        client = _get_chroma(chroma_path)
        return client.list_collections()   # v0.6+: already a list of strings
    except Exception:
        return []


def retrieve_context(query: str, chroma_path: str, embed_model: str,
                     collection_name: str = None, top_k: int = 5) -> list:
    """Return top-k relevant chunks for the query."""
    client   = _get_chroma(chroma_path)
    embedder = _get_embedder(embed_model)
    q_vec    = embedder.encode([query], show_progress_bar=False).tolist()

    # v0.6+: list_collections() returns plain strings
    col_names = [collection_name] if collection_name else client.list_collections()

    all_results = []
    for name in col_names:
        try:
            col   = client.get_collection(name)
            count = col.count()
            if count == 0:
                continue
            res   = col.query(query_embeddings=q_vec, n_results=min(top_k, count))
            docs  = res.get("documents", [[]])[0]
            dists = res.get("distances",  [[]])[0]
            for doc, dist in zip(docs, dists):
                all_results.append((dist, doc))
        except Exception as e:
            logger.warning("Query error on collection %s: %s", name, e)

    all_results.sort(key=lambda x: x[0])
    return [doc for _, doc in all_results[:top_k]]