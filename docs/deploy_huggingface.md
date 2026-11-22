# Deploy the prototype on Hugging Face Spaces (free, ~15 minutes)

This gives the public **prototype link** for the Milestone 2 form (Q11). Evaluators open it without
logging in or requesting access.

## Steps (on the laptop where the project runs with Groq)

1. Create a free account at https://huggingface.co
2. Create an access token with **Write** permission: https://huggingface.co/settings/tokens
3. Log in once (paste the token when asked):
   ```bash
   huggingface-cli login
   ```
4. Make sure `.env` has your real `GROQ_API_KEY`, then deploy:
   ```bash
   python scripts/deploy_hf.py --user <your-hf-username>
   ```
   The script creates a **public Docker Space**, stores `GROQ_API_KEY` as a Space **secret** (it is
   never uploaded as a file), and uploads the code without `.env`, databases or images.
5. Open `https://huggingface.co/spaces/<your-hf-username>/business-starter-agent` and watch **Logs**.
   The build takes 8–12 minutes (CPU torch, requirements, scheme index).
6. When it says **Running**, your prototype link is:
   `https://<your-hf-username>-business-starter-agent.hf.space`

## Test it like an evaluator
- Open the link in an **incognito window**.
- Pick Hindi → answer the 5 questions → **Create my business plan** → tick a checklist step → ask
  "FSSAI registration kaise karein?".
- 502 error on the plan? Check the Space logs: usually a wrong `GROQ_API_KEY` or a Groq rate limit.
  Re-deploy with `--model openai/gpt-oss-20b` (fewer limits).

## Notes
- The free Space sleeps after ~48 h without visitors; the first visit then takes ~1 minute to wake.
- Sessions are stored in `/tmp` and reset when the Space restarts (fine for a demo).
- To update the prototype after code changes, run the deploy command again.
- The `Dockerfile` also works on Render or Railway if you prefer those.
