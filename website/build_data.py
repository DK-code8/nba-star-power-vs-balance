"""
Builds the website's data files from data/nba.db (run build_database.py first).

  website/data/site.json      - everything the story chapters draw (small)
  website/data/explore.json   - team and player lookups for the Explore chapter (loaded on demand)
  website/data/glossary.json  - glossary terms, parsed from website/content/glossary.md

Model results (chapters 6, 7, 10, 11, 13) are refitted here with the same specifications as the
notebooks, so the site never carries a hand-typed number. Run from the project root:
    python website/build_data.py
"""

import json
import re
import sqlite3
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.discrete.conditional_models import ConditionalLogit
from statsmodels.tools.sm_exceptions import ModelWarning

warnings.filterwarnings('ignore', category=ModelWarning)
warnings.filterwarnings('ignore', category=RuntimeWarning)

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / 'data' / 'nba.db'
OUT = ROOT / 'website' / 'data'
GLOSSARY_MD = ROOT / 'website' / 'content' / 'glossary.md'
SUPERTEAMS = ['Los Angeles Lakers', 'Miami Heat', 'Golden State Warriors']
MAIN_START = '1996-97'


def season_z(df, col):
    return df.groupby('season')[col].transform(lambda s: (s - s.mean()) / s.std(ddof=0))


def cluster_fit(formula, data, by='season'):
    return smf.ols(formula, data).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(data[by])[0]})


def effect(model, term):
    low, high = model.conf_int().loc[term]
    return {'estimate': round(float(model.params[term]), 4), 'low': round(float(low), 4),
            'high': round(float(high), 4), 'p': round(float(model.pvalues[term]), 4)}


def load(conn):
    f = pd.read_sql('SELECT * FROM team_season_features', conn)
    f['talent_z'], f['spread_z'] = season_z(f, 'top5_total_ppg'), season_z(f, 'scoring_std_dev_top5')
    f['defense_z'] = -season_z(f, 'def_rating')
    f['one_star'] = (f['count_top10_scorers'] == 1).astype(int)
    f['two_stars'] = (f['count_top10_scorers'] >= 2).astype(int)
    f['def_rank'] = f.groupby('season')['def_rating'].rank(method='min').astype(int)
    f['n_teams'] = f.groupby('season')['team_id'].transform('size')
    f['balance'] = pd.cut(f['spread_z'], [-np.inf, -0.5, 0.5, np.inf], labels=['balanced', 'middle', 'concentrated'])
    f['era'] = np.where(f['season'] < MAIN_START, 'early', 'main')
    return f


def roster_scorers(conn):
    """Every roster player (60%+ of games for the team) with team PPG and league rank, best scorer first."""
    return pd.read_sql("""
        SELECT t.season, t.team_id, p.player_name, t.ppg, s.league_rank_ppg AS rank
        FROM player_team_seasons t
        JOIN season_lengths l USING (season)
        JOIN player_season_stats s ON s.season = t.season AND s.player_id = t.player_id
        JOIN players p ON p.player_id = t.player_id
        WHERE t.games_played >= l.min_games
        ORDER BY t.season, t.team_id, t.ppg DESC""", conn)


def chapter1(conn):
    teams = {}
    for key, season, name in [('bulls', '1991-92', 'Chicago Bulls'), ('pistons', '1989-90', 'Detroit Pistons')]:
        rows = pd.read_sql("""
            SELECT p.player_name AS name, ROUND(t.ppg, 1) AS ppg
            FROM player_team_seasons t
            JOIN team_season_results r ON r.season = t.season AND r.team_id = t.team_id
            JOIN season_lengths l ON l.season = t.season
            JOIN players p ON p.player_id = t.player_id
            WHERE t.season = ? AND r.team_name = ? AND t.games_played >= l.min_games
            ORDER BY t.ppg DESC LIMIT 5""", conn, params=(season, name))
        teams[key] = {'season': season, 'team': name, 'players': rows.to_dict('records')}
    return teams


def counts(conn):
    one = lambda sql: conn.execute(sql).fetchone()[0]
    return {'seasons': one('SELECT COUNT(*) FROM season_lengths'),
            'team_seasons': one('SELECT COUNT(*) FROM team_season_features'),
            'players': one('SELECT COUNT(DISTINCT player_id) FROM player_team_seasons'),
            'games': one('SELECT COUNT(DISTINCT game_id) FROM team_games'),
            'player_games': one('SELECT COUNT(*) FROM player_games')}


def champions(f, scorers):
    top = scorers.groupby(['season', 'team_id']).head(1).set_index(['season', 'team_id'])
    rows = []
    for _, r in f[f['champion'] == 1].sort_values('season').iterrows():
        best = top.loc[(r['season'], r['team_id'])]
        rows.append({'season': r['season'], 'team': r['team_name'], 'record': f"{r['wins']}-{r['losses']}",
                     'star': int(r['count_top10_scorers'] >= 1), 'stars': int(r['count_top10_scorers']),
                     'top_scorer': best['player_name'], 'top_scorer_ppg': round(float(best['ppg']), 1),
                     'top_scorer_rank': None if pd.isna(best['rank']) else int(best['rank']),
                     'def_rank': int(r['def_rank']), 'n_teams': int(r['n_teams']), 'balance': str(r['balance'])})
    others = f[f['champion'] == 0]
    return rows, round(float((others['count_top10_scorers'] >= 1).mean()), 3)


def scatter(f):
    m = f[f['era'] == 'main']
    pts = [[round(float(r.talent_z), 3), round(float(r.season_success_score), 3), int(r.count_top10_scorers >= 1),
            r.season, r.team_name] for r in m.itertuples()]
    star = m['count_top10_scorers'] >= 1
    return {'points': pts,
            'win_pct': {'star': round(float(m.loc[star, 'win_pct'].mean()), 3),
                        'other': round(float(m.loc[~star, 'win_pct'].mean()), 3)},
            'talent_z': {'star': round(float(m.loc[star, 'talent_z'].mean()), 2),
                         'other': round(float(m.loc[~star, 'talent_z'].mean()), 2)}}


def main_models(f):
    m = f[f['era'] == 'main'].copy()
    stars = cluster_fit('season_success_score ~ talent_z + defense_z + one_star + two_stars', m)
    regular = cluster_fit('win_pct ~ talent_z + defense_z + one_star + two_stars', m)
    playoff_teams = m[m['playoff_result'] != 'Missed playoffs']
    playoffs = cluster_fit('playoff_rounds_won ~ win_pct + talent_z + defense_z + one_star + two_stars', playoff_teams)

    # Chapter 6 chart: success left over after talent and defense, by how the team spreads its scoring
    base = smf.ols('season_success_score ~ talent_z + defense_z', m).fit()
    m['adjusted'] = base.resid
    by_balance = m.groupby('balance', observed=True)['adjusted'].agg(['mean', 'size'])
    return {
        'one_star': effect(stars, 'one_star'),
        'one_star_wins': round(float(stars.params['one_star']) * 82, 1),
        'defense_per_sd': effect(stars, 'defense_z'),
        'talent_per_sd': effect(stars, 'talent_z'),
        'regular_season_wins': round(float(regular.params['one_star']) * 82, 1),
        'playoff_series': effect(playoffs, 'one_star'),
        'adjusted_by_balance': [{'group': g, 'adjusted_success': round(float(r['mean']), 4), 'teams': int(r['size'])}
                                for g, r in by_balance.iterrows()],
    }


def two_star_teams(f, scorers):
    stars = scorers[scorers['rank'] <= 10]
    rows = []
    for _, r in f[f['two_stars'] == 1].sort_values('season').iterrows():
        names = stars[(stars['season'] == r['season']) & (stars['team_id'] == r['team_id'])]['player_name'].tolist()
        rows.append({'season': r['season'], 'team': r['team_name'], 'players': names, 'result': r['playoff_result'],
                     'champion': int(r['champion']), 'superteam_franchise': int(r['team_name'] in SUPERTEAMS)})
    return rows


def era_effects(f):
    out = {}
    for era in ['early', 'main']:
        d = f[f['era'] == era]
        stars = cluster_fit('season_success_score ~ talent_z + defense_z + one_star + two_stars', d)
        spread = cluster_fit('season_success_score ~ talent_z + defense_z + spread_z', d)
        out[era] = {'seasons': f"{d['season'].min()[:4]}-{int(d['season'].max()[:4]) + 1}",
                    'one_star': effect(stars, 'one_star'), 'two_stars': effect(stars, 'two_stars'),
                    'spread_per_sd': effect(spread, 'spread_z'), 'defense_per_sd': effect(stars, 'defense_z')}
    return out


def absences(conn, f):
    g = pd.read_sql('SELECT * FROM top_scorer_games WHERE games_from_end > 10', conn)
    g = g.merge(f[['season', 'team_id', 'balance']], on=['season', 'team_id'])
    g['out'] = 1 - g['top_scorer_played']
    g['team_season'] = g['season'] + '_' + g['team_id'].astype(str)
    g['star'] = (g['top_scorer_rank'] <= 10).map({True: 'top10', False: 'not_top10'})

    def within(data, outcome):
        cols = ['out', 'opp_avg_margin', 'home']
        X, y = data[cols].astype(float), data[outcome].astype(float)
        X, y = X - X.groupby(data['team_season']).transform('mean'), y - y.groupby(data['team_season']).transform('mean')
        return sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(data['team_season'])[0]})

    def summary(data):
        margin = within(data, 'margin')
        return {**effect(margin, 'out'), 'win_prob': round(float(within(data, 'won').params['out']), 4),
                'team_seasons': int(data['team_season'].nunique()), 'games_missed': int(data['out'].sum())}

    played = g[g['out'] == 0]
    return {'overall': summary(g), 'win_rate_played': round(float(played['won'].mean()), 3),
            'by_star': {k: summary(d) for k, d in g.groupby('star')},
            'by_balance': {str(k): summary(d) for k, d in g.groupby('balance', observed=True)}}


def title_odds(conn):
    df = pd.read_sql('SELECT * FROM snapshot_team_features', conn)
    df['record_z'], df['talent_z'] = season_z(df, 'win_pct'), season_z(df, 'top5_total_ppg')
    df['defense_z'], df['spread_z'] = -season_z(df, 'def_rating'), season_z(df, 'scoring_std_dev_top5')
    hist = df[df['final_champion'].notna()].copy()
    hist['final_champion'] = hist['final_champion'].astype(int)
    cur = df[df['final_champion'].isna()].copy()
    base, chosen = ['record_z', 'defense_z', 'talent_z'], ['record_z', 'defense_z', 'talent_z', 'spread_z']

    fit = lambda cols, d: ConditionalLogit(d['final_champion'], d[cols], groups=d['season']).fit(disp=0)

    def odds(model, cols, d):
        e = np.exp(d[cols] @ model.params[cols])
        return e / e.groupby(d['season']).transform('sum')

    # Backtest: each past season predicted by a model fitted without it
    held_out = pd.Series(index=hist.index, dtype=float)
    for season in hist['season'].unique():
        train, test = hist[hist['season'] != season], hist[hist['season'] == season]
        held_out[test.index] = odds(fit(chosen, train), chosen, test)
    champ_odds = held_out[hist['final_champion'] == 1]
    favourites = held_out.groupby(hist['season']).idxmax()

    cur['odds'] = odds(fit(chosen, hist), chosen, cur)
    cur['no_star'] = odds(fit(base, hist), base, cur)
    cur['no_superteams'] = odds(fit(chosen, hist[~hist['team_name'].isin(SUPERTEAMS)]), chosen, cur)
    rng, seasons, boot = np.random.default_rng(0), hist['season'].unique(), []
    for _ in range(300):
        sample = pd.concat([hist[hist['season'] == s].assign(season=f'{s}_{i}')
                            for i, s in enumerate(rng.choice(seasons, len(seasons)))])
        boot.append(odds(fit(chosen, sample), chosen, cur))
    boot = pd.concat(boot, axis=1)
    cur['low'], cur['high'] = boot.quantile(0.1, axis=1), boot.quantile(0.9, axis=1)

    teams = [{'team': r.team_name, 'record': f'{r.wins}-{r.losses}', 'top_scorer': r.top_scorer_name,
              'top_scorer_ppg': None if pd.isna(r.top_scorer_ppg) else round(float(r.top_scorer_ppg), 1),
              'odds': round(float(r.odds), 4), 'low': round(float(r.low), 4), 'high': round(float(r.high), 4),
              'no_star': round(float(r.no_star), 4), 'no_superteams': round(float(r.no_superteams), 4)}
             for r in cur.sort_values('odds', ascending=False).itertuples()]
    return {'season': cur['season'].iloc[0], 'through': cur['snapshot_date'].iloc[0],
            'games_played': f"{cur['games'].min()}-{cur['games'].max()}", 'teams': teams,
            'backtest': {'seasons': int(hist['season'].nunique()),
                         'avg_champion_odds': round(float(champ_odds.mean()), 3),
                         'random_guess': round(float((1 / hist.groupby('season').size()).mean()), 3),
                         'favourite_won': int(hist.loc[favourites, 'final_champion'].sum())}}


def explore(conn, f, scorers):
    top3 = scorers.groupby(['season', 'team_id']).head(3)
    top3 = {k: [[r.player_name, round(float(r.ppg), 1), None if pd.isna(r.rank) else int(r.rank)] for r in d.itertuples()]
            for k, d in top3.groupby(['season', 'team_id'])}
    teams = [[r.season, r.team_name, int(r.wins), int(r.losses), r.playoff_result, str(r.balance),
              int(r.def_rank), int(r.n_teams), top3.get((r.season, r.team_id), [])]
             for r in f.sort_values(['season', 'team_name']).itertuples()]

    players = pd.read_sql("""
        SELECT p.player_name, s.season, s.games_played, s.ppg, s.league_rank_ppg AS rank,
               GROUP_CONCAT(t.team_abbreviation, '/') AS teams
        FROM player_season_stats s
        JOIN players p USING (player_id)
        JOIN player_team_seasons t ON t.season = s.season AND t.player_id = s.player_id
        WHERE s.qualified
        GROUP BY s.season, s.player_id
        ORDER BY p.player_name, s.season""", conn)
    by_player = {}
    for r in players.itertuples():
        by_player.setdefault(r.player_name, []).append([r.season, r.teams, int(r.games_played), round(float(r.ppg), 1),
                                                         None if pd.isna(r.rank) else int(r.rank)])
    return {'team_columns': ['season', 'team', 'wins', 'losses', 'result', 'balance', 'def_rank', 'n_teams', 'top_scorers'],
            'teams': teams,
            'player_columns': ['season', 'teams', 'games', 'ppg', 'league_rank'],
            'players': by_player}


def glossary():
    terms, section = [], None
    lines = GLOSSARY_MD.read_text(encoding='utf-8').splitlines()
    for i, line in enumerate(lines):
        if line.startswith('## '):
            section = line[3:].strip()
        match = re.fullmatch(r'\*\*(.+)\*\*', line.strip())
        if match and section:
            body = []
            for nxt in lines[i + 1:]:
                if not nxt.strip() or nxt.startswith('**') and nxt.strip().endswith('**'):
                    break
                body.append(nxt.strip())
            text = ' '.join(body)
            term = match.group(1)
            key = re.sub(r'[^a-z0-9]+', '-', term.lower().split('(')[0]).strip('-')
            terms.append({'key': key, 'term': term, 'section': section, 'definition': text})
    return terms


def write(name, data):
    path = OUT / name
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'  {path.relative_to(ROOT)}  {path.stat().st_size / 1024:,.0f} KB')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        f = load(conn)
        scorers = roster_scorers(conn)
        champs, others_share = champions(f, scorers)
        site = {
            'built': date.today().isoformat(),
            'chapter1': chapter1(conn),
            'counts': counts(conn),
            'champions': champs,
            'star_share': {'champions': round(sum(c['star'] for c in champs) / len(champs), 3), 'others': others_share},
            'scatter': scatter(f),
            'main_models': main_models(f),
            'two_star_teams': two_star_teams(f, scorers),
            'era_effects': era_effects(f),
            'absences': absences(conn, f),
            'title_odds': title_odds(conn),
        }
        print('Writing website data:')
        write('site.json', site)
        write('explore.json', explore(conn, f, scorers))
    write('glossary.json', glossary())


if __name__ == '__main__':
    main()
