import os
import tempfile

os.environ.setdefault("AZURE_OPENAI_MODEL", "test-deployment")  # the pipeline reads it; no real call is ever made
os.environ["STORAGE_DIR"] = tempfile.mkdtemp(prefix="rag-tests-")  # tests that upload documents write here, never to the real storage/
