# Deployment image for Hugging Face Spaces (Docker SDK). Also works on Render / Railway / any Docker host.
# Secrets (never in this file): set GROQ_API_KEY as a Space secret.
FROM python:3.11-slim

# Hugging Face Spaces runs containers as user 1000.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HF_HOME=/home/user/.cache/huggingface \
    PYTHONUNBUFFERED=1 \
    LLM_PROVIDER=groq \
    DB_PATH=/tmp/app.db \
    CHROMA_DIR=/home/user/app/chroma_db
WORKDIR /home/user/app

# CPU-only torch keeps the image small, then the rest of the requirements.
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .

# Build the scheme index (RAG) at image build time, so the first visitor does not wait.
RUN LLM_PROVIDER=mock python scripts/ingest_docs.py

EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
