"""
app/services/logging_config.py
Centralised logging configuration for RAG Explainer.
Console handler: INFO+ with color hints
File handler:    DEBUG+ rotating, written to logs/rag_explainer.log
"""
import logging
import logging.handlers
import os
from pathlib import Path


def configure_logging(log_dir: str = "logs"):
    Path(log_dir).mkdir(exist_ok=True)
    log_file = os.path.join(log_dir, "rag_explainer.log")

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # ── Console handler — INFO and above ─────────────────────────────────
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(name)-35s  %(message)s",
        datefmt="%H:%M:%S"
    ))

    # ── File handler — DEBUG and above, rotating 5MB × 5 files ──────────
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(name)-35s  [%(filename)s:%(lineno)d]  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))

    # Avoid duplicate handlers if called more than once
    if not root.handlers:
        root.addHandler(console)
        root.addHandler(file_handler)
    else:
        root.handlers.clear()
        root.addHandler(console)
        root.addHandler(file_handler)

    # Silence noisy third-party loggers
    logging.getLogger("sentence_transformers").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    logging.getLogger("rag_explainer").info(
        "Logging initialised — console: INFO+  file: DEBUG+  path: %s", log_file
    )