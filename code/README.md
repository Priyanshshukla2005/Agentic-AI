# Code

The application code stays in the project root so the app runs with one command
(`./run.sh` or `uvicorn app.main:app`). This folder is the map of where everything is.

| Folder | What it contains |
|---|---|
| [`../app/`](../app) | FastAPI backend: intake chat, LangGraph planner, validation, RAG, calculator, Q&A advisor, SQLite store |
| [`../app/prompts/`](../app/prompts) | Prompt files the app loads at runtime (copied to [`../prompts/`](../prompts) for review) |
| [`../app/static/`](../app/static) | Web app (HTML/CSS/JS, 7 languages) |
| [`../app/evaluation/`](../app/evaluation) | Metrics, LLM judge, evaluation runner, charts |
| [`../scripts/`](../scripts) | Ingestion, evaluation, Milestone 2 test runner, CLI tools |
| [`../tests/`](../tests) | 191 automated tests (run offline with `pytest`) |
| [`../data/docs/`](../data/docs) | Official government scheme documents used for RAG |
| [`../Dockerfile`](../Dockerfile) | Deployment image (Hugging Face Spaces) |
