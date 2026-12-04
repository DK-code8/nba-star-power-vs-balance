# Plan: what's left to finish

The working plan for the rest of the project: mainly the website, then a few loose ends. It is worked through **one
task per Claude Code window**.

> ⚠️ **Reminder for Dimitris (not a Claude task):** revoke the old API keys that sat in plain text in the coursework
> (OpenAI, two Google/Gemini, Hugging Face, FindZebra), in each provider's dashboard. They were removed from the code
> before anything was pushed, so they never reached GitHub, but they still work until revoked. Delete this reminder
> once done.

## How to use this plan

**Starting a window:** say *"Read PLAN.md and do the next unchecked task"* (or name a task).

**Rules for every Claude window:**
1. Read this whole file first. The Decisions below are settled; don't re-open them.
2. Do one task. If it turns up new work, add it as a new task; don't widen the current one.
3. At the end: tick the task's box, add one line to the Log (date, what changed, notes for the next window) and
   commit. **Push only when the user says "push"**: once GitHub Pages is on, every push changes the live site.
4. Never work while another window is working on the project: they would overwrite each other's files.

**Useful commands** (run in this folder, `C:\Users\dimit\Documents\NBA project`):

| What | Command |
|---|---|
| Preview the site | `venv\Scripts\python.exe -m http.server 8765 --directory website`, then open http://127.0.0.1:8765 |
| Rebuild the website's data | `venv\Scripts\python.exe website\build_data.py` |
| Rebuild the database | `venv\Scripts\python.exe build_database.py` (needs `data/team_games.csv` and `data/player_games.csv`; they're not in git, so recreate them with `fetch_game_logs.py` on a fresh copy) |
| Refresh the title odds | `fetch_snapshots.py`, then `build_database.py`, then `website\build_data.py`, then re-run notebook 04 (`venv\Scripts\jupyter.exe nbconvert --to notebook --execute --inplace notebooks\04_current_season_predictions.ipynb`) |
| Screenshot-check the site | Playwright is installed in the venv; write a short script that scrolls the page at 1440 and 390 px wide, in light and dark mode, and reports console errors |

**Where things are:** the site is in `website/` (see `website/README.md`). The story text is in
`website/content/story.md`, the glossary in `website/content/glossary.md`. Every number on the site comes from
`website/data/*.json`, built by `website/build_data.py`; never type numbers into the page by hand. The project's
full history is in the process document: https://claude.ai/artifact/VmmDdcHLQsJvwtsNPFY8MZ

## Decisions

Settled with Dimitris on 2026-12-04.

**Goal and scope**
- The plan covers the whole project: the website first, then the loose ends.
- **Version 1 = the site live on GitHub Pages, with Dimitris's rewritten text and the free Q&A cards.** The AI
  assistant is an optional version 2, decided after launch (task 14).
- **Audience:** the main story is for people who don't follow basketball. A separate "How it was built" page serves
  recruiters and employers.

**The text**
- **Dimitris writes the story text himself**, in plain text in `website/content/story.md`. Claude's earlier draft is
  kept as `website/content/story-v1-draft.md` for reference.
- The current 14-chapter skeleton stays; Dimitris may move, merge or cut chapters while writing.
- He writes in four batches (chapters 1–4, 5–8, 9–12, 13–14). After each batch, a Claude task puts the text into the
  page, checks every number against the data, and adapts the existing charts to any change in order. **Any new chart
  idea becomes its own task.**
- **Claude drafts** the "How it was built" page (from the process document) and the Q&A cards (from the final text,
  the glossary and the process document); Dimitris reviews both.

**The site**
- Look: warm court-coloured background, hand-drawn basketball sketches in the side margins on laptop-size screens,
  half-court behind the title. **No sketches on phones** (decided).
- The "How it was built" page is a separate page, linked from the end of the story, the footer and the README, and
  it's ready **before** go-live.
- **Q&A feature:** a floating "Ask a question" button on every chapter opens a panel that shows the 3 closest cards
  as you type, each with a "jump to chapter" link. It also answers simple data questions directly from the lookup data
  ("who won in 2004?", "Jordan's best season"). It runs entirely in the browser, with no paid service.
- **Address:** `https://dk-code8.github.io/nba-star-power-vs-balance/`, with no custom domain.
- **No visitor analytics.**
- **Publishing:** a GitHub Actions workflow publishes the `website/` folder on every push.
- **Go live as soon as the rewritten text is in;** the Q&A cards come as a later update.
- **Go-live checklist:**
  - every number on the site checked against the data
  - every chapter checked on a phone and a laptop, in light and dark mode
  - all links working
  - the title odds refreshed with the latest games

**Keeping it current**
- The 2026-27 title odds are refreshed **every two weeks until the playoffs end**, by a Claude window when Dimitris
  says "do the odds refresh". He says "push" after seeing the new odds. After the Finals, a final update adds the real
  champion and how the prediction did.

## Tasks

- [x] **1. Save the current state** (Claude). Copy `story.md` to `story-v1-draft.md`, add this plan, commit and push.
  *Done when:* both are on GitHub. The site is still not public (Pages is off).
- [ ] **2. Write chapters 1–4** (Dimitris), in `website/content/story.md`.
  *Done when:* Dimitris says the batch is ready.
- [ ] **3. Put chapters 1–4 into the page** (Claude). Move the text into `index.html` and check every number against
  `website/data/site.json`, listing any mismatch for Dimitris. Adapt the charts to any change in order, then
  screenshot-check.
  *Done when:* no unexplained number mismatches, no console errors, and screenshots look right on phone and laptop.
- [ ] **4. Write chapters 5–8** (Dimitris). *Done when:* Dimitris says the batch is ready.
- [ ] **5. Put chapters 5–8 into the page** (Claude). Same as task 3.
- [ ] **6. Write chapters 9–12** (Dimitris). *Done when:* Dimitris says the batch is ready.
- [ ] **7. Put chapters 9–12 into the page** (Claude). Same as task 3.
- [ ] **8. Write chapters 13–14** (Dimitris). *Done when:* Dimitris says the batch is ready.
- [ ] **9. Put chapters 13–14 into the page** (Claude). Same as task 3.
- [ ] **10. "How it was built" page** (Claude drafts, Dimitris reviews). Write `website/how-it-was-built.html` in the
  site's style: the pipeline, a sample of the SQL, the methods, the checks, and links to the notebooks and repo.
  *Done when:* Dimitris approves it, and it's linked from the story's end, the footer and the README.
- [ ] **11. Go live** (Claude). Refresh the title odds, run the go-live checklist above, and add the GitHub Actions
  workflow for the `website/` folder. Push after Dimitris's OK, and switch Pages to "GitHub Actions" in the repo
  settings (`gh api` can do it).
  *Done when:* the site loads at the address above and the checklist passes on the live site.
- [ ] **12. Draft the Q&A cards** (Claude drafts, Dimitris reviews). Write 40–60 cards in
  `website/content/qa-cards.md`: question, a few other ways to ask it, answer, and the chapter to link to.
  *Done when:* Dimitris approves the cards.
- [ ] **13. Build the "Ask a question" panel** (Claude), as decided above: cards plus data lookups, in the browser.
  Test it and push after Dimitris's OK.
  *Done when:* it works on phone and laptop, and answers a set of test questions correctly.
- [ ] **14. Decide on the AI assistant** (Dimitris). Facts: it needs Dimitris's own Anthropic API account, billed
  separately from the Claude subscription. Claude Opus 5.5 costs about 3¢ a question and Claude Haiku 5.5 about 0.1¢;
  a spending limit can be set. Hosting needs a small Python server (free tier, or about $5–7 a month).
  *Done when:* the decision is written in the Decisions section. If yes, new tasks are added for it.
- [ ] **15. Tidy-up** (Claude).
  - Remove the custom headers from `test_nba_api.py`.
  - Rewrite `PROJECT_PLAN.md`'s build sequence (the website replaces Power BI and Streamlit).
  - README: remove "work in progress", add the site link, and note that Playwright is only needed for checking the site.
  - Update the summary document and the process document with the website and launch.
  *Done when:* all four are done and pushed.

**Recurring**
- [ ] **↻ Odds refresh** (Claude, when Dimitris says so; every two weeks until the playoffs end). Run the refresh
  commands above and show Dimitris the new top 10. Push on his OK. After the Finals, add the real champion and how
  the model did. *Each refresh:* one line in the Log.

## Log

One line per finished task, newest at the bottom: date · task · what changed · notes for the next window.

- 2026-12-03 · (before this plan) · Website first version built: 14 chapters, charts, glossary, Explore lookups.
  Not committed then.
- 2026-12-04 · (before this plan) · Restyled: warm court background, margin sketches, half-court title. Process
  document written. Plan agreed with Dimitris.
- 2026-12-04 · Task 1 · Website, `PLAN.md` and `story-v1-draft.md` committed and pushed (also the 42% → 43% fix in
  the README and notebook 06). Pages still off. Next: task 2 is Dimitris's (write chapters 1–4 in `story.md`).
