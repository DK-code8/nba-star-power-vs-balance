# Star Power vs. Balance: What Wins NBA Championships?

> **Status: work in progress**

An end-to-end data project analysing 40 years of NBA team-seasons. It asks a question anyone can follow:
**does stacking a roster with elite scorers predict team success, or does balanced scoring across the
roster matter more?** Based on the answer, it then estimates championship odds for this season's teams.

The project combines SQL, an ETL pipeline, statistical modelling and an interactive dashboard, to show a
full data skill set (analyst + scientist + engineer) rather than a single notebook.

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the full research design: definitions, outcome metric, methodology and roadmap.

## Current contents
- `test_nba_api.py`: pulls league scoring leaders for a season from stats.nba.com via [`nba_api`](https://github.com/swar/nba_api)
- `PROJECT_PLAN.md`: project master plan

## Setup
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python test_nba_api.py
```
