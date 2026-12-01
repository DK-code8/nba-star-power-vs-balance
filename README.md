# Star Power vs. Balance: What Wins NBA Championships?

> **Status: work in progress**

An end-to-end data project analysing 30 seasons of NBA team-seasons (1996-97 onward). It asks a question anyone can follow:
**does stacking a roster with elite scorers predict team success, or does balanced scoring across the
roster matter more?** Based on the answer, it then estimates championship odds for this season's teams.

The project combines SQL, an ETL pipeline, statistical modelling and an interactive dashboard, to show a
full data skill set (analyst + scientist + engineer) rather than a single notebook.

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the full research design: definitions, outcome metric, methodology and roadmap.

## Data pipeline
All data comes from stats.nba.com via [`nba_api`](https://github.com/swar/nba_api).
Player stats there start in 1996-97, which sets the start of the range.

| Step | File | Output |
|---|---|---|
| 1. Team results | `fetch_team_results.py` | `data/team_season_results.csv`: regular-season record + playoff result per team-season |
| 2. Player scoring | `fetch_player_stats.py` | `data/player_team_seasons.csv`: games and points per player, per team, per season |
| 2b. Team defense | `fetch_team_defense.py` | `data/team_season_defense.csv`: defensive rating per team-season |
| 3. Database + features | `build_database.py` (`sql/schema.sql`, `sql/features.sql`) | `data/nba.db` (SQLite) |

Key tables in `data/nba.db`:
- `player_season_stats`: league-wide PPG and scoring rank per player-season (qualified = played 60%+ of the season's games)
- `team_season_features`: one row per team-season with elite-scorer counts (top 5/10/15), scoring balance
  (std dev of PPG among the top 5/6 roster scorers) and the Season Success Score. This is the modelling table.

## Analysis
| Phase | Notebook | Status |
|---|---|---|
| 1. Descriptive analysis | [`notebooks/01_descriptive_analysis.ipynb`](notebooks/01_descriptive_analysis.ipynb) | Done |
| 2. Regression models | [`notebooks/02_regression_models.ipynb`](notebooks/02_regression_models.ipynb) | Done |
| 3. Robustness checks | [`notebooks/03_robustness_checks.ipynb`](notebooks/03_robustness_checks.ipynb) | Done |
| 4. Current-season predictions | — | Next |

Charts are saved to `figures/`.

### Findings
At the same total scoring talent and the same defense, across 892 team-seasons:
- **Star power beats balance.** More concentrated scoring went with more success in every model and every robustness check; balance never helped.
- **One top-10 scorer** adds about +0.08 to the Season Success Score (about 7 wins' worth), and holds up under every check.
- **The advantage is mostly a playoff effect:** a top-10 scorer adds ~2 regular-season wins, but at the same regular-season
  record goes with about 0.3 more playoff series won.
- **Two top-10 scorers looked even better (+0.29), but that's driven by three franchises.** The Lakers, Heat and Warriors duos
  won 6 titles; the other 10 two-star teams won none. A second top scorer is not a reliable formula on its own.
- **Defense is the biggest single factor**, which explains how balanced teams like the Spurs won titles.

![Stars barely move the regular season, but they win playoff series](figures/02_regular_vs_playoffs.png)

## Setup
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

python fetch_team_results.py    # ~3 min
python fetch_player_stats.py    # ~1 min
python fetch_team_defense.py    # ~1 min
python build_database.py        # seconds
```
`test_nba_api.py` is the original API smoke test.
