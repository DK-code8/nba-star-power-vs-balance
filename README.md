# Star Power vs. Balance: What Wins NBA Championships?

> **Status: work in progress**

An end-to-end data project analysing 43 seasons of NBA team-seasons: 1996-97 onward for the main study, and
1983-84 to 1995-96 as an independent replication. It asks a question anyone can follow:
**does stacking a roster with elite scorers predict team success, or does balanced scoring across the
roster matter more?** Based on the answer, it then estimates championship odds for this season's teams.

The project combines SQL, an ETL pipeline, statistical modelling and an interactive dashboard, to show a
full data skill set (analyst + scientist + engineer) rather than a single notebook.

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the full research design: definitions, outcome metric, methodology and roadmap.

## Data pipeline
All data comes from stats.nba.com via [`nba_api`](https://github.com/swar/nba_api).
The range starts in 1983-84, the first season with today's 16-team playoffs. Official defensive ratings only exist
from 1996-97; earlier ones are estimated from the official team box scores (see `fetch_team_defense.py`).

| Step | File | Output |
|---|---|---|
| 1. Team results | `fetch_team_results.py` | `data/team_season_results.csv`: regular-season record + playoff result per team-season |
| 2. Player scoring | `fetch_player_stats.py` | `data/player_team_seasons.csv`: games and points per player, per team, per season |
| 2b. Team defense | `fetch_team_defense.py` | `data/team_season_defense.csv`: defensive rating per team-season (official, or box-score estimate before 1996-97) |
| 2c. Early-season snapshots | `fetch_snapshots.py` | `data/snapshot_*.csv`: every season from 1996-97, including the current one, cut at the share of the schedule played so far this season |
| 2d. Game-by-game data | `fetch_game_logs.py` | `data/team_games.csv`, `data/player_games.csv`: every game's result and who played (not committed, ~50 MB) |
| 3. Database + features | `build_database.py` (`sql/schema.sql`, `sql/features.sql`, `sql/snapshot_features.sql`, `sql/absence_features.sql`) | `data/nba.db` (SQLite) |

Key tables in `data/nba.db`:
- `player_season_stats`: league-wide PPG and scoring rank per player-season (qualified = played 60%+ of the season's games)
- `team_season_features`: one row per team-season with elite-scorer counts (top 5/10/15), scoring balance
  (std dev of PPG among the top 5/6 roster scorers) and the Season Success Score. This is the modelling table.
- `snapshot_team_features`: the same features after ~20 games of every season, with each past team's final result.
  Used to train the current-season predictions.

## Analysis
| Phase | Notebook | Status |
|---|---|---|
| 1. Descriptive analysis | [`notebooks/01_descriptive_analysis.ipynb`](notebooks/01_descriptive_analysis.ipynb) | Done |
| 2. Regression models | [`notebooks/02_regression_models.ipynb`](notebooks/02_regression_models.ipynb) | Done |
| 3. Robustness checks | [`notebooks/03_robustness_checks.ipynb`](notebooks/03_robustness_checks.ipynb) | Done |
| 4. Current-season predictions | [`notebooks/04_current_season_predictions.ipynb`](notebooks/04_current_season_predictions.ipynb) | Done |
| 5. Earlier era (1983-96) replication | [`notebooks/05_earlier_era.ipynb`](notebooks/05_earlier_era.ipynb) | Done |
| 6. Star absences (closest to cause and effect) | [`notebooks/06_star_absences.ipynb`](notebooks/06_star_absences.ipynb) | Done |

Charts are saved to `figures/`.

### Findings
At the same total scoring talent and the same defense, across 892 team-seasons (1996-97 onward):
- **Star power beats balance.** More concentrated scoring went with more success in every model and every robustness check; balance never helped.
- **One top-10 scorer** adds about +0.08 to the Season Success Score (about 7 wins' worth), and holds up under every check.
- **The advantage is mostly a playoff effect:** a top-10 scorer adds ~2 regular-season wins, but at the same regular-season
  record goes with about 0.3 more playoff series won.
- **It isn't just stars on bad teams padding their numbers.** Measuring stars by *last* season's scoring, which this
  season's team can't distort, makes the effect larger (+0.11), so the main estimates are on the cautious side.
- **Two top-10 scorers looked even better (+0.29), but that's driven by three franchises.** The Lakers, Heat and Warriors duos
  won 6 titles; the other 10 two-star teams won none. A second top scorer is not a reliable formula on its own.
- **Defense is the biggest single factor**, which explains how balanced teams like the Spurs won titles.

![Stars barely move the regular season, but they win playoff series](figures/02_regular_vs_playoffs.png)

### Replication: 1983-84 to 1995-96
The same models on 13 earlier seasons (331 team-seasons) that played no part in building them:
- **Confirmed:**
  - Concentrated scoring beats balance, by the same amount in both eras.
  - One top-10 scorer helps. The early-era estimate is smaller and less certain, but statistically the same; over all
    43 seasons it's +0.076.
  - Defense is again the biggest single factor.
- **Not confirmed:**
  - Two top-10 scorers had no effect before 1996. Six early teams had two, and none won the title.
  - The playoff-specific star effect is weaker before 1996.
- **The early champions show both models of success:** balanced Lakers and Pistons teams, and Jordan's and Olajuwon's
  one-star teams. Every one of them had an above-average defense.

![Era comparison](figures/05_era_comparison.png)

### Star absences: the same team with and without its top scorer
Stars miss games through injury and rest, while the season, coach and teammates stay the same. Comparing each team
with itself across about 84,000 games (1983-2026):
- **Losing the top scorer costs about 2.7 points per game**, cutting the chance of winning from 51% to 42%.
- **Star value is real:** losing a top-10 scorer costs 3.9 points, against 2.1 for a non-star top scorer.
- **Balance is insurance:** balanced teams lose 1.6 points without their top scorer, concentrated teams 3.8.
- These hold for injury-like absences only, with the end of the season included, and in both eras.

**Star power raises the ceiling; balance raises the floor.**

![Star absences](figures/06_absence_effect.png)

### 2026-27 title odds (after ~20 games, through 30 Nov 2026)
The model is trained on what every past team looked like at the same point of its season. It picks the champion from
record, defense, scoring talent and scoring spread, so each season's odds add up to 100%. Tested on the 30 past seasons,
each predicted without seeing it:
- **Accuracy:** it gave the eventual champion 27% on average (a random guess gives 3.4%), and its favourite won 14 times.
- **Star power still helps this early:** without the scoring-spread term, the champion's average falls to 18%.

The current odds:
- **San Antonio Spurs:** the steadiest favourite, 20–23% in every version of the model.
- **Los Angeles Lakers:** 44% in the main model, but only 10–16% in versions without the star term or without the
  Lakers/Heat/Warriors history. Dončić's scoring load is beyond almost any past team's.

![2026-27 title odds](figures/04_title_odds_2026_27.png)

## Setup
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

python fetch_team_results.py    # ~4 min
python fetch_player_stats.py    # ~2 min
python fetch_team_defense.py    # ~3 min
python fetch_snapshots.py       # ~2 min - rerun during the season to update the predictions
python fetch_game_logs.py       # ~5 min
python build_database.py        # seconds
```
`test_nba_api.py` is the original API smoke test.
