# Changelog

All notable changes since Milestone 1 (project idea and baseline prompt submitted on 12 November 2026).

## 2026-11-22 — Milestone 2 submission
- Added the Milestone 2 folder layout: `prompts/v1…v4` (older plan prompt versions), `prompts/final/`
  (the 8 prompts the running app uses), `test-data/` (test table inputs and real outputs), `code/`.
- Added `scripts/run_milestone_tests.py`: runs the 16-case test table (normal, edge and invalid inputs)
  against the real model and records every LLM call as a sample run for the prompt sheets.
- Added the Hugging Face Spaces deployment (`Dockerfile`, `docs/deploy_huggingface.md`) for the public
  prototype link.
- Replaced the mock evaluation report with real Groq results.
- Added the Milestone 2 report and the Business Model Canvas in `docs/`.

## 2026-11-13 — Phase 7: evaluation and documentation
- Evaluation runner: 15 test profiles × 5 prompt versions, code metrics, blind LLM judge, charts.
- Blind human A/B review export and scoring (plan_v1 vs plan_v5).
- RAG evaluation set (12 questions, 4+ in Hindi/Hinglish) and hit-rate script.
- Prompt iteration write-up, architecture, demo script, report and slides outlines; run scripts for
  Linux/macOS/Windows.

## 2026-11-13 — Phase 6: persistence, checklist, Q&A and languages
- SQLite store for sessions, plans, checklist and Q&A history (survives restarts).
- Server-side launch checklist, "Your next step" guide card.
- Q&A advisor (LangGraph ReAct agent) with calculator/RAG tools and rolling memory summary.
- plan_v5 prompt with language guidance; pivot translation for bn/mr/ta/te/gu; script and rupee-number
  checks.

## 2026-11-13 — Phase 5: web app
- Mobile-first HTML/CSS/JS frontend in 7 languages: intake chat, plan cards, PDF download, voice input,
  prompt comparison page.

## 2026-11-13 — Phase 4: plan generation and validation
- LangGraph planner: retrieve → draft → calculate → validate → repair → auto-fix → finalize.
- Prompt versions plan_v1 (baseline) to plan_v4; 11 rule-based validation checks.

## 2026-11-13 — Phase 3: RAG and calculator
- 8 scheme documents from official sources, ChromaDB index with multilingual embeddings.
- Deterministic calculator: budget, unit economics, price suggestion, break-even, scenarios, payback,
  GST/FSSAI flags. Exposed as LangChain tools.

## 2026-11-13 — Phase 2: intake chat
- Multilingual intake chat with LLM extraction, Hindi number parsing ("bees hazaar"), PII masking.

## 2026-11-13 — Phase 1: setup
- FastAPI backend, LLM switch (Groq / Ollama / mock), baseline prompt endpoint.
