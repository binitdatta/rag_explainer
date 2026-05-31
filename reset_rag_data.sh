#!/bin/bash
# reset_rag_data.sh
# Deletes uploaded source files and ChromaDB vector store for a fresh test run.
# Run from the project root: bash reset_rag_data.sh

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UPLOADS_DIR="$PROJECT_ROOT/uploads"
VECTORSTORE_DIR="$PROJECT_ROOT/vectorstore"
SESSIONS_DIR="$PROJECT_ROOT/.flask_sessions"

# ── Colours ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

echo ""
echo -e "${BOLD}${CYAN}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}${CYAN}║       RAG Explainer — Fresh Reset Tool       ║${NC}"
echo -e "${BOLD}${CYAN}╚══════════════════════════════════════════════╝${NC}"
echo ""

# ── Show what will be deleted ─────────────────────────────────────────────────
echo -e "${YELLOW}The following will be permanently deleted:${NC}"
echo ""

if [ -d "$UPLOADS_DIR" ] && [ "$(ls -A "$UPLOADS_DIR" 2>/dev/null)" ]; then
    echo -e "  ${RED}📄 Uploaded documents:${NC}"
    ls -lh "$UPLOADS_DIR" | grep -v '^total' | awk '{print "     " $NF " (" $5 ")"}'
else
    echo -e "  ${GREEN}📄 Uploads directory is already empty${NC}"
fi

echo ""

if [ -d "$VECTORSTORE_DIR" ] && [ "$(ls -A "$VECTORSTORE_DIR" 2>/dev/null)" ]; then
    VECTOR_SIZE=$(du -sh "$VECTORSTORE_DIR" 2>/dev/null | cut -f1)
    echo -e "  ${RED}🗄️  ChromaDB vector store: ${VECTOR_SIZE}${NC}"
    ls "$VECTORSTORE_DIR" | awk '{print "     " $0}'
else
    echo -e "  ${GREEN}🗄️  Vector store is already empty${NC}"
fi

echo ""

if [ -d "$SESSIONS_DIR" ] && [ "$(ls -A "$SESSIONS_DIR" 2>/dev/null)" ]; then
    SESSION_COUNT=$(ls "$SESSIONS_DIR" | wc -l | tr -d ' ')
    echo -e "  ${YELLOW}🔐 Flask sessions: ${SESSION_COUNT} file(s)${NC}"
else
    echo -e "  ${GREEN}🔐 Sessions directory is already empty${NC}"
fi

echo ""

# ── Confirm ───────────────────────────────────────────────────────────────────
read -r -p "$(echo -e ${BOLD}"Are you sure you want to delete all of the above? [y/N]: "${NC})" CONFIRM

if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo ""
    echo -e "${YELLOW}⚠️  Reset cancelled — nothing was deleted.${NC}"
    echo ""
    exit 0
fi

echo ""

# ── Delete uploads ────────────────────────────────────────────────────────────
if [ -d "$UPLOADS_DIR" ]; then
    FILE_COUNT=$(ls "$UPLOADS_DIR" 2>/dev/null | wc -l | tr -d ' ')
    rm -rf "${UPLOADS_DIR:?}"/*  2>/dev/null || true
    mkdir -p "$UPLOADS_DIR"
    echo -e "  ${GREEN}✅ Uploads cleared — ${FILE_COUNT} file(s) deleted${NC}"
else
    mkdir -p "$UPLOADS_DIR"
    echo -e "  ${GREEN}✅ Uploads directory created (was missing)${NC}"
fi

# ── Delete vector store ───────────────────────────────────────────────────────
if [ -d "$VECTORSTORE_DIR" ]; then
    rm -rf "${VECTORSTORE_DIR:?}"
    mkdir -p "$VECTORSTORE_DIR"
    echo -e "  ${GREEN}✅ Vector store deleted and recreated empty${NC}"
else
    mkdir -p "$VECTORSTORE_DIR"
    echo -e "  ${GREEN}✅ Vector store directory created (was missing)${NC}"
fi

# ── Delete flask sessions ─────────────────────────────────────────────────────
if [ -d "$SESSIONS_DIR" ]; then
    rm -rf "${SESSIONS_DIR:?}"/*  2>/dev/null || true
    echo -e "  ${GREEN}✅ Flask sessions cleared${NC}"
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}${GREEN}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}${GREEN}║   ✅  Reset complete — ready for fresh test  ║${NC}"
echo -e "${BOLD}${GREEN}╚══════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}Next steps:${NC}"
echo -e "  1. Restart the app:   ${BOLD}python run.py${NC}"
echo -e "  2. Log in as admin.rag and upload a fresh document"
echo -e "  3. Ask questions in RAG Chat"
echo ""