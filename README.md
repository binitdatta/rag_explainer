# RAG Explainer POC

A production-quality **Retrieval-Augmented Generation (RAG)** educational platform built on:

| Layer | Tech |
|---|---|
| Web Framework | Flask 3.1 / Python 3.12 |
| Auth | Keycloak 26 · OIDC / PKCE · RBAC |
| Parsing | PyPDF2 · python-docx |
| Embeddings | `sentence-transformers` (all-MiniLM-L6-v2, 384d) |
| Vector Store | ChromaDB (local persistent) |
| LLM | Anthropic Claude (Sonnet) |
| Streaming | Server-Sent Events (SSE) |
| UI | Bootstrap 5 light-blue theme |

---

## Project Structure

```
rag_explainer/
├── run.py                        # Entry point
├── .env.example                  # Copy → .env and fill in
├── requirements.txt
├── keycloak/
│   └── rag-explainer-realm.json  # Import into Keycloak
├── uploads/                      # Uploaded documents (gitignore)
├── vectorstore/                  # ChromaDB persistence (gitignore)
└── app/
    ├── routes/
    │   ├── auth.py               # OIDC/PKCE login · callback · logout
    │   ├── home.py               # Home (RAG explainer page)
    │   ├── admin.py              # Document upload + SSE pipeline
    │   └── chat.py               # RAG chat + Anthropic LLM
    ├── services/
    │   ├── auth_service.py       # PKCE helpers · decorators
    │   └── rag_service.py        # Parse → Chunk → Embed → Store
    └── templates/
        ├── base.html
        ├── home.html
        ├── admin.html
        ├── chat.html
        ├── error.html
        └── 403.html
```

---

## Quick Start

### 1. Python environment

```bash
cd rag_explainer
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration

```bash
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY at minimum
```

### 3. Start Keycloak 26

```bash
# Download Keycloak 26 from https://www.keycloak.org/downloads
# Start in dev mode
./bin/kc.sh start-dev --http-port=8080
```

### 4. Import the realm

**Option A — Admin UI:**
1. Open http://localhost:8080
2. Create admin account on first run
3. Realm → Create realm → Import file: `keycloak/rag-explainer-realm.json`

**Option B — CLI:**
```bash
./bin/kc.sh import --file /path/to/rag_explainer/keycloak/rag-explainer-realm.json
```

This creates:
- Realm: `rag-explainer`
- Client: `rag-explainer-app` (public PKCE client)
- Role: `rag-admin` — full access (admin page + chat)
- Role: `rag-user`  — chat only
- User: `admin.rag` / `admin123` → roles: rag-admin, rag-user
- User: `user.rag`  / `user123`  → roles: rag-user

### 5. Run the app

```bash
python run.py
```

Open http://localhost:5000

---

## RBAC Matrix

| Page | rag-admin | rag-user |
|------|-----------|----------|
| Home (RAG explanation) | ✅ | ✅ |
| Document Admin (upload) | ✅ | ❌ 403 |
| RAG Chat | ✅ | ✅ |

---

## RAG Pipeline Steps

When an admin uploads a document, the following pipeline runs and streams progress via **SSE**:

```
1. Parse     — PyPDF2 (PDF) or python-docx (DOCX) → raw text
2. Chunk     — sliding window (500 words, 80-word overlap)
3. Embed     — sentence-transformers all-MiniLM-L6-v2 → 384-dim vectors
4. Store     — ChromaDB persistent client (cosine similarity)
```

At query time:
```
1. Embed query  — same model, same vector space
2. ANN search   — ChromaDB cosine top-5
3. Build prompt — system + context chunks + user question
4. LLM call     — Anthropic Claude Sonnet (streaming)
5. Stream answer — SSE to browser
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | random | Flask session signing key |
| `KC_BASE_URL` | `http://localhost:8080` | Keycloak base URL |
| `KC_REALM` | `rag-explainer` | Realm name |
| `KC_CLIENT_ID` | `rag-explainer-app` | OIDC client ID |
| `KC_CLIENT_SECRET` | `""` | Leave blank for public client |
| `APP_BASE_URL` | `http://localhost:5000` | Redirect URI base |
| `CHUNK_SIZE` | `500` | Words per chunk |
| `CHUNK_OVERLAP` | `80` | Overlap words |
| `EMBED_MODEL` | `all-MiniLM-L6-v2` | HuggingFace embedding model |
| `ANTHROPIC_API_KEY` | — | **Required** for LLM answers |

---

## Extending

- **Swap embedding model**: Change `EMBED_MODEL` in `.env` — any `sentence-transformers` model works
- **Add collections**: Re-upload a different document; each gets its own ChromaDB collection
- **Production**: Add `gunicorn` with `--worker-class gthread --workers 2`, HTTPS via nginx
- **Persistent Keycloak**: Switch from `start-dev` to `start` with a real DB

``` 
# Deactivate first
deactivate

# Nuke the broken venv
rm -rf .venv

# Check what Python 3.12 you have available
python3.12 --version        # try this first
# or
/usr/local/bin/python3.12 --version
# or (if installed via pyenv)
pyenv which python3.12

python3.12 -m venv .venv --copies
source .venv/bin/activate
which python   # should show .venv/bin/python — NOT /opt/homebrew/...
pip install -r requirements.txt
pip install --upgrade pip
```

The pipeline ran perfectly. All 5 steps completed, 3 chunks indexed into `rag_sample_document` collection.

The `Failed to send telemetry event` messages are harmless — just ChromaDB trying to phone home and failing, no impact on functionality.

---

Here are targeted questions to test each part of the document:

**Factual retrieval:**
- What is Retrieval-Augmented Generation?
- What embedding model is recommended for development?
- What is the recommended chunk size and overlap?

**Table/comparison:**
- How does RAG compare to fine-tuning in terms of cost?
- What is the time to production advantage of RAG over fine-tuning?

**Risk section:**
- What are the security risks of RAG deployments?
- What is embedding inversion and why is it a concern?
- What is context window poisoning?

**Pipeline specifics:**
- Describe the ingestion pipeline steps.
- What happens at query time in a RAG system?

**Business case:**
- What reduction in hallucination rate does RAG achieve?
- What are the three primary value drivers for enterprise RAG?

**Synthesis/reasoning:**
- Why should organizations invest in chunking strategy before optimizing the LLM?
- What is the open-book exam analogy for RAG?

Start with the last one — it's the most interesting test because the answer is a direct quote from the conclusions section and will show clean end-to-end retrieval plus generation working together.