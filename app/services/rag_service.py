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

logger = logging.getLogger("rag_explainer.rag")

_embedder      = None
_chroma_client = None


def _get_embedder(model_name: str):
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        logger.info("RAG | EMBEDDER LOAD | model=%s", model_name)
        t = time.perf_counter()
        _embedder = SentenceTransformer(model_name)
        logger.info("RAG | EMBEDDER READY | model=%s duration_ms=%d",
                    model_name, int((time.perf_counter() - t) * 1000))
    return _embedder


def _get_chroma(chroma_path: str):
    global _chroma_client
    if _chroma_client is None:
        import chromadb
        logger.info("RAG | CHROMA CONNECT | path=%s", chroma_path)
        _chroma_client = chromadb.PersistentClient(path=chroma_path)
        logger.info("RAG | CHROMA READY")
    return _chroma_client


# ── Document parsing ─────────────────────────────────────────────────────────

def parse_pdf(file_path: str) -> str:
    import PyPDF2
    logger.debug("RAG | PARSE PDF | path=%s", file_path)
    text_parts = []
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        page_count = len(reader.pages)
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            text_parts.append(text)
        logger.debug("RAG | PARSE PDF DONE | pages=%d chars=%d",
                     page_count, sum(len(t) for t in text_parts))
    return "\n".join(text_parts)


def parse_docx(file_path: str) -> str:
    from docx import Document
    logger.debug("RAG | PARSE DOCX | path=%s", file_path)
    doc = Document(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    logger.debug("RAG | PARSE DOCX DONE | paragraphs=%d", len(paragraphs))
    return "\n".join(paragraphs)


def parse_document(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    logger.info("RAG | PARSE START | file=%s ext=%s size_bytes=%d",
                Path(file_path).name, ext, Path(file_path).stat().st_size)
    t = time.perf_counter()
    if ext == ".pdf":
        text = parse_pdf(file_path)
    elif ext in (".docx", ".doc"):
        text = parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    logger.info("RAG | PARSE DONE | file=%s words=%d duration_ms=%d",
                Path(file_path).name, len(text.split()),
                int((time.perf_counter() - t) * 1000))
    return text


# ── Chunking ─────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list:
    logger.info("RAG | CHUNK START | words=%d chunk_size=%d overlap=%d",
                len(text.split()), chunk_size, overlap)
    t = time.perf_counter()

    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r'(?<=[.!?])\s+', text)
    logger.debug("RAG | CHUNK | sentences_detected=%d", len(sentences))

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

    result = [c for c in chunks if c.strip()]
    avg_words = int(sum(len(c.split()) for c in result) / len(result)) if result else 0
    logger.info("RAG | CHUNK DONE | chunks=%d avg_words_per_chunk=%d duration_ms=%d",
                len(result), avg_words, int((time.perf_counter() - t) * 1000))
    return result


# ── SSE pipeline ─────────────────────────────────────────────────────────────

def process_document_sse(file_path: str, original_filename: str,
                          chroma_path: str, embed_model: str,
                          chunk_size: int = 500, overlap: int = 80):
    def sse(event: str, data: str):
        safe = data.replace("\n", " ")
        return f"event: {event}\ndata: {safe}\n\n"

    t_pipeline = time.perf_counter()
    logger.info("RAG | PIPELINE START | file=%s embed_model=%s chunk_size=%d overlap=%d",
                original_filename, embed_model, chunk_size, overlap)

    try:
        # Step 1: Parse
        yield sse("progress", "📄 Step 1/5 — Parsing document…")
        raw_text   = parse_document(file_path)
        word_count = len(raw_text.split())
        yield sse("progress", f"✅ Parsed {word_count:,} words from «{original_filename}»")

        # Step 2: Chunk
        yield sse("progress", f"✂️  Step 2/5 — Chunking (size={chunk_size}, overlap={overlap})…")
        chunks = chunk_text(raw_text, chunk_size=chunk_size, overlap=overlap)
        yield sse("progress", f"✅ Created {len(chunks)} chunks")

        # Step 3: Load embedder
        yield sse("progress", f"🧠 Step 3/5 — Loading embedding model «{embed_model}»…")
        embedder = _get_embedder(embed_model)
        yield sse("progress", "✅ Embedding model ready")

        # Step 4: Embed
        yield sse("progress", f"⚙️  Step 4/5 — Generating embeddings for {len(chunks)} chunks…")
        logger.info("RAG | EMBED START | chunks=%d model=%s", len(chunks), embed_model)
        t_embed    = time.perf_counter()
        batch_size = 32
        embeddings = []
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i: i + batch_size]
            vecs  = embedder.encode(batch, show_progress_bar=False).tolist()
            embeddings.extend(vecs)
            pct = min(100, int((i + len(batch)) / len(chunks) * 100))
            logger.debug("RAG | EMBED PROGRESS | pct=%d batch=%d/%d",
                         pct, i + len(batch), len(chunks))
            yield sse("progress", f"   Embedding… {pct}% ({i + len(batch)}/{len(chunks)} chunks)")

        embed_ms = int((time.perf_counter() - t_embed) * 1000)
        dim = len(embeddings[0]) if embeddings else 0
        logger.info("RAG | EMBED DONE | vectors=%d dim=%d duration_ms=%d",
                    len(embeddings), dim, embed_ms)
        yield sse("progress", f"✅ All embeddings generated (dim={dim})")

        # Step 5: Store
        yield sse("progress", "🗄️  Step 5/5 — Storing in ChromaDB vector store…")
        client          = _get_chroma(chroma_path)
        collection_name = re.sub(r"[^a-zA-Z0-9_-]", "_", Path(original_filename).stem)[:60]

        logger.info("RAG | CHROMA STORE | collection=%s vectors=%d",
                    collection_name, len(chunks))
        t_store = time.perf_counter()

        try:
            client.delete_collection(collection_name)
            logger.debug("RAG | CHROMA | Dropped existing collection=%s", collection_name)
        except Exception:
            pass

        collection = client.create_collection(
            name=collection_name,
            metadata={"source": original_filename, "hnsw:space": "cosine"},
        )

        ids   = [str(uuid.uuid4()) for _ in chunks]
        metas = [{"source": original_filename, "chunk_index": i} for i in range(len(chunks))]
        collection.add(documents=chunks, embeddings=embeddings, ids=ids, metadatas=metas)

        store_ms    = int((time.perf_counter() - t_store) * 1000)
        pipeline_ms = int((time.perf_counter() - t_pipeline) * 1000)

        logger.info("RAG | CHROMA STORE DONE | collection=%s vectors=%d duration_ms=%d",
                    collection_name, len(chunks), store_ms)
        logger.info("RAG | PIPELINE COMPLETE | file=%s chunks=%d vectors=%d "
                    "total_ms=%d embed_ms=%d store_ms=%d",
                    original_filename, len(chunks), len(embeddings),
                    pipeline_ms, embed_ms, store_ms)

        yield sse("progress", f"✅ Stored {len(chunks)} vectors in collection «{collection_name}»")
        yield sse("done", f"🎉 Document «{original_filename}» fully processed and indexed! Collection: {collection_name}")

    except Exception as exc:
        logger.exception("RAG | PIPELINE ERROR | file=%s error=%s", original_filename, exc)
        yield sse("error", f"❌ Error: {exc}")


# ── Query / retrieve ─────────────────────────────────────────────────────────

def list_collections(chroma_path: str) -> list:
    try:
        client = _get_chroma(chroma_path)
        cols   = client.list_collections()
        logger.debug("RAG | LIST COLLECTIONS | count=%d", len(cols))
        return cols
    except Exception as exc:
        logger.error("RAG | LIST COLLECTIONS ERROR | %s", exc)
        return []


def retrieve_context(query: str, chroma_path: str, embed_model: str,
                     collection_name: str = None, top_k: int = 5) -> list:
    logger.info("RAG | RETRIEVE START | query=%r collection=%s top_k=%d",
                query[:80], collection_name or "ALL", top_k)
    t_total = time.perf_counter()

    client   = _get_chroma(chroma_path)
    embedder = _get_embedder(embed_model)

    t_embed = time.perf_counter()
    q_vec   = embedder.encode([query], show_progress_bar=False).tolist()
    logger.debug("RAG | QUERY EMBED | duration_ms=%d",
                 int((time.perf_counter() - t_embed) * 1000))

    col_names = [collection_name] if collection_name else client.list_collections()
    logger.debug("RAG | RETRIEVE | searching %d collection(s): %s", len(col_names), col_names)

    all_results = []
    for name in col_names:
        try:
            col   = client.get_collection(name)
            count = col.count()
            if count == 0:
                logger.debug("RAG | RETRIEVE | collection=%s is empty, skipping", name)
                continue
            t_search = time.perf_counter()
            res      = col.query(query_embeddings=q_vec, n_results=min(top_k, count))
            search_ms = int((time.perf_counter() - t_search) * 1000)
            docs  = res.get("documents", [[]])[0]
            dists = res.get("distances",  [[]])[0]
            logger.debug("RAG | RETRIEVE | collection=%s hits=%d top_dist=%.4f duration_ms=%d",
                         name, len(docs), dists[0] if dists else 0, search_ms)
            for doc, dist in zip(docs, dists):
                all_results.append((dist, doc))
        except Exception as e:
            logger.warning("RAG | RETRIEVE ERROR | collection=%s error=%s", name, e)

    all_results.sort(key=lambda x: x[0])
    final = [doc for _, doc in all_results[:top_k]]

    logger.info("RAG | RETRIEVE DONE | query=%r results=%d total_ms=%d",
                query[:80], len(final), int((time.perf_counter() - t_total) * 1000))
    return final