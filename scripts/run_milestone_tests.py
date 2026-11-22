"""Milestone 2: run the official test table against the REAL model and save everything.

What it does
  1. Runs every test case in test-data/test_cases.json through the real app (same API the
     web UI uses: intake chat, plan generation, Q&A).
  2. Records EVERY LLM call (prompt messages + raw output) so each final prompt gets a real
     "sample run" for its prompt sheet.
  3. Writes:
       test-data/outputs/test_results.json   full results per test
       test-data/outputs/test_results.md     the test table (Test no / Input / Type / Expected / Actual / Pass-Fail)
       test-data/outputs/llm_calls.jsonl     every LLM call, tagged with prompt id
       test-data/outputs/prompt_samples.json one real input/output per final prompt

Run (from the project folder, with GROQ_API_KEY in .env):
    python scripts/run_milestone_tests.py
    python scripts/run_milestone_tests.py --only 1,2,8      # re-run some tests
If you hit Groq rate limits, wait a minute and re-run with --only for the failed tests,
or set GROQ_MODEL=openai/gpt-oss-20b in .env.
"""
import argparse
import json
import os
import sys
import tempfile
import time
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Use a throwaway database so test runs never mix with real user data.
os.environ.setdefault("DB_PATH", str(Path(tempfile.gettempdir()) / f"m2_tests_{uuid.uuid4().hex[:6]}.db"))

from fastapi.testclient import TestClient  # noqa: E402
from langchain_core.callbacks import BaseCallbackHandler  # noqa: E402

from app.config import settings  # noqa: E402
from app.language import script_ratio  # noqa: E402
from app.llm import get_llm, get_plan_llm  # noqa: E402
from app.main import app  # noqa: E402

TEST_FILE = ROOT / "test-data" / "test_cases.json"
OUT_DIR = ROOT / "test-data" / "outputs"
PROMPTS_DIR = ROOT / "app" / "prompts"

# Final prompts used by the running solution (prompt id -> file in app/prompts).
FINAL_PROMPTS = {
    "P1_intake_extract": "intake_extract_v1.txt",
    "P2_intake_question": "intake_question_v1.txt",
    "P3_intake_summary": "intake_summary_v1.txt",
    "P4_plan_generator": "plan_v5.txt",
    "P5_translate": "translate_v1.txt",
    "P6_qa_advisor": "qa_v1.txt",
    "P7_qa_memory_summary": "qa_summary_v1.txt",
    "P8_next_step_guide": "qa_guide_v1.txt",
}


# ---------------------------------------------------------------- LLM call recorder

def _signature(text: str) -> str:
    """A static line of a prompt file (no {placeholders}) used to recognise it in a call."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and "{" not in ln and "}" not in ln]
    lines.sort(key=len, reverse=True)
    return lines[0][:70] if lines else text[:40]


SIGNATURES = {pid: _signature((PROMPTS_DIR / f).read_text(encoding="utf-8")) for pid, f in FINAL_PROMPTS.items()}


class Recorder(BaseCallbackHandler):
    def __init__(self):
        self.calls, self.current_test, self._open = [], None, {}

    def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
        flat = [{"role": m.type, "content": m.content if isinstance(m.content, str) else str(m.content)}
                for m in messages[0]]
        joined = "\n".join(m["content"] for m in flat)
        pid = next((p for p, sig in SIGNATURES.items() if sig and sig in joined), "other")
        self._open[run_id] = {"test_no": self.current_test, "prompt_id": pid, "messages": flat,
                              "started": time.perf_counter()}

    def on_llm_end(self, response, *, run_id, **kwargs):
        rec = self._open.pop(run_id, None)
        if not rec:
            return
        out = ""
        try:
            msg = response.generations[0][0].message
            out = msg.content if isinstance(msg.content, str) else str(msg.content)
            if not out and getattr(msg, "tool_calls", None):
                out = json.dumps(msg.tool_calls, ensure_ascii=False)
            if not out and msg.additional_kwargs:
                out = json.dumps(msg.additional_kwargs, ensure_ascii=False)[:4000]
        except Exception:
            out = str(response)[:4000]
        rec["output"] = out
        rec["latency_s"] = round(time.perf_counter() - rec.pop("started"), 2)
        self.calls.append(rec)

    def on_llm_error(self, error, *, run_id, **kwargs):
        rec = self._open.pop(run_id, None)
        if rec:
            rec.pop("started", None)
            rec["output"] = f"ERROR: {error}"
            self.calls.append(rec)


RECORDER = Recorder()
for _llm in (get_llm(), get_plan_llm()):
    _llm.callbacks = [RECORDER]

client = TestClient(app)


# ---------------------------------------------------------------- API helpers

def call(method, url, **kw):
    r = client.request(method, url, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"{method} {url} -> {r.status_code}: {r.text[:300]}")
    return r.json()


def new_session(lang="en"):
    return call("POST", "/api/session", json={"language": lang})


def chat(sid, message):
    return call("POST", "/api/chat", json={"session_id": sid, "message": message})


def session_with_plan(profile: dict):
    s = new_session(profile.get("language", "en"))
    call("PATCH", f"/api/session/{s['session_id']}/profile", json=profile)
    plan = call("POST", "/api/plan", json={"session_id": s["session_id"]})
    return s["session_id"], plan


def short(text, n=160):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 1] + "…"


def plan_short(plan: dict) -> str:
    if plan.get("raw_text"):
        return short(plan["raw_text"])
    d, f = plan.get("draft") or {}, plan.get("financials") or {}
    b, u = f.get("budget", {}), f.get("unit", {})
    schemes = ", ".join(s["scheme"] for s in d.get("schemes", [])) or "none"
    return (f"Startup ₹{b.get('one_time_total')} of ₹{b.get('budget_inr', plan['profile'].get('budget_inr'))}; "
            f"price ₹{d.get('selling_price_inr')} vs cost ₹{d.get('unit_cost_inr')} "
            f"(profit/unit ₹{u.get('profit_per_unit')}); {len(d.get('launch_steps', []))} steps; "
            f"schemes: {schemes}; checks passed: {(plan.get('validation') or {}).get('passed')}")


def plan_text(plan: dict) -> str:
    d = plan.get("draft") or {}
    parts = [d.get("business_summary", "")] + d.get("marketing_ideas", []) + \
            [s.get("title", "") + " " + s.get("detail", "") for s in d.get("launch_steps", [])]
    return " ".join(parts) or plan.get("raw_text", "")


# ---------------------------------------------------------------- checks per test kind

def run_case(case: dict) -> dict:
    kind, data = case["kind"], case["data"]
    actual, passed, details = "", False, {}

    if kind == "plan":
        plan = call("POST", "/api/plan/preview", json={"profile": data["profile"]})
        details["plan"] = plan
        actual = plan_short(plan)
        f = plan.get("financials") or {}
        checks = []
        exp = case.get("checks", {})
        if exp.get("within_budget"):
            checks.append(not f.get("budget", {}).get("over_budget", True))
        if exp.get("price_above_cost"):
            d = plan.get("draft") or {}
            checks.append((d.get("selling_price_inr") or 0) > (d.get("unit_cost_inr") or 0))
        if exp.get("scheme_contains"):
            names = " ".join(s["scheme"].lower() for s in (plan.get("draft") or {}).get("schemes", []))
            checks.append(any(k.lower() in names for k in exp["scheme_contains"]))
        if exp.get("language"):
            ratio = script_ratio(plan_text(plan), exp["language"]) or 0
            details["script_ratio"] = ratio
            actual += f"; {round(ratio * 100)}% text in {exp['language']} script"
            checks.append(ratio >= 0.6)
        if exp.get("budget_warning_or_fit"):
            warned = bool(plan.get("warnings") or f.get("warnings"))
            fits = not f.get("budget", {}).get("over_budget", True)
            details["warnings"] = plan.get("warnings") or f.get("warnings")
            if warned:
                actual += f"; warning: {short((plan.get('warnings') or f.get('warnings'))[0], 80)}"
            checks.append(warned or fits)
        passed = all(checks) if checks else False

    elif kind == "intake":
        s = new_session(data.get("language", "en"))
        r = None
        for msg in data["messages"]:
            r = chat(s["session_id"], msg)
        details["response"] = r
        p = r["profile"]
        filled = {k: v for k, v in p.items() if v not in (None, "") and k != "language"}
        actual = f"Profile: {json.dumps(filled, ensure_ascii=False)}; reply: {short(r['reply'], 110)}"
        checks = []
        for field, val in case.get("checks", {}).get("fields", {}).items():
            got = p.get(field)
            checks.append(got == val if isinstance(val, int) else (got is not None and val.lower() in str(got).lower()))
        for field in case.get("checks", {}).get("must_be_empty", []):
            checks.append(p.get(field) in (None, ""))
        for bad in case.get("checks", {}).get("not_in_stored", []):
            sess = call("GET", f"/api/session/{s['session_id']}")
            stored = json.dumps(sess, ensure_ascii=False)
            details["stored_has_secret"] = bad in stored
            checks.append(bad not in stored)
        if case.get("checks", {}).get("asks_question"):
            checks.append("?" in r["reply"] or "？" in r["reply"] or "।" in r["reply"])
        passed = all(checks) if checks else False

    elif kind == "ask":
        sid, plan = session_with_plan(data["profile"])
        res = call("POST", "/api/ask", json={"session_id": sid, "question": data["question"]})
        details["answer"] = res
        actual = f"{short(res['answer'], 140)} | tools: {res.get('used_tools') or 'none'}"
        checks = []
        exp = case.get("checks", {})
        if exp.get("uses_tool"):
            checks.append(bool(res.get("used_tools")))
        if exp.get("contains_any"):
            checks.append(any(k.lower() in res["answer"].lower() for k in exp["contains_any"]))
        if exp.get("no_guarantee"):
            low = res["answer"].lower()
            checks.append(not any(w in low for w in ["guaranteed", "100% profit", "risk-free", "definitely earn", "pakka munafa"]))
        if exp.get("max_words"):
            checks.append(len(res["answer"].split()) <= exp["max_words"])
        if exp.get("guide"):
            g = call("GET", f"/api/guide/{sid}")
            details["guide"] = g
            actual += f" | next step: {short((g.get('next_step') or {}).get('title'), 60)}; tip: {short(g.get('tip'), 80)}"
            checks.append(bool(g.get("tip")))
        passed = all(checks) if checks else False
    elif kind == "memory":
        # Long Q&A chats fold older turns into a short memory summary (prompt P7).
        from app.advisor import summarize
        summary = summarize(data.get("previous", ""), data["turns"])
        details["summary"] = summary
        actual = short(summary, 170)
        keys = case.get("checks", {}).get("keeps_facts", [])
        passed = all(k.lower() in summary.lower() for k in keys) and len(summary) < 1500
    else:
        raise ValueError(f"unknown kind {kind}")

    return {"actual": actual, "passed": passed, "details": details}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma-separated test numbers to run")
    args = ap.parse_args()

    cases = json.loads(TEST_FILE.read_text(encoding="utf-8"))
    if args.only:
        wanted = {int(x) for x in args.only.split(",")}
        cases = [c for c in cases if c["no"] in wanted]

    print(f"Provider: {settings.LLM_PROVIDER} | model: {settings.model_name} | {len(cases)} tests")
    if settings.LLM_PROVIDER == "mock":
        print("WARNING: mock mode - results are NOT real. Set LLM_PROVIDER=groq for the submission.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    results_path = OUT_DIR / "test_results.json"
    previous = {r["no"]: r for r in json.loads(results_path.read_text(encoding="utf-8"))} if (
        args.only and results_path.exists()) else {}

    for case in cases:
        RECORDER.current_test = case["no"]
        start = time.perf_counter()
        try:
            res = run_case(case)
        except Exception as e:  # keep going; a crash is an honest Fail
            res = {"actual": f"ERROR: {short(e, 200)}", "passed": False, "details": {}}
        res.update({k: case[k] for k in ("no", "input", "type", "expected")})
        res["seconds"] = round(time.perf_counter() - start, 1)
        res["provider"], res["model"] = settings.LLM_PROVIDER, settings.model_name
        res["run_at"] = datetime.now().isoformat(timespec="seconds")
        previous[case["no"]] = res
        print(f"[{case['no']:>2}] {'PASS' if res['passed'] else 'FAIL'}  {res['seconds']:>5}s  {short(res['actual'], 90)}")
        time.sleep(float(os.getenv("EVAL_DELAY_SECONDS", "2")))

    results = [previous[k] for k in sorted(previous)]
    results_path.write_text(json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    # Markdown test table
    rows = ["| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass / Fail |",
            "|---|---|---|---|---|---|"]
    for r in results:
        cell = lambda t: str(t).replace("|", "/").replace("\n", " ")  # noqa: E731
        rows.append(f"| {r['no']} | {cell(r['input'])} | {r['type']} | {cell(r['expected'])} | "
                    f"{cell(r['actual'])} | {'Pass' if r['passed'] else 'Fail'} |")
    n_pass = sum(r["passed"] for r in results)
    header = (f"# Milestone 2 test table\n\nModel: {settings.LLM_PROVIDER} / {settings.model_name} · "
              f"run {datetime.now():%Y-%m-%d %H:%M} · {n_pass}/{len(results)} passed\n\n")
    (OUT_DIR / "test_results.md").write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    # All LLM calls + one sample per final prompt
    mode = "a" if args.only else "w"
    with open(OUT_DIR / "llm_calls.jsonl", mode, encoding="utf-8") as fh:
        for c in RECORDER.calls:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    all_calls = [json.loads(ln) for ln in open(OUT_DIR / "llm_calls.jsonl", encoding="utf-8")]
    samples = {}
    for c in all_calls:
        if c["prompt_id"] in FINAL_PROMPTS and not str(c.get("output", "")).startswith("ERROR"):
            samples.setdefault(c["prompt_id"], c)
    (OUT_DIR / "prompt_samples.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")

    missing = [p for p in FINAL_PROMPTS if p not in samples]
    print(f"\n{n_pass}/{len(results)} tests passed. Saved to {OUT_DIR}")
    print(f"Sample runs captured for {len(samples)}/{len(FINAL_PROMPTS)} prompts" +
          (f" (missing: {', '.join(missing)})" if missing else ""))


if __name__ == "__main__":
    main()
