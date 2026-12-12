"""Paths and settings shared by every part of the project.

Importing this module loads the .env file first, so values like EMBEDDING_MODEL or RERANK_MODEL
are already in the environment when the model modules read them.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]  # the project folder, wherever the code is run from
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"  # the source PDFs

# Everything the code generates lives under storage/, so it can be wiped, mounted or ignored as one folder
STORAGE_DIR = Path(os.getenv("STORAGE_DIR", ROOT / "storage"))
CHROMA_DIR = STORAGE_DIR / "chroma_db"
CHUNKS_DIR = STORAGE_DIR / "chunks"  # human-readable chunk dumps from scripts/export_chunks.py
EXPANSIONS_CACHE = Path(os.getenv("EXPANSIONS_CACHE", STORAGE_DIR / "expansions_cache.json"))
UPLOADS_DIR = STORAGE_DIR / "uploads_db"  # a separate index for documents uploaded through the API, so the built-in papers stay untouched
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
MAX_DOCUMENTS = int(os.getenv("MAX_DOCUMENTS", "20"))  # the API has no login, so the number of stored uploads is capped

EVAL_DIR = ROOT / "evaluation"
EVAL_SET = EVAL_DIR / "eval_set.json"
REPORTS_DIR = EVAL_DIR / "reports"
