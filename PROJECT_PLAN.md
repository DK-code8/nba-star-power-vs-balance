# Project Master Plan: Does Star Power or Balance Win Championships?

## 1. Elevator Pitch
An end-to-end data project analyzing 30 seasons of NBA team-seasons (1996-97 onward) to answer a question anyone can understand: **does stacking a roster with elite scorers predict team success, or does balanced scoring across the roster matter more?** The project combines SQL, a real ETL pipeline, statistical modeling, and an interactive dashboard — built to demonstrate a full data skillset (analyst + scientist + engineer), not just a single notebook.

---

## 2. Core Research Question

> **"Historically, have NBA teams succeeded more by having multiple elite scorers on the roster, or by having balanced scoring across the team? And based on that answer, how do this season's teams' championship odds look?"**

### Key Definitions (locked in)
- **League:** NBA
- **Time range:** main study 1996-97 to the last completed season (30 seasons as of 2025-26); 1983-84 to 1995-96 (13 seasons, the first with 16-team playoffs) as an independent replication. stats.nba.com has complete player game logs back to 1983-84; official defensive ratings start in 1996-97, so earlier ones are estimated from team box scores (rank correlation 0.99 with the official rating where both exist). Robustness check: rerun the model on 2004-05+ only (after hand-checking was removed).
- **"Elite scorer":** A player who ranked in the top 5 / top 10 / top 15 in the league in points-per-game that specific season (all three thresholds will be tested — see Section 5)
- **"On the roster":** Played 50+ games for the team that season (filters out injuries, trades, garbage-time call-ups)
- **Scoring balance:** Standard deviation of PPG among a team's top 5–6 scorers (low = balanced, high = one player carrying the team)

---

## 3. Outcome Variable: Season Success Score

Rather than a coarse "did they win the championship" flag, every team-season gets a continuous score that reflects both regular season strength and playoff performance — this avoids unfairly zeroing out strong teams that missed the playoffs in a tough conference.

**Season Success Score = Regular Season Win% + Playoff Bonus**

| Component | Value |
|---|---|
| Regular season win% | 0.0 – 1.0 |
| + Round 1 win | +0.15 |
| + Round 2 (Conf Semis) win | +0.15 |
| + Conference Finals win | +0.15 |
| + NBA Finals win (Champion) | +0.30 |

*(Bonus values are a starting point — sanity check the final distribution once real data is in and adjust if needed.)*

---

## 4. Data & Schema

### Data needed (per season, from 1996-97 onward):
- Team rosters with games-played per player
- Player points-per-game (to rank league-wide each season)
- Team win/loss records
- Playoff results (round reached) per team, per season

### Suggested sources
- **balldontlie.io** — free API, simpler, good for recent seasons
- **NBA Stats API** — deeper historical data
- **basketball-reference.com** — most complete historical coverage; may require scraping if no API access

*(Resolved: everything comes from nba_api / stats.nba.com. Team standings, playoff games and player game logs are complete back to 1983-84; defensive ratings before 1996-97 are estimated from box scores.)*

### Proposed SQL schema (simplified)
```
teams (team_id, team_name)
players (player_id, player_name)
player_season_stats (player_id, team_id, season, games_played, ppg, league_rank_ppg)
team_season_results (team_id, season, wins, losses, win_pct, playoff_round_reached)
team_season_features (team_id, season, count_top5_scorers, count_top10_scorers,
                       count_top15_scorers, scoring_std_dev, season_success_score)
```

---

## 5. Modeling Approach

### Why the naive comparison isn't enough
A first look shows champions have far more elite scorers (77% had a top-10 scorer vs 30% of other teams) and *less* balanced scoring (std dev 6.2 vs 4.5). But two things blur that picture:
- **The two measures are linked by construction** — a team with a top-5 scorer automatically has a wide scoring spread.
- **Both track overall talent** — good teams have good players, and good players score. Comparing a contender to a lottery team mostly measures talent, not how talent is distributed.

So the core question is sharpened to: **among teams with similar total scoring talent, does concentrating scoring in stars beat spreading it?**

### Questions to answer
1. **Descriptive:** how do champions and contenders differ from the rest of the league?
2. **Core:** holding total talent constant, is star concentration or balance associated with more success?
3. **Playoffs vs regular season:** do stars matter more in the playoffs (shorter rotations, stars play more minutes)?

### Phases
1. **Descriptive analysis** — champions vs the field; average success score by number of elite scorers (0 / 1 / 2 / 3+) to spot diminishing returns; scoring balance vs success; how all of it changed by era.
2. **Correlation check** — measure how strongly elite-scorer counts, balance and total talent move together before modelling (very high correlation = model them separately).
3. **Regression models** predicting the Season Success Score from elite-scorer count + scoring balance + **a total-talent control** (combined PPG of the top 5 roster scorers). Run three times (top-5 / top-10 / top-15 cutoff); the cutoff that predicts unseen seasons best is the answer to "how elite does a scorer need to be?"
4. **Split outcome** — rerun with regular-season win% and with playoff series won (playoff teams only) as separate outcomes, to answer question 3.
5. **Robustness checks** — 2004-05 onward only; top-6 instead of top-5 balance; different playoff-bonus weights; excluding the 6 team-seasons with fewer than 5 roster players. The answer is only trusted if it holds in all of them.
6. **Apply the best model to the current (2026–27) season** for championship-contention scores.

### Method choices
- **Era adjustment:** scoring rose over time (average team's top scorer: 21.0 ppg in 1996–2004 vs 23.4 in 2015–26), so PPG-based features are standardized within each season. Elite-scorer ranks are already relative and need no adjustment.
- **Elite-scorer count as categories** (0 / 1 / 2 / 3+), not a straight line, so diminishing returns or "superteam" effects can show.
- **Validate by season, not by random rows** — teams in the same season aren't independent (one team's win is another's loss), so whole seasons are held out.
- **Compare models on out-of-sample error**, not only in-sample R², since differences between cutoffs may be small.

### Caveat for the write-up
This is observational data: results show association, not cause. Some effects can run backwards — a star on a bad team can pile up points because someone has to take the shots, and on great teams starters sit out blowouts, which lowers their PPG. Both push the measured star effect *down*, and measuring stars by last season's scoring makes it larger (notebook 03, section 4), so the estimates are cautious. Notebook 06 tests star absences, the closest thing to an experiment the data allows.

---

## 6. Tech Stack

| Layer | Tool |
|---|---|
| Data pipeline / ETL | Python (requests, pandas) |
| Storage | PostgreSQL or SQLite |
| Analysis / querying | SQL |
| Exploration | Jupyter notebooks, matplotlib |
| Modeling | Python, scikit-learn / statsmodels (linear regression) |
| Visualization / BI | Power BI |
| Interactive demo | Streamlit |
| Version control / hosting | GitHub |

---

## 7. Build Sequence

1. **Define & lock scope** — done (this document)
2. **Source and pull historical data** into a database via a Python ETL script — done
3. **Build the feature table** in SQL (elite-scorer counts x3, scoring std-dev, success score) — done
4. **Exploratory analysis** — done (notebooks/01) — answer the "big question" directly with simple SQL queries and a chart (e.g., avg. elite-scorer count of champions vs. non-champions)
5. **Build & compare the three regression models**, validate on holdout data — done (notebooks/02; defense added as a control, plus two alternative star definitions)
   - Robustness checks — done (notebooks/03): all results hold except the two-star effect, which depends on the Lakers, Heat and Warriors
   - Star status vs team situation — done (notebooks/03, section 4): measuring stars by last season's scoring makes the effect larger, so the estimates are cautious
   - Star absences — done (notebooks/06): the same team without its top scorer loses ~2.7 points a game, more for top-10 scorers (3.9) and for concentrated teams (3.8 vs 1.6 for balanced)
   - Earlier-era replication — done (notebooks/05): 1983-84 to 1995-96 confirms the spread, one-star and defense results; the two-star advantage is a post-1996 pattern
6. **Apply best model to current season** for championship-odds predictions — done (notebooks/04): trained on early-season snapshots of every past season (same ~20-game point), champion picked by a within-season conditional logit; record + defense + talent + scoring spread won the backtest
7. **Build the Power BI dashboard** — headline story + team comparisons + this year's predictions
8. **Deploy a Streamlit app** — pick a team, see historical trends and this year's predicted odds
9. **Write the README and publish to GitHub** — question, method, findings, limitations, what you'd improve

---

## 8. Deliverables (what you'll actually show in interviews)
- A public GitHub repo with clean code, schema, and a clear README
- A Power BI dashboard answering the historical question visually
- A short write-up of findings (which scorer-threshold mattered most, and why)
- A live Streamlit demo with this season's predicted championship odds
- A clear, one-paragraph story you can tell verbally: *the question, the method, the answer, and the limitation you're aware of*

---

## 9. Open Items to Resolve As You Build
- ~~Confirm data source has full, reliable coverage back 40 years~~ — resolved: using 1996-97 onward (see Section 2)
- Finalize exact playoff-bonus point values once real score distributions are visible
- Decide whether to include additional context features later (e.g., total team payroll, if pursuing a stretch goal)
