"""Deploy the web app to a free Hugging Face Space in one command.

    python scripts/deploy_hf.py --user <your-hf-username>

Before running:
  1. Create a free account at https://huggingface.co
  2. Create an access token with WRITE permission: https://huggingface.co/settings/tokens
  3. Log in once:   huggingface-cli login      (or set HF_TOKEN in your environment)
  4. Make sure GROQ_API_KEY is set in your .env

What it does: creates the Space (Docker, public), stores GROQ_API_KEY as a Space SECRET (never in
the code), uploads the project (without .env, databases, images or test outputs) plus a Space
README, and prints the public prototype link.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from huggingface_hub import HfApi  # noqa: E402

from app.config import settings  # noqa: E402

SPACE_README = """---
title: Business Starter Agent
emoji: 🏪
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Business plans for first-time entrepreneurs in 7 languages
---

# AI Business Starter Agent

Helps aspiring entrepreneurs in India with limited business knowledge turn an idea into a checked,
practical business plan and launch it step by step, in 7 Indian languages.

Source code: https://github.com/Priyanshshukla2005/Agentic-AI
"""

IGNORE = [
    ".git/*", ".git", ".env", "venv/*", "**/__pycache__/*", "*.pyc", "*.db", "chroma_db/*",
    ".pytest_cache/*", "*.png", "*.jpg", "*.pdf", "*.mp4", "test-data/outputs/*",
    "data/eval/results/raw/*", "data/eval/human_review/*", "README.md", ".claude/*",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True, help="your Hugging Face username")
    ap.add_argument("--space", default="business-starter-agent")
    ap.add_argument("--model", default=None, help="optional GROQ_MODEL override, e.g. openai/gpt-oss-20b")
    args = ap.parse_args()

    key = settings.GROQ_API_KEY
    if not key or key.startswith("your_"):
        sys.exit("GROQ_API_KEY is missing in .env - the deployed app needs it.")

    api = HfApi()
    try:
        who = api.whoami()["name"]
    except Exception:
        sys.exit("Not logged in to Hugging Face. Run:  huggingface-cli login   (token with WRITE access)")
    repo_id = f"{args.user}/{args.space}"
    print(f"Logged in as {who}. Deploying to {repo_id} ...")

    api.create_repo(repo_id, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    api.add_space_secret(repo_id, "GROQ_API_KEY", key)
    api.add_space_variable(repo_id, "GROQ_MODEL", args.model or settings.GROQ_MODEL)
    print("Secret GROQ_API_KEY and variable GROQ_MODEL set.")

    api.upload_folder(repo_id=repo_id, repo_type="space", folder_path=str(ROOT),
                      ignore_patterns=IGNORE, commit_message="Deploy app")
    api.upload_file(repo_id=repo_id, repo_type="space", path_or_fileobj=SPACE_README.encode("utf-8"),
                    path_in_repo="README.md", commit_message="Space README")

    print("\nUploaded. The Space is now building (8-12 minutes). Watch the logs at:")
    print(f"  https://huggingface.co/spaces/{repo_id}")
    print("Prototype link for the form (open it in an incognito window once it says Running):")
    print(f"  https://{args.user.lower()}-{args.space}.hf.space")


if __name__ == "__main__":
    main()
