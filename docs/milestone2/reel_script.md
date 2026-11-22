# Milestone 2 reel script (target 130 s, allowed 90–150 s)

Record the screen of the **deployed prototype** (real run, not mock-ups) with a teammate's voice-over or
captions. Phone screen recording (vertical) or laptop (horizontal) both work. Upload to Google Drive or
YouTube (unlisted), set to *Anyone with the link can view*, and note the exact length in seconds for Q14.

| Part | Time | On screen | Voice-over (say this, simply) |
|---|---|---|---|
| 1. Problem | 0:00–0:12 (12 s) | Title card for 2 s, then the app's language screen | "Lakhs of people in India want to start a small business, like a tiffin service or a pickle stall, but don't know how to plan costs, prices or licences. Our AI Business Starter Agent helps them, in their own language." |
| 2. Prompt experiment | 0:12–0:50 (38 s) | Open `/compare.html` on the deployed app, pick the meal-service sample, tick plan_v1 and plan_v5, run. Show v1's free-text output, then v5's plan cards and the "Checks we ran" section | "Our first prompt, v1, gave free text: different every time, maths done by the model, sometimes promising profit. After five versions, adding rules, a JSON schema, worked examples, official scheme documents and language guidance, v5 gives a structured plan. Every rupee is calculated in code, and 11 checks run before the user sees it." Mention one real number from the iteration log, e.g. "invented schemes dropped from X to 0". |
| 3. Working demo | 0:50–1:52 (62 s) | Home → हिन्दी → answer the chat in Hinglish ("Lucknow mein chai ki dukaan, bees hazaar budget") → finish 5 details → **Create my business plan** → scroll: budget bar, price & profit, schemes with official links, checklist → tick a step → ask "FSSAI registration kaise karein?" → answer with source | "The user picks Hindi and just chats, even in Hinglish. The agent understands 'bees hazaar' as twenty thousand rupees and asks only what's missing. It then finds matching government schemes from official documents, writes the plan, and checks the budget, prices and promises. The user gets a checklist and can ask follow-up questions; the advisor uses the calculator and cites sources." |
| 4. Progress and next steps | 1:52–2:10 (18 s) | README "Evaluation results" or the module status table; end card with team name | "Done: 9 working modules, 8 prompts, 16 tests including edge cases, 7 languages, deployed online. Next, for Milestone 3: native-speaker review of regional languages, verified local prices and more state schemes." |

**Tips**
- Do a dry run first: plan generation takes 10–40 s. Cut the waiting in editing (keep it a real run).
- Use the phone's built-in screen recorder or OBS; add captions in CapCut/InShot if there is no voice-over.
- Keep the total between 100 and 140 s so small edits never push it outside 90–150 s.
