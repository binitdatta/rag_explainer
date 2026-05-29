# Setup

Please read / follow the SETUP_README.md to Install the required software. i.e. Python 3.12,

> This README assumes Python 3.12 is installed separately by following `SETUP_README.md`.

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

## What This Application Demonstrates

This project demonstrates a secured enterprise-style RAG application where:

1. Administrators log in using Keycloak.
2. Admin users upload PDF/DOCX documents.
3. The application parses the document text.
4. The document is chunked into smaller passages.
5. Each chunk is embedded using a sentence-transformers embedding model.
6. The embeddings are stored in a persistent local ChromaDB vector store.
7. Authenticated users ask questions about the uploaded documents.
8. The application retrieves relevant chunks and sends grounded context to Anthropic Claude.
9. Claude generates a natural-language answer based on the uploaded document content.

This is a strong POC for explaining how enterprise RAG works with authentication, role-based access control, document ingestion, vector search, and LLM-based answer generation.

---

## Project Structure

```text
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

# Full Local Setup Guide

## 1. Install Python 3.12

Follow the separate `SETUP_README.md` file for Python 3.12 installation.

This README intentionally keeps the Python installation instructions separate.

After installation, verify Python 3.12:

```bash
python3.12 --version
```

Expected example:

```text
Python 3.12.x
```

On Windows, you may need:

```powershell
py -3.12 --version
```

---

## 2. Clone the GitHub Repository

Open a terminal and run:

```bash
git clone https://github.com/binitdatta/rag_explainer
cd rag_explainer
```

Verify that the project files are present:

```bash
ls
```

You should see files such as:

```text
run.py
requirements.txt
.env.example
keycloak/
app/
```

---

## 3. Install PyCharm from JetBrains

Download and install PyCharm from JetBrains.

Recommended options:

- **PyCharm Community Edition** is enough for this Flask project.
- **PyCharm Professional Edition** also works and provides additional web development features.

After installation, open PyCharm.

---

## 4. Open the Cloned Project in PyCharm

1. Start PyCharm.
2. Click **Open**.
3. Select the cloned folder:

```text
rag_explainer
```

4. Click **Open**.
5. Wait for PyCharm to index the project.

---

## 5. Create a Python Virtual Environment `.venv`

You can create the virtual environment from PyCharm or from the terminal.

### Option A — Create `.venv` from Terminal

From inside the project folder:

```bash
python3.12 -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Upgrade `pip`:

```bash
python -m pip install --upgrade pip
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

### Option B — Create `.venv` from PyCharm

1. Go to **PyCharm → Settings** or **Preferences**.
2. Open **Project: rag_explainer → Python Interpreter**.
3. Click **Add Interpreter**.
4. Choose **Virtualenv Environment**.
5. Select Python 3.12 as the base interpreter.
6. Set the environment location to:

```text
<project-folder>/.venv
```

7. Apply the settings.
8. Open the PyCharm Terminal and run:

```bash
pip install -r requirements.txt
```

---

## 6. Create an Anthropic Account

Create an account with Anthropic so the application can call Claude for RAG answers.

After your account is created, sign in to the Anthropic Console.

---

## 7. Create an Anthropic API Key

Open the Anthropic API keys page:

```text
https://platform.claude.com/settings/workspaces/default/keys
```

Create a new API key.

Copy the API key immediately and store it safely.

Important:

- Do not commit the API key to GitHub.
- Do not paste the API key into screenshots, videos, or public documentation.
- Keep the key only in your local `.env` file.

---

## 8. Copy `.env.example` to `.env`

From the project root folder:

### macOS/Linux

```bash
cp .env.example .env
```

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### Windows Command Prompt

```cmd
copy .env.example .env
```

---

## 9. Update `ANTHROPIC_API_KEY` in `.env`

Open `.env` in PyCharm.

Set your Anthropic API key:

```env
ANTHROPIC_API_KEY=replace-with-your-real-anthropic-api-key
```

Example format:

```env
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Do not use the example value above. Use your own generated Anthropic key.

---

## 10. Generate a Unique Flask `SECRET_KEY`

The `SECRET_KEY` is used by Flask to sign sessions and protect authentication-related state.

Use a **32-byte / 256-bit** random value. This is more secure than a 32-bit value.

### macOS/Linux

```bash
python3.12 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Windows PowerShell

```powershell
py -3.12 -c "import secrets; print(secrets.token_urlsafe(32))"
```

This generates a value similar to:

```text
Avc1SlXl7jV4I7ZsM8YVKoZK2m0jZRxTqA4v3iP8rJQ
```

Do not use the sample value above. Generate your own.

---

## 11. Update `SECRET_KEY` in `.env`

Open `.env` and set:

```env
SECRET_KEY=replace-with-your-generated-secret
```

Example:

```env
SECRET_KEY=Avc1SlXl7jV4I7ZsM8YVKoZK2m0jZRxTqA4v3iP8rJQ
```

Do not regenerate this key every time the application starts. Keep the same value for your local environment, otherwise existing Flask sessions may become invalid.

---

## 12. Review the Main `.env` Values

Your `.env` should look similar to this:

```env
SECRET_KEY=replace-with-your-generated-secret

KC_BASE_URL=http://localhost:8080
KC_REALM=rag-explainer
KC_CLIENT_ID=rag-explainer-app
KC_CLIENT_SECRET=

APP_BASE_URL=http://localhost:5000

CHUNK_SIZE=500
CHUNK_OVERLAP=80
EMBED_MODEL=all-MiniLM-L6-v2

ANTHROPIC_API_KEY=replace-with-your-real-anthropic-api-key
```

Important:

- Keep `KC_CLIENT_SECRET` blank for this public PKCE client.
- Make sure `APP_BASE_URL` is `http://localhost:5000` unless you changed the Flask port.
- Make sure `.env` is not committed to GitHub.

---

# Keycloak 26.x Setup

## 13. Download Keycloak 26.x

Download Keycloak 26.x from the official Keycloak download site:

```text
https://www.keycloak.org/downloads
```

Choose the ZIP distribution for your operating system.

---

## 14. Extract the Keycloak ZIP File

Extract the ZIP file to a local folder.

Example folder names:

```text
keycloak-26.x.x
```

Recommended local development locations:

### macOS/Linux

```text
~/tools/keycloak-26.x.x
```

### Windows

```text
C:\tools\keycloak-26.x.x
```

---

## 15. Start Keycloak in Standalone Development Mode

Open a new terminal window.

Go to the extracted Keycloak folder.

### macOS/Linux

```bash
cd ~/tools/keycloak-26.x.x
export KC_BOOTSTRAP_ADMIN_USERNAME=admin
export KC_BOOTSTRAP_ADMIN_PASSWORD=admin
./bin/kc.sh start-dev --http-port=8080
```

### Windows PowerShell

```powershell
cd C:\tools\keycloak-26.x.x
$env:KC_BOOTSTRAP_ADMIN_USERNAME="admin"
$env:KC_BOOTSTRAP_ADMIN_PASSWORD="admin"
.\bin\kc.bat start-dev --http-port=8080
```

### Windows Command Prompt

```cmd
cd C:\tools\keycloak-26.x.x
set KC_BOOTSTRAP_ADMIN_USERNAME=admin
set KC_BOOTSTRAP_ADMIN_PASSWORD=admin
bin\kc.bat start-dev --http-port=8080
```

Keep this terminal running.

Keycloak should start at:

```text
http://localhost:8080
```

---

## 16. Log in to Keycloak as Admin

Open a browser:

```text
http://localhost:8080
```

Open the **Administration Console**.

Log in using:

```text
Username: admin
Password: admin
```

This admin account is only for local development. Do not use `admin/admin` for real environments.

---

## 17. Import the RAG Explainer Realm JSON File

The project includes a Keycloak realm export file:

```text
keycloak/rag-explainer-realm.json
```

To import it:

1. Log in to the Keycloak Admin Console.
2. Open the realm selector dropdown near the top-left.
3. Click **Create realm**.
4. Click **Browse** or **Import file**.
5. Select:

```text
<your-cloned-project>/keycloak/rag-explainer-realm.json
```

6. Click **Create**.

This creates:

| Item | Value |
|---|---|
| Realm | `rag-explainer` |
| Client | `rag-explainer-app` |
| Client Type | Public PKCE client |
| Admin Role | `rag-admin` |
| User Role | `rag-user` |
| Admin User | `admin.rag` |
| Normal User | `user.rag` |

Default imported users:

| User | Password | Role |
|---|---|---|
| `admin.rag` | `admin123` | `rag-admin`, `rag-user` |
| `user.rag` | `user123` | `rag-user` |

---

## 18. Verify Keycloak Client Settings

In Keycloak:

1. Select realm:

```text
rag-explainer
```

2. Go to **Clients**.
3. Open:

```text
rag-explainer-app
```

4. Verify the client is a public client using PKCE.
5. Verify the redirect URI matches your Flask app.

Expected local application base URL:

```text
http://localhost:5000
```

If login fails with a redirect URI error, verify that the Keycloak client allows the callback URL used by the Flask app.

Common local callback pattern:

```text
http://localhost:5000/auth/callback
```

Also verify web origins include the local app origin if required:

```text
http://localhost:5000
```

---

# Starting the RAG Explainer Application

## 19. Start the Flask Application

Open a separate terminal for the Flask app.

Go to the cloned project folder:

```bash
cd rag_explainer
```

Activate the virtual environment:

### macOS/Linux

```bash
source .venv/bin/activate
```

### Windows PowerShell

```powershell
.venv\Scripts\Activate.ps1
```

Run the Flask app:

```bash
python run.py
```

The app should start at:

```text
http://localhost:5000
```

---

## 20. Log in as Admin

Open the application:

```text
http://localhost:5000
```

Click **Login**.

Log in with the imported admin user:

```text
Username: admin.rag
Password: admin123
```

After login, you should be able to access:

- Home page
- Document Admin page
- RAG Chat page

---

## 21. Upload a PDF

As `admin.rag`:

1. Open the **Document Admin** page.
2. Select a PDF file.
3. Upload the file.
4. Watch the streaming progress.

The ingestion pipeline should run through these steps:

```text
1. Parse document
2. Chunk text
3. Generate embeddings
4. Store vectors in ChromaDB
5. Complete indexing
```

The uploaded file should be stored locally under:

```text
uploads/
```

The vector data should be stored locally under:

```text
vectorstore/
```

Both folders should remain out of Git.

---

## 22. Test the PDF Chat

After the PDF has been uploaded and indexed:

1. Open the **RAG Chat** page.
2. Ask a question about the uploaded PDF.
3. Confirm that the answer is based on the PDF content.

Good test questions include:

```text
What is this document about?
Summarize the key points in this document.
What are the main risks described in this document?
What are the recommended actions?
Explain the most important section in simple language.
```

For a RAG-specific sample document, useful test questions include:

```text
What is Retrieval-Augmented Generation?
What embedding model is recommended for development?
What is the recommended chunk size and overlap?
How does RAG compare to fine-tuning in terms of cost?
What happens at query time in a RAG system?
What is the open-book exam analogy for RAG?
```

---

# RBAC Matrix

| Page | `rag-admin` | `rag-user` |
|---|---:|---:|
| Home / RAG explanation | ✅ | ✅ |
| Document Admin / Upload | ✅ | ❌ 403 |
| RAG Chat | ✅ | ✅ |

Use `admin.rag` when you need to upload documents.

Use `user.rag` when you want to test a normal chat-only user.

---

# RAG Pipeline Steps

When an admin uploads a document, the following pipeline runs and streams progress through **Server-Sent Events (SSE)**:

```text
1. Parse     — PyPDF2 (PDF) or python-docx (DOCX) → raw text
2. Chunk     — sliding window using CHUNK_SIZE and CHUNK_OVERLAP
3. Embed     — sentence-transformers all-MiniLM-L6-v2 → 384-dimensional vectors
4. Store     — ChromaDB persistent client using cosine similarity
```

At query time:

```text
1. Embed query     — same embedding model, same vector space
2. Vector search   — ChromaDB cosine top-k search
3. Build prompt    — system instructions + retrieved chunks + user question
4. LLM call        — Anthropic Claude
5. Stream answer   — response streamed back to the browser
```

---

# Environment Variables

| Variable | Default / Example | Description |
|---|---|---|
| `SECRET_KEY` | Generated locally | Flask session signing key |
| `KC_BASE_URL` | `http://localhost:8080` | Keycloak base URL |
| `KC_REALM` | `rag-explainer` | Keycloak realm name |
| `KC_CLIENT_ID` | `rag-explainer-app` | OIDC client ID |
| `KC_CLIENT_SECRET` | blank | Leave blank for public PKCE client |
| `APP_BASE_URL` | `http://localhost:5000` | Flask app base URL |
| `CHUNK_SIZE` | `500` | Words per chunk |
| `CHUNK_OVERLAP` | `80` | Overlap words between chunks |
| `EMBED_MODEL` | `all-MiniLM-L6-v2` | HuggingFace sentence-transformers embedding model |
| `ANTHROPIC_API_KEY` | Required | Anthropic API key for Claude calls |

---

# Useful Commands

## Start Keycloak

```bash
cd ~/tools/keycloak-26.x.x
export KC_BOOTSTRAP_ADMIN_USERNAME=admin
export KC_BOOTSTRAP_ADMIN_PASSWORD=admin
./bin/kc.sh start-dev --http-port=8080
```

## Start Flask App

```bash
cd rag_explainer
source .venv/bin/activate
python run.py
```

## Recreate Broken Virtual Environment

Use this if your `.venv` becomes corrupted or points to the wrong Python installation.

```bash
deactivate 2>/dev/null || true
rm -rf .venv

python3.12 --version
python3.12 -m venv .venv --copies

source .venv/bin/activate
which python
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
deactivate
Remove-Item -Recurse -Force .venv

py -3.12 --version
py -3.12 -m venv .venv

.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

# Troubleshooting

## Problem: Flask app does not start

Check:

```bash
python --version
pip install -r requirements.txt
python run.py
```

Make sure the virtual environment is active.

---

## Problem: Login fails

Check:

1. Keycloak is running at:

```text
http://localhost:8080
```

2. `.env` has:

```env
KC_BASE_URL=http://localhost:8080
KC_REALM=rag-explainer
KC_CLIENT_ID=rag-explainer-app
APP_BASE_URL=http://localhost:5000
```

3. The `rag-explainer` realm was imported.
4. The `rag-explainer-app` client exists.
5. The redirect URI in Keycloak matches the Flask callback URL.

---

## Problem: Admin page gives 403

You are probably logged in as `user.rag`.

Log out and log in as:

```text
Username: admin.rag
Password: admin123
```

The admin page requires the `rag-admin` role.

---

## Problem: Anthropic call fails

Check:

1. `.env` contains a valid Anthropic API key.
2. The app was restarted after changing `.env`.
3. The key was copied correctly.
4. Your Anthropic account has available credits or billing enabled.

---

## Problem: ChromaDB telemetry warning appears

You may see messages similar to:

```text
Failed to send telemetry event
```

These messages are usually harmless for local development. They do not mean document upload, embedding, vector storage, or chat failed.

---

## Problem: PDF uploads but answers are weak

Try:

1. Ask more specific questions.
2. Upload a cleaner PDF with selectable text.
3. Avoid scanned/image-only PDFs unless OCR support has been added.
4. Use smaller, focused documents for testing.
5. Confirm the upload pipeline completed successfully.

---

# Security Notes

This project is for local learning and POC usage.

Do not commit these files or folders:

```text
.env
.venv/
uploads/
vectorstore/
__pycache__/
```

Recommended `.gitignore` entries:

```gitignore
.env
.venv/
uploads/
vectorstore/
__pycache__/
*.pyc
.DS_Store
```

Never publish:

- Anthropic API keys
- Keycloak admin passwords
- Real customer documents
- Sensitive PDFs
- Production secrets

---

# Extending the POC

Possible extensions:

- Add support for multiple document collections.
- Add metadata filters by document name, user, department, or tenant.
- Add a document deletion workflow that removes both uploaded files and vector entries.
- Add tenant-aware RBAC.
- Add audit logs for upload and chat events.
- Add Docker Compose for Flask + Keycloak.
- Replace local ChromaDB with a managed vector database.
- Add production deployment using Gunicorn and Nginx.
- Add HTTPS and secure cookies for production mode.

---

# Production Hardening Notes

Before using this pattern in production:

1. Do not use Keycloak `start-dev`.
2. Use HTTPS.
3. Use a real Keycloak database such as PostgreSQL.
4. Use strong secrets from a secrets manager.
5. Use proper Keycloak client redirect URI restrictions.
6. Rotate API keys.
7. Add audit logging.
8. Add file-type validation and malware scanning.
9. Add upload size limits.
10. Add authorization checks around document access.
11. Disable debug mode.
12. Run Flask behind Gunicorn or a production WSGI server.
13. Store documents and vectors in controlled storage with backup and retention policies.

---

# Quick End-to-End Checklist

Use this checklist when recording or demonstrating the application:

```text
[ ] Python 3.12 installed
[ ] Project cloned from GitHub
[ ] Project opened in PyCharm
[ ] .venv created
[ ] requirements.txt installed
[ ] Anthropic account created
[ ] Anthropic API key generated
[ ] .env.example copied to .env
[ ] ANTHROPIC_API_KEY set in .env
[ ] SECRET_KEY generated
[ ] SECRET_KEY set in .env
[ ] Keycloak 26.x downloaded
[ ] Keycloak ZIP extracted
[ ] Keycloak started in dev mode
[ ] Keycloak Admin Console opened
[ ] rag-explainer realm imported
[ ] Flask app started
[ ] Logged in as admin.rag
[ ] Uploaded PDF
[ ] Ingestion pipeline completed
[ ] RAG Chat tested successfully
```
