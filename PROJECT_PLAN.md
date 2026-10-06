# Project Master Plan: Does Star Power or Balance Win Championships?

## 1. Elevator Pitch
An end-to-end data project analyzing 40 years of NBA team-seasons to answer a question anyone can understand: **does stacking a roster with elite scorers predict team success, or does balanced scoring across the roster matter more?** The project combines SQL, a real ETL pipeline, statistical modeling, and an interactive dashboard — built to demonstrate a full data skillset (analyst + scientist + engineer), not just a single notebook.

---

## 2. Core Research Question

> **"Historically, have NBA teams succeeded more by having multiple elite scorers on the roster, or by having balanced scoring across the team? And based on that answer, how do this season's teams' championship odds look?"**

### Key Definitions (locked in)
- **League:** NBA
- **Time range:** Last 40 seasons (verify data completeness from ~1986 onward before finalizing)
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

### Data needed (per season, going back ~40 years):
- Team rosters with games-played per player
- Player points-per-game (to rank league-wide each season)
- Team win/loss records
- Playoff results (round reached) per team, per season

### Suggested sources
- **balldontlie.io** — free API, simpler, good for recent seasons
- **NBA Stats API** — deeper historical data
- **basketball-reference.com** — most complete historical coverage; may require scraping if no API access

*(Action item: check actual coverage/completeness of whichever source you pick before committing to the full 40-year range.)*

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

1. **Build the feature table** — one row per team-season, with the elite-scorer counts (calculated three ways: top-5, top-10, top-15) and scoring standard deviation.
2. **Run linear regression** three times, swapping only the elite-scorer-count definition each time, predicting Season Success Score.
3. **Compare model fit via R²** across the three versions — whichever cutoff explains the most variance is your empirical answer to "how elite does a scorer need to be for stacking to matter?"
4. **Validate on a holdout set** — hold back a subset of seasons/teams the model never trains on, to confirm the winning cutoff isn't just overfitting.
5. **Note the correlation caveat** — elite-scorer-count and scoring std-dev will likely correlate with each other mechanically; check this and mention it as a known limitation in the write-up.
6. **Apply the best model to the current (2026–27) season** using this year's rosters to generate predicted championship-contention scores for every team.

---

## 6. Tech Stack

| Layer | Tool |
|---|---|
| Data pipeline / ETL | Python (requests, pandas) |
| Storage | PostgreSQL or SQLite |
| Analysis / querying | SQL |
| Modeling | Python, scikit-learn (linear regression) |
| Visualization / BI | Power BI |
| Interactive demo | Streamlit |
| Version control / hosting | GitHub |

---

## 7. Build Sequence

1. **Define & lock scope** — done (this document)
2. **Source and pull historical data** into a database via a Python ETL script
3. **Build the feature table** in SQL (elite-scorer counts x3, scoring std-dev, success score)
4. **Exploratory analysis** — answer the "big question" directly with simple SQL queries and a chart (e.g., avg. elite-scorer count of champions vs. non-champions)
5. **Build & compare the three regression models**, validate on holdout data
6. **Apply best model to current season** for championship-odds predictions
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
- Confirm data source has full, reliable coverage back 40 years
- Finalize exact playoff-bonus point values once real score distributions are visible
- Decide whether to include additional context features later (e.g., total team payroll, if pursuing a stretch goal)
